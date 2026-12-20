"""Export observed BTS form fields for a specified T-100 month or P-5.2 quarter."""
import argparse
import json
import hashlib
import zipfile
from pathlib import Path
from urllib.parse import urljoin

import requests

from scripts.download.http_download import download,extract_zip,file_sha256
from scripts.utilities.acquisition_registry import record_asset,record_attempt
from scripts.utilities.html_forms import FormParser

SOURCES={
 't100':('bts_t100_domestic_segment','https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE','T-100 Domestic Segment'),
 'p52':('bts_form41_p52','https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&gnoyr_VQ=FMK','Schedule P-5.2')}


def reuse_extraction(archive_path,extraction):
    root=extraction.resolve();files=[]
    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            if member.is_dir():continue
            target=extraction/member.filename
            if not target.resolve().is_relative_to(root) or target.is_symlink():
                raise ValueError('Unsafe extraction member; nothing overwritten')
            if not target.is_file():raise ValueError('Existing extraction is incomplete; nothing overwritten')
            digest=hashlib.sha256()
            with archive.open(member) as stream:
                for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
            if file_sha256(target)!=digest.hexdigest():
                raise ValueError('Existing extraction differs from archive; nothing overwritten')
            files.append(target)
    return files


def build_payload(html,year,period):
    form=FormParser();form.feed(html)
    for field,value in [('cboYear',str(year)),('cboPeriod',str(period))]:
        if value not in form.options.get(field,[]):raise ValueError(f'{field} value not offered: {value}')
    payload=dict(form.fields)
    payload.update(cboYear=str(year),cboPeriod=str(period),cboGeography='All',btnDownload='Download')
    # All ORIGINAL table variables, not auxiliary options that change meaning/output.
    selected=[name for name in form.checkboxes if name.isupper()]
    if not selected:raise ValueError('No original variable controls found; form changed')
    for name in selected:payload[name]=form.checkboxes[name]
    for name in ['chkAllVars','chkDocument','chkTermDef']:
        if name in form.checkboxes:payload[name]=form.checkboxes[name]
    return payload,form.actions,selected


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',choices=SOURCES,required=True);p.add_argument('--year',type=int,required=True)
    p.add_argument('--period',type=int,required=True,help='Month for t100; quarter for p52')
    p.add_argument('--output-root',type=Path,default=Path('data/raw/bts'))
    p.add_argument('--log-dir',type=Path,required=True)
    a=p.parse_args(); dataset_id,url,title=SOURCES[a.dataset]
    if not (1<=a.period<=(12 if a.dataset=='t100' else 4)):p.error('Invalid reporting period')
    a.log_dir.mkdir(parents=True,exist_ok=False)
    destination=a.output_root/f'{a.dataset}_{a.year}_{a.period:02}.zip'
    extraction=a.output_root/f'{a.dataset}_{a.year}_{a.period:02}'
    try:
        with requests.Session() as session:
            if destination.exists():
                manifest=download(url,destination,kind='zip',session=session)
            else:
                response=session.get(url,timeout=(15,45));response.raise_for_status()
                if title not in response.text:raise ValueError('Unexpected source page; no export attempted')
                (a.log_dir/'form.html').write_bytes(response.content)
                payload,actions,selected=build_payload(response.text,a.year,a.period)
                action=next((x for x in actions if 'DL_SelectFields.aspx' in x),None)
                if not action:raise ValueError('BTS export form action not found; no POST attempted')
                endpoint=urljoin(response.url,action)
                (a.log_dir/'selection.json').write_text(json.dumps({'dataset':a.dataset,'year':a.year,'period':a.period,'columns':selected,'endpoint':endpoint},indent=2))
                manifest=download(endpoint,destination,kind='zip',session=session,method='POST',data=payload)
            manifest.update(requested_year=a.year,requested_period=a.period,dataset=a.dataset,access_method='Public BTS HTML form POST; actual controls preserved')
            (a.log_dir/'manifest.json').write_text(json.dumps(manifest,indent=2))
            record_asset(dataset_id,manifest,limitations='Acquired original archive; selected period and schema require post-extraction technical checks. No modeling or financial estimates.')
            files=reuse_extraction(destination,extraction) if extraction.exists() else extract_zip(destination,extraction)
            (a.log_dir/'extracted.json').write_text(json.dumps([str(x) for x in files],indent=2))
            print(json.dumps(manifest,indent=2))
    except (requests.RequestException,ValueError,OSError) as exc:
        (a.log_dir/'blocked.json').write_text(json.dumps({'url':url,'reason':str(exc)},indent=2))
        record_attempt(dataset_id,url,str(exc))
        print(f'Blocked: {exc}');return 2
    return 0


if __name__=='__main__':raise SystemExit(main())
