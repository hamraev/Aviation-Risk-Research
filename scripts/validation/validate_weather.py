"""Audit a GHCNh station-year and optionally create a lossless-column month subset."""
import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb

from scripts.download.http_download import file_sha256
from scripts.validation.validate_bts import month_dates
from scripts.validation.validate_table import validate


def weather_profile(path,station,months,output_dir,derived_dir=None):
    path=Path(path);output_dir=Path(output_dir)
    for month in months:month_dates(month)
    if output_dir.exists():raise FileExistsError('Report directory exists')
    output_dir.mkdir(parents=True)
    required=['STATION','DATE','Year','Month','Day','Hour','Minute','wind_speed','visibility','precipitation']
    report=validate(path,required=required,date_column='DATE',station_column='STATION',expected_station=station)
    con=duckdb.connect()
    con.execute("SET memory_limit='512MB'")
    monthly=[]
    try:
        for month in months:
            expected=month_dates(month)
            count,invalid=con.execute('''SELECT count(*),count(*) FILTER (WHERE try_cast(DATE AS TIMESTAMP) IS NULL)
                FROM read_parquet(?) WHERE Year=? AND Month=?''',[str(path),month[:4],month[5:]]).fetchone()
            rows=con.execute('''SELECT DISTINCT date_trunc('hour',try_cast(DATE AS TIMESTAMP))
                FROM read_parquet(?) WHERE Year=? AND Month=?''',[str(path),month[:4],month[5:]]).fetchall()
            observed={r[0].strftime('%Y-%m-%dT%H:00:00') for r in rows if r[0]}
            expected_hours={day+f'T{hour:02}:00:00' for day in expected for hour in range(24)}
            item={'month':month,'record_count':count,'invalid_timestamps_in_selected_rows':invalid,
                  'expected_clock_hours':len(expected_hours),'observed_clock_hours':len(observed),
                  'missing_clock_hours':sorted(expected_hours-observed),
                  'time_basis':'Source DATE clock bins; no timezone conversion or UTC assertion made',
                  'source_sha256':report['sha256']}
            if derived_dir:
                if invalid or not count or report['status']!='quality_checked':
                    raise ValueError('Cannot subset a source that failed the implemented validation checks')
                destination=Path(derived_dir)/f'GHCNh_{station}_{month}.parquet'
                destination.parent.mkdir(parents=True,exist_ok=True)
                if destination.exists():raise FileExistsError(destination)
                with tempfile.NamedTemporaryFile(dir=destination.parent,suffix='.part',delete=False) as f:tmp=Path(f.name)
                target=str(tmp).replace("'","''")
                con.execute(f"COPY (SELECT * FROM read_parquet(?) WHERE Year=? AND Month=?) TO '{target}' (FORMAT PARQUET, COMPRESSION ZSTD)",[str(path),month[:4],month[5:]])
                actual=con.execute('SELECT count(*) FROM read_parquet(?)',[str(tmp)]).fetchone()[0]
                if actual!=count:raise ValueError('Derived row count mismatch')
                os.link(tmp,destination);tmp.unlink()
                item.update(derived_path=str(destination),derived_sha256=file_sha256(destination),
                            transformation='Only Year/Month selection; all columns, original nulls and rows in the selected month retained')
            monthly.append(item)
    finally:con.close()
    report['monthly_coverage']=monthly
    report['source_unchanged']=file_sha256(path)==report['sha256']
    if not report['source_unchanged']:report['status']='blocked'
    (output_dir/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path);p.add_argument('--station',required=True);p.add_argument('--month',action='append',required=True)
    p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--derived-dir',type=Path)
    a=p.parse_args();r=weather_profile(a.file,a.station,a.month,a.output_dir,a.derived_dir)
    print(json.dumps({k:r.get(k) for k in ['status','record_count','column_count','monthly_coverage','errors']},indent=2))
    return 0 if r['status']=='quality_checked' else 1


if __name__=='__main__':raise SystemExit(main())
