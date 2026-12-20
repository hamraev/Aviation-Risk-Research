"""Parameterized, strict read-only profiling for acquired CSV/PSV/Parquet tables."""
import argparse
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb

from scripts.download.http_download import file_sha256
from scripts.validation.validate_bts import month_dates, inspect_records


def quote(name):
    return '"' + name.replace('"','""') + '"'


def validate(path, *, required=(), delimiter=',', date_column=None, date_format=None,
             expected_month=None, station_column=None, expected_station=None, numeric_nonnegative=(), expected_values=None):
    path=Path(path).resolve(strict=True)
    if expected_month and not date_column:
        raise ValueError('expected_month requires date_column')
    checksum=file_sha256(path)
    result={'file_path':str(path),'file_size_bytes':path.stat().st_size,'sha256':checksum,
            'validation_date':datetime.now(timezone.utc).isoformat(),'status':'blocked','errors':[]}
    with tempfile.TemporaryDirectory() as scratch:
        con=duckdb.connect(str(Path(scratch)/'audit.duckdb'))
        try:
            con.execute("SET memory_limit='512MB'")
            con.execute('SET threads=2')
            if path.suffix.lower()=='.parquet':
                con.execute('CREATE TABLE raw AS SELECT * FROM read_parquet(?)',[str(path)])
            else:
                audit=inspect_records(path,delimiter=delimiter)
                result['csv_audit']=audit
                if not audit['complete'] or audit['wrong_width_records']:
                    raise ValueError('Independent CSV syntax/record-width audit failed; no inferred extra columns accepted')
                con.execute('''CREATE TABLE raw AS SELECT * FROM read_csv(?, delim=?, header=true,
                    all_varchar=true, sample_size=-1, strict_mode=true, null_padding=false,
                    ignore_errors=false)''',[str(path),delimiter])
            schema=con.execute('DESCRIBE raw').fetchall()
            names=[x[0] for x in schema]
            count=con.execute('SELECT count(*) FROM raw').fetchone()[0]
            result.update(record_count=count,column_count=len(names),columns=[{'name':x[0],'storage_type':x[1]} for x in schema],
                missing_required_fields=sorted(set(required)-set(names)),malformed_records=0)
            result['missing_values']={}
            for name in names:
                q=quote(name)
                missing=con.execute(f"SELECT count(*) FROM raw WHERE {q} IS NULL OR cast({q} AS VARCHAR)='' ").fetchone()[0]
                result['missing_values'][name]={'count':missing,'percentage':100*missing/count if count else None}
            unique=con.execute('SELECT count(*) FROM (SELECT DISTINCT * FROM raw)').fetchone()[0]
            result['exact_duplicate_row_count']=count-unique
            result['date_coverage']=None
            if date_column:
                if date_column not in names:
                    result['errors'].append(f'Missing date column: {date_column}')
                else:
                    q=quote(date_column)
                    expr=f'try_cast({q} AS DATE)' if not date_format else f"cast(try_strptime(cast({q} AS VARCHAR), ?) AS DATE)"
                    params=[] if not date_format else [date_format]
                    dates={r[0].isoformat() for r in con.execute(f'SELECT DISTINCT {expr} FROM raw',params).fetchall() if r[0]}
                    invalid=con.execute(f"SELECT count(*) FROM raw WHERE {q} IS NOT NULL AND cast({q} AS VARCHAR) != '' AND {expr} IS NULL",params).fetchone()[0]
                    expected=month_dates(expected_month) if expected_month else set()
                    result['date_coverage']={'minimum':min(dates) if dates else None,'maximum':max(dates) if dates else None,
                        'distinct_dates':len(dates),'missing_dates':sorted(expected-dates) if expected_month else None,
                        'out_of_month_dates':sorted(dates-expected) if expected_month else None,'invalid_values':invalid}
            result['station_check']=None
            if station_column:
                if station_column not in names:
                    result['errors'].append(f'Missing station column: {station_column}')
                else:
                    stations=[x[0] for x in con.execute(f'SELECT DISTINCT cast({quote(station_column)} AS VARCHAR) FROM raw').fetchall()]
                    result['station_check']={'values':stations,'matches_expected':stations==[expected_station] if expected_station else None}
            result['unexpected_numeric_values']={}
            result['unexpected_field_values']={}
            for name,value in (expected_values or {}).items():
                if name not in names:
                    result['errors'].append(f'Missing selected-period field: {name}')
                    continue
                q=quote(name)
                result['unexpected_field_values'][name]=con.execute(
                    f'SELECT count(*) FROM raw WHERE cast({q} AS VARCHAR) IS DISTINCT FROM ?', [str(value)]).fetchone()[0]
            for name in numeric_nonnegative:
                if name not in names:
                    result['errors'].append(f'Missing numeric column: {name}')
                    continue
                q=quote(name)
                result['unexpected_numeric_values'][name]=con.execute(f'''SELECT count(*) FROM raw WHERE
                    {q} IS NOT NULL AND cast({q} AS VARCHAR) != '' AND
                    (try_cast({q} AS DOUBLE) IS NULL OR NOT isfinite(try_cast({q} AS DOUBLE)) OR try_cast({q} AS DOUBLE)<0)''').fetchone()[0]
            dates=result['date_coverage']; stations=result['station_check']
            failed=(not count or result['errors'] or result['missing_required_fields'] or result['exact_duplicate_row_count']
                    or any(result['unexpected_numeric_values'].values()) or any(result['unexpected_field_values'].values())
                    or (dates and (dates['invalid_values'] or dates['missing_dates'] or dates['out_of_month_dates']))
                    or (stations and stations['matches_expected'] is False))
            result['status']='issues_found' if failed else 'quality_checked'
        except (duckdb.Error,ValueError) as exc:
            result['errors'].append(str(exc))
            result['malformed_records']=None  # A strict-parser failure is not zero rejected records.
        finally:
            con.close()
    result['source_unchanged']=file_sha256(path)==checksum
    if not result['source_unchanged']:
        result['status']='blocked'; result['errors'].append('Source changed during validation')
    result['limitations']='No imputation, classification or row removal. Missingness is unclassified; sentinel codes and official domain rules need source-specific review. Daily presence is not proof of complete hourly observations.'
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path); p.add_argument('--required',action='append',default=[])
    p.add_argument('--delimiter',default=','); p.add_argument('--date-column'); p.add_argument('--date-format')
    p.add_argument('--expected-month'); p.add_argument('--station-column'); p.add_argument('--expected-station')
    p.add_argument('--nonnegative',action='append',default=[]); p.add_argument('--output',type=Path,required=True)
    p.add_argument('--equals',action='append',default=[],metavar='FIELD=VALUE')
    a=p.parse_args()
    if a.output.exists():p.error('Report exists; choose a new output')
    result=validate(a.file,required=a.required,delimiter=a.delimiter,date_column=a.date_column,date_format=a.date_format,
        expected_month=a.expected_month,station_column=a.station_column,expected_station=a.expected_station,numeric_nonnegative=a.nonnegative,
        expected_values=dict(item.split('=',1) for item in a.equals))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as s:json.dump(result,s,indent=2)
    print(json.dumps({k:result.get(k) for k in ['status','record_count','column_count','date_coverage','errors']},indent=2))
    return {'quality_checked':0,'issues_found':1,'blocked':2}[result['status']]


if __name__=='__main__':raise SystemExit(main())
