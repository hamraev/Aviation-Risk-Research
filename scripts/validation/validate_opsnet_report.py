"""Validate dated public OPSNET Operations HTML; retain raw cells in optional Parquet."""
import argparse
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from scripts.download.http_download import file_sha256
from scripts.validation.validate_bts import month_dates

COLUMNS=['source_date','facility','itinerant_air_carrier','itinerant_air_taxi',
         'itinerant_general_aviation','itinerant_military','itinerant_total',
         'local_civil','local_military','local_total','total_operations']


class Rows(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.rows=[];self.row=None;self.cell=None
    def handle_starttag(self,t,a):
        if t=='tr':self.row=[]
        elif t in ['td','th'] and self.row is not None:self.cell=[]
        elif t=='br' and self.cell is not None:self.cell.append(' ')
    def handle_data(self,d):
        if self.cell is not None:self.cell.append(d)
    def handle_endtag(self,t):
        if t in ['td','th'] and self.cell is not None:
            if self.row is not None:self.row.append(''.join(self.cell).strip())
            self.cell=None
        elif t=='tr' and self.row is not None:
            self.rows.append(self.row);self.row=None


def validate_report(path,month,facilities,derived=None):
    path=Path(path);before=file_sha256(path);parser=Rows();parser.feed(path.read_text())
    expected=month_dates(month)
    rows=[r for r in parser.rows if r and re.fullmatch(r'\d{2}/\d{2}/\d{4}',r[0])]
    width=[i for i,r in enumerate(rows) if len(r)!=len(COLUMNS)]
    if width:raise ValueError('Unexpected public report schema; no data extracted')
    dates={};bad=[];facilities=set(facilities)
    for row in rows:
        day=datetime.strptime(row[0],'%m/%d/%Y').date().isoformat()
        dates.setdefault(row[1],set()).add(day)
        if any(not re.fullmatch(r'\d[\d,]*',v) for v in row[2:]):bad.append(row[0])
    missing={f:sorted(expected-dates.get(f,set())) for f in sorted(facilities)}
    outside={f:sorted(d-expected) for f,d in dates.items() if d-expected}
    duplicates=len(rows)-len({tuple(r) for r in rows})
    ok=bool(rows) and not (any(missing.values()) or outside or bad or duplicates or set(dates)!=facilities)
    result={'file_path':str(path.resolve()),'file_size_bytes':path.stat().st_size,'sha256':before,
            'validation_date':datetime.now(timezone.utc).isoformat(),'record_count':len(rows),
            'column_count':len(COLUMNS),'columns':COLUMNS,'status':'quality_checked' if ok else 'issues_found',
            'missing_dates_by_facility':missing,'out_of_month_dates':outside,
            'unexpected_numeric_rows':bad,'exact_duplicate_row_count':duplicates,
            'source_unchanged':file_sha256(path)==before,
            'limitations':'Public standard report, not full Data Download schema. Raw HTML retained. Cell strings including comma formatting are preserved; no exposure rates, zero filling or population equivalence assumed.'}
    if derived:
        if not ok:raise ValueError('Report checks failed; no derived output produced')
        derived=Path(derived);derived.parent.mkdir(parents=True,exist_ok=True)
        table=pa.table({name:[r[i] for r in rows] for i,name in enumerate(COLUMNS)})
        # Exclusive open: never overwrite an existing derived artifact.
        with derived.open('xb') as stream:pq.write_table(table,stream,compression='zstd')
        result['derived_path']=str(derived);result['derived_sha256']=file_sha256(derived)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path);p.add_argument('--month',required=True);p.add_argument('--facilities',nargs='+',required=True)
    p.add_argument('--derived',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():p.error('Report exists')
    r=validate_report(a.file,a.month,a.facilities,a.derived)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as stream:json.dump(r,stream,indent=2)
    print(json.dumps(r,indent=2));return 0 if r['status']=='quality_checked' else 1


if __name__=='__main__':raise SystemExit(main())
