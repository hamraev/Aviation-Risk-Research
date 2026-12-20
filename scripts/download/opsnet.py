"""Request only public OPSNET standard reports; stop when the selected view redirects."""
import argparse
import calendar
import json
import re
from pathlib import Path
from urllib.parse import urljoin,urlsplit

import requests

from scripts.download.http_download import download
from scripts.utilities.acquisition_registry import record_asset,record_attempt
from scripts.utilities.html_forms import FormParser
from scripts.validation.validate_bts import month_dates

BASE='https://www.aspm.faa.gov/opsnet/sys/'


def operation_payload(html,facilities,month):
    month_dates(month)
    if not facilities or any(not re.fullmatch(r'[A-Z0-9]{2,4}',f) for f in facilities):
        raise ValueError('Use explicit valid FAA facility IDs')
    # Reproduce only the public Standard Report construction shown in checkForm/getCalcFields.
    # Do not request the guest-hidden Data Download action or alter guest/access-level values.
    form=FormParser();form.feed(html)
    if not all(x in html for x in ['air_bas','tower_day','SUM(TOTAL) AS TOTAL']):
        raise ValueError('Public operations form changed; use manual interface')
    keys='yyyymmdd,locid'
    match=re.search(r'function getCalcFields\(f\)\{(.*?)return ret;',html,re.S)
    if not match:raise ValueError('Public field computation unavailable')
    active='\n'.join(line for line in match.group(1).splitlines() if not line.lstrip().startswith('//'))
    fields=''.join(re.findall(r'"([^"\n]*)"',active.split('}else{',1)[1]))
    # The form's exact public aggregation code is used; arbitrary SQL is not accepted.
    y,m=map(int,month.split('-'));start=f'{y}{m:02}01';end=f'{y}{m:02}{calendar.monthrange(y,m)[1]:02}'
    locations=','.join("'"+f+"'" for f in facilities)
    query=f'select {keys}{fields} from tower_day where yyyymmdd>={start} and yyyymmdd<={end} and locid in ({locations}) group by {keys} order by {keys}'
    payload=dict(form.fields)
    payload.update(dtype='r',dstyle='r',dfld='yyyymmdd',fromdate=start,todate=end,dlist='',
                   llist=locations,keylist=keys,facilityType='l',ftype='0',reptype='bas',reportformat='asp',
                   line=query.upper(),cmd='air_bas',nopage='y',nost='y',avgdays='1',oktosave='y',
                   iti='1',loc='1',additi='y',addloc='y',addifr='',addvfr='')
    return payload,form.actions[0]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind',choices=['operations','delays'],required=True)
    p.add_argument('--facilities',nargs='+',required=True);p.add_argument('--month',required=True)
    p.add_argument('--output-root',type=Path,default=Path('data/raw/faa'))
    p.add_argument('--log-dir',type=Path,required=True)
    a=p.parse_args();month_dates(a.month);a.log_dir.mkdir(parents=True,exist_ok=False)
    dataset='faa_opsnet_airport_operations' if a.kind=='operations' else 'faa_opsnet_delays'
    url=BASE+('Airport.asp' if a.kind=='operations' else 'Delays.asp')
    destination=a.output_root/f'OPSNET_{a.kind}_{"-".join(a.facilities)}_{a.month}.html'
    try:
        with requests.Session() as session:
            response=session.get(url,timeout=(15,45));response.raise_for_status()
            (a.log_dir/'form.html').write_bytes(response.content)
            if urlsplit(response.url).path.lower()!=urlsplit(url).path.lower():
                raise ValueError(f'Selected view redirects to {response.url}; no data acquired or access bypass attempted')
            if a.kind=='delays':
                raise ValueError('Equipment-delay export adapter not verified for current public form; use documented manual steps')
            payload,action=operation_payload(response.text,a.facilities,a.month)
            (a.log_dir/'request.json').write_text(json.dumps({'url':urljoin(response.url,action),'form':payload},indent=2))
            manifest=download(urljoin(response.url,action),destination,kind='html',session=session,method='POST',data=payload,max_bytes=20*1024**2)
        text=destination.read_text(errors='replace')
        if not re.search(r'\b'+re.escape(a.facilities[0])+r'\b',text) or 'no data' in text.lower() or 'error' in text.lower()[:500]:
            raise ValueError('Report response not verified as requested data; retained for diagnostics, not registered acquired')
        manifest.update(requested_month=a.month,facilities=a.facilities,access_method='Public OPSNET Standard Report, HTML format; not guest-hidden bulk Data Download')
        (a.log_dir/'manifest.json').write_text(json.dumps(manifest,indent=2))
        record_asset(dataset,manifest,limitations='Public HTML facility-day pilot report only. Full field/date verification and reporting-population review required; no rates or causal analysis.')
        print(json.dumps(manifest,indent=2))
    except (requests.RequestException,ValueError,OSError) as exc:
        (a.log_dir/'blocked.json').write_text(json.dumps({'url':url,'reason':str(exc)},indent=2))
        record_attempt(dataset,url,str(exc));print(f'Blocked: {exc}');return 2
    return 0


if __name__=='__main__':raise SystemExit(main())
