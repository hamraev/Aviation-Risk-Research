import hashlib
import io
import json
import zipfile
from pathlib import Path
from unittest.mock import Mock

import duckdb
import pytest
import requests

from scripts.download.http_download import download,extract_zip
from scripts.download.bts_table import build_payload
from scripts.download.faa_advisories import advisory_url
from scripts.download.noaa_hourly import discover
from scripts.download.opsnet import operation_payload
from scripts.utilities.acquisition_registry import record_asset,record_attempt
from scripts.validation.validate_table import validate
from scripts.validation.validate_opsnet_report import validate_report


class Response:
    def __init__(self,body,status=200,length=None):
        self.body=body;self.status_code=status;self.url='https://example.gov/data'
        self.headers={'Content-Length':str(length if length is not None else len(body))}
        self.content=body
    def raise_for_status(self):
        if self.status_code>=400:raise requests.HTTPError(str(self.status_code))
    def iter_content(self,chunk_size):yield self.body
    def __enter__(self):return self
    def __exit__(self,*args):return False


def test_existing_source_is_reused_without_network(tmp_path):
    path=tmp_path/'source.csv';path.write_text('x\n1\n')
    session=Mock()
    result=download('https://example.gov/data',path,kind='csv',session=session)
    assert result['reused'] and result['download_date'] is None
    session.request.assert_not_called()
    with pytest.raises(ValueError):download('https://example.gov/data',path,kind='csv',session=session,expected_sha256='wrong')
    assert path.read_text()=='x\n1\n'


@pytest.mark.parametrize('body,length',[(b'<html>Login required</html>',None),(b'x\n1\n',100)])
def test_invalid_or_incomplete_download_never_promoted(tmp_path,body,length):
    path=tmp_path/'source.csv';session=Mock();session.request.return_value=Response(body,length=length)
    with pytest.raises(ValueError):download('https://example.gov/data',path,kind='csv',session=session)
    assert not path.exists()
    assert list(tmp_path.glob('*.part'))


def test_atomic_success_and_checksum(tmp_path):
    path=tmp_path/'source.csv';session=Mock();session.request.return_value=Response(b'x\n1\n')
    result=download('https://example.gov/data',path,kind='csv',session=session)
    assert result['checksum']=='sha256:'+hashlib.sha256(path.read_bytes()).hexdigest()
    assert not list(tmp_path.glob('*.part'))


@pytest.mark.parametrize('member',['../escape.csv','/absolute.csv','folder\\escape.csv'])
def test_unsafe_zip_paths_never_extracted(tmp_path,member):
    archive=tmp_path/'archive.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr(member,'data')
    with pytest.raises(ValueError):extract_zip(archive,tmp_path/'raw')
    assert not (tmp_path/'raw').exists()


def test_zip_existing_directory_is_preserved(tmp_path):
    archive=tmp_path/'archive.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr('data.csv','x\n1')
    target=tmp_path/'raw'
    assert extract_zip(archive,target)==[target/'data.csv']
    with pytest.raises(FileExistsError):extract_zip(archive,target)
    assert (target/'data.csv').read_text()=='x\n1'


def test_bts_form_uses_actual_periods_and_original_columns():
    html='''<form action="https://search.usa.gov/search"></form><form action="./DL_SelectFields.aspx?id=x">
    <input type=hidden name=__VIEWSTATE value=opaque>
    <select name=cboYear><option value=2024>2024</option></select>
    <select name=cboPeriod><option value=7>July</option></select>
    <input type=checkbox name=YEAR><input type=checkbox name=MONTH>
    <input type=checkbox name=chkDocument></form>'''
    payload,actions,selected=build_payload(html,2024,7)
    assert selected==['YEAR','MONTH']
    assert payload['cboPeriod']=='7' and payload['__VIEWSTATE']=='opaque'
    assert next(x for x in actions if 'DL_SelectFields.aspx' in x).startswith('./DL_SelectFields')
    with pytest.raises(ValueError):build_payload(html,2023,1)


def test_noaa_discovery_rejects_unlisted_object():
    session=Mock();session.get.return_value=Response(b'<ListBucketResult><IsTruncated>false</IsTruncated></ListBucketResult>')
    with pytest.raises(ValueError):discover('USW00094846',2024,session)
    with pytest.raises(ValueError):discover('../invalid',2024,session)


def test_advisory_url_keeps_all_categories():
    url=advisory_url('2023-01-11')
    assert 'gStop=true' in url and 'other=true' in url and 'date=2023-01-11' in url
    with pytest.raises(ValueError):advisory_url('not-a-date')


def test_opsnet_rejects_arbitrary_facility_inputs():
    with pytest.raises(ValueError):operation_payload('',["ORD');drop"],'2024-07')


def test_generic_profile_detects_wrong_dates_and_keeps_nulls(tmp_path):
    path=tmp_path/'data.csv';path.write_text('date,station,count\n2024-07-01,ORD,\ninvalid,ORD,-1\n')
    before=path.read_bytes()
    result=validate(path,required=['date','station','missing'],date_column='date',expected_month='2024-07',
                    station_column='station',expected_station='ORD',numeric_nonnegative=['count'])
    assert result['status']=='issues_found'
    assert result['missing_required_fields']==['missing']
    assert result['date_coverage']['invalid_values']==1
    assert result['unexpected_numeric_values']['count']==1
    assert result['missing_values']['count']['count']==1
    assert path.read_bytes()==before


def test_malformed_csv_is_blocked_not_zero_errors(tmp_path):
    path=tmp_path/'data.csv';path.write_text('x,y\n1,2,3\n')
    result=validate(path)
    assert result['status']=='blocked'
    assert result['malformed_records'] is None


def test_opsnet_report_checks_complete_month(tmp_path):
    path=tmp_path/'report.html'
    rows=''.join('<tr>'+''.join(f'<td>{cell}</td>' for cell in [f'07/{day:02}/2024','ORD']+['0']*9)+'</tr>' for day in range(1,32))
    path.write_text('<table>'+rows+'</table>')
    result=validate_report(path,'2024-07',['ORD'],tmp_path/'subset.parquet')
    assert result['status']=='quality_checked' and result['record_count']==31
    assert result['source_unchanged']
    with pytest.raises(FileExistsError):validate_report(path,'2024-07',['ORD'],tmp_path/'subset.parquet')


def test_registry_preserves_assets_and_failed_attempt_history(tmp_path):
    registry=tmp_path/'registry.json';doc=tmp_path/'notes.md';doc.write_text('Historical notes\n')
    registry.write_text(json.dumps([{'dataset_id':'test','local_path':None,'status':'identified'}]))
    for index in range(2):
        file=tmp_path/f'{index}.csv';file.write_text('x\n1')
        meta={'local_path':str(file),'checksum':'sha256:'+hashlib.sha256(file.read_bytes()).hexdigest(),
              'file_size_bytes':file.stat().st_size,'download_date':None,'reused':True}
        record_asset('test',meta,registry=registry,documentation=doc)
    record_attempt('test','https://example.gov','blocked',registry=registry)
    entry=json.loads(registry.read_text())[0]
    assert entry['status']=='downloaded' and len(entry['assets'])==2
    assert entry['acquisition_attempts'][0]['reason']=='blocked'
    assert doc.read_text().startswith('Historical notes\n')


def test_reused_extraction_must_match_archive(tmp_path):
    from scripts.download.bts_table import reuse_extraction
    archive=tmp_path/'source.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr('data.csv','x\n1')
    target=tmp_path/'raw';extract_zip(archive,target)
    assert reuse_extraction(archive,target)==[target/'data.csv']
    (target/'data.csv').write_text('changed')
    with pytest.raises(ValueError):reuse_extraction(archive,target)
    assert (target/'data.csv').read_text()=='changed'


def test_selected_reporting_period_is_checked(tmp_path):
    path=tmp_path/'data.csv';path.write_text('YEAR,MONTH\n2024,7\n2024,8\n')
    result=validate(path,expected_values={'YEAR':'2024','MONTH':'7'})
    assert result['status']=='issues_found'
    assert result['unexpected_field_values']=={'YEAR':0,'MONTH':1}


def test_weather_month_derivative_retains_all_original_columns_and_nulls(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from scripts.validation.validate_weather import weather_profile
    path=tmp_path/'weather.parquet'
    data={'STATION':['USW00094846']*2,'DATE':['2024-07-01T00:00:00','2024-08-01T00:00:00'],
          'Year':['2024']*2,'Month':['07','08'],'Day':['01']*2,'Hour':['00']*2,'Minute':['00']*2,
          'wind_speed':[None,1.0],'visibility':[None,None],'precipitation':[None,None],
          'custom_quality_flag':['retained','retained']}
    pq.write_table(pa.table(data),path)
    before=path.read_bytes()
    result=weather_profile(path,'USW00094846',['2024-07'],tmp_path/'report',tmp_path/'derived')
    subset=pq.read_table(tmp_path/'derived/GHCNh_USW00094846_2024-07.parquet')
    assert subset.num_rows==1 and set(subset.column_names)==set(data)
    assert subset['wind_speed'].to_pylist()==[None]
    assert len(result['monthly_coverage'][0]['missing_clock_hours'])==743
    assert path.read_bytes()==before


def test_unchanged_replay_preserves_validation_and_original_download_date(tmp_path):
    registry=tmp_path/'registry.json';doc=tmp_path/'notes.md';doc.write_text('Notes\n')
    registry.write_text(json.dumps([{'dataset_id':'test','local_path':None,'status':'identified'}]))
    path=tmp_path/'file.csv';path.write_text('x\n1')
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    manifest={'local_path':str(path),'file_size_bytes':path.stat().st_size,'checksum':'sha256:'+digest,
              'download_date':'2026-12-19T00:00:00Z','reused':False}
    validation={'sha256':digest,'status':'quality_checked','source_unchanged':True,
                'record_count':1,'column_count':1,'validation_date':'2026-12-19T00:01:00Z'}
    record_asset('test',manifest,validation=validation,registry=registry,documentation=doc)
    record_asset('test',{**manifest,'download_date':None,'reused':True},registry=registry,documentation=doc)
    entry=json.loads(registry.read_text())[0]
    assert entry['status']=='quality_checked' and entry['record_count']==1
    assert entry['download_date']=='2026-12-19T00:00:00Z'
    assert len(entry['assets'])==1
