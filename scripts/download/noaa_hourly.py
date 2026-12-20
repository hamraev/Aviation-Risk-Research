"""Acquire a confirmed official GHCNh station-year Parquet object (no guessed object GETs)."""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

import requests

from scripts.download.http_download import download
from scripts.utilities.acquisition_registry import record_asset, record_attempt

BASE='https://www.ncei.noaa.gov/oa/global-historical-climatology-network'


def discover(station,year,session):
    if not re.fullmatch(r'[A-Z0-9-]{11}',station):raise ValueError('Expected an 11-character GHCNh station ID')
    prefix=f'hourly/access/by-year/{year}/parquet/GHCNh_{station}_{year}'
    response=session.get(BASE,params={'prefix':prefix,'max-keys':100},timeout=(15,45))
    response.raise_for_status()
    root=ET.fromstring(response.content)
    keys=[item.text for item in root.iter() if item.tag.split('}')[-1]=='Key']
    expected=prefix+'.parquet'
    if expected not in keys:raise ValueError('Station-year object not present in official listing')
    return BASE+'/'+quote(expected,safe='/'),response.content


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--station',required=True);p.add_argument('--year',type=int,required=True)
    p.add_argument('--output-root',type=Path,default=Path('data/raw/noaa'))
    p.add_argument('--log-dir',type=Path,required=True)
    a=p.parse_args();a.log_dir.mkdir(parents=True,exist_ok=False)
    try:
        with requests.Session() as session:
            url,listing=discover(a.station,a.year,session)
            (a.log_dir/'listing.xml').write_bytes(listing)
            manifest=download(url,a.output_root/f'GHCNh_{a.station}_{a.year}.parquet',kind='parquet',session=session,max_bytes=50*1024**2)
        manifest.update(requested_station=a.station,requested_year=a.year,
                        access_method='Official GHCNh explorer object listing followed by confirmed HTTPS object GET')
        (a.log_dir/'manifest.json').write_text(json.dumps(manifest,indent=2))
        record_asset('noaa_ghcn_hourly',manifest,limitations='ORD technical access pilot only: station identity from official station list. Annual raw source Parquet retained; not a national weather sample. Variable/sentinel/QC semantics and hourly completeness require review.')
        print(json.dumps(manifest,indent=2))
    except (requests.RequestException,ValueError,OSError,ET.ParseError) as exc:
        (a.log_dir/'blocked.json').write_text(json.dumps({'url':BASE,'reason':str(exc)},indent=2))
        record_attempt('noaa_ghcn_hourly',BASE,str(exc));print(f'Blocked: {exc}');return 2
    return 0


if __name__=='__main__':raise SystemExit(main())
