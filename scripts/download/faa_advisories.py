"""Verify and save a historical FAA advisory INDEX; never infer distinct incidents."""
import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlencode

import requests

from scripts.download.http_download import download
from scripts.utilities.acquisition_registry import record_asset,record_attempt

BASE='https://www.fly.faa.gov/adv/adv_list'


def advisory_url(day):
    date.fromisoformat(day)
    params={'date':day,'whichAdvisories':'ATCSCC','advisoryCategory':'All',
            **dict.fromkeys(['airflow','ctop','gStop','gDelay','route','other'],'true')}
    return BASE+'?'+urlencode(params)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--date',required=True);p.add_argument('--output-root',type=Path,default=Path('data/raw/faa/advisory_indexes'))
    p.add_argument('--log-dir',type=Path,required=True)
    a=p.parse_args();a.log_dir.mkdir(parents=True,exist_ok=False);url=advisory_url(a.date)
    path=a.output_root/f'ATCSCC_{a.date}_index.html'
    try:
        manifest=download(url,path,kind='html',max_bytes=5*1024**2)
        text=path.read_text()
        if a.date not in text or 'ATCSCC ADVISORIES FOR' not in text:
            raise ValueError('Response is not the requested historical advisory index')
        manifest.update(requested_date=a.date,empty_selection='NO ADVISORIES MATCH' in text,
                        access_method='Public FAA advisory form GET with all original category flags')
        (a.log_dir/'manifest.json').write_text(json.dumps(manifest,indent=2))
        record_asset('faa_atcscc_advisories',manifest,limitations='Historical dated index acquired; no advisory-to-incident classification performed. Index availability is not archive completeness. Existing advisory 027 was not redownloaded.')
        print(json.dumps(manifest,indent=2))
    except (requests.RequestException,ValueError,OSError) as exc:
        record_attempt('faa_atcscc_advisories',url,str(exc));raise
    return 0


if __name__=='__main__':raise SystemExit(main())
