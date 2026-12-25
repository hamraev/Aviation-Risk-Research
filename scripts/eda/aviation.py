"""Retrospective carrier-day reports from verified BTS caches, not outage labels."""
import argparse
import json
from datetime import date, timedelta
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from scripts.utilities.bts_access import _database
from scripts.validation.validate_bts import sha256
from . import run

TARGETS = {
    'cancellation_rate': ('scheduled_flights', 'Cancellation share', 'Scheduled flight records; 0.01 means 1%.'),
    'departure_minutes': ('departures_observed', 'Mean departure delay (minutes)', 'Only rows with recorded DepDelay; early departures are negative.'),
    'arrival_minutes': ('arrivals_observed', 'Mean arrival delay (minutes)', 'Only rows with recorded ArrDelay; early arrivals are negative.'),
}
NOTES = {
    'origin_count': 'More origins may spread local risk or increase coordination costs. No universal direction.',
    'origin_concentration': 'Sum of squared departure shares. Risk may rise sharply if a dominant base is constrained, but concentration elsewhere may insulate the network.',
    'flights_per_route': 'More scheduled departures per directed route could provide substitutes, or strain resources. Not seat availability or spare capacity.',
    'schedule_vs_prior_week': 'Today’s schedule divided by the previous seven days’ mean. Above-normal loads could raise disruption near capacity. Weekday mix matters; not utilization.',
    'prior_week_cancel_share': 'Higher prior cancellation shares may persist or revert after disruptions. Seven complete calendar days only, excluding today.',
    'prior_week_departure_minutes': 'Longer recorded delays may precede continuing backlogs. Cancellations can remove late departures, weakening or reversing the relationship.',
    'prior_day_cancel_share': 'B1 · Upward if disruption persists, possibly flattening as capacity returns. Previous calendar day only; a gap is unknown. Retrospective BTS releases are not live forecasts.',
    'scheduled_flights': 'C1 · No fixed slope. Scale can absorb disruptions or strain capacity. Compare within carrier; volume alone does not raise a share or mean.',
    'directed_routes': 'C3 · Possibly upward at high breadth if coordination becomes harder; alternate routes could reverse this. Strong overlap with schedule size.',
    'largest_origin_share': 'D1 · Possibly upward and steeper at high concentration if the busiest origin is constrained; otherwise flat or reversed. Not a verified hub or outage location.',
    'weekday': 'G1 · Weekly peaks or troughs, not a linear weekday effect. No specific peak assumed; schedule mix changes across the week.',
    'calendar_month': 'G2 · Potential seasonal peaks, not a trend. Each month here occurs in only one year; month and year effects cannot be separated reliably.',
    'carrier': 'Reporting carrier · Unordered differences, no expected ranking. Network, reporting scope and schedule mix differ; not a measure of resilience.',
}


def hypotheses(target):
    """Mechanisms to check, not signs inferred from the observed portfolio."""
    notes = NOTES.copy()
    if target != 'cancellation_rate':
        arrival = target == 'arrival_minutes'
        notes.update({
            'prior_day_cancel_share': 'B1 · Higher delays if a backlog carries over. The curve may flatten or turn down if severely delayed flights are cancelled instead. Use only the immediately preceding date.',
            'scheduled_flights': 'C1 · Flat below capacity, then potentially rising as queues form. A larger carrier may also have more resources; compare like schedules.',
            'directed_routes': 'C3 · More routes may spread late aircraft across the network, raising delays, or allow substitutions. No fixed slope after accounting for schedule size.',
            'largest_origin_share': ('D1 · A departure bottleneck may carry through to arrival, but schedule buffers can flatten the increase. This is origin concentration, not destination congestion.'
                                     if arrival else 'D1 · Departure delay may rise sharply if a dominant origin is constrained. A well-resourced base could instead shorten queues.'),
            'weekday': 'G1 · A repeating weekly pattern is plausible if departure banks differ by day. No ordered effect or predetermined peak.',
            'calendar_month': 'G2 · Seasonal peaks are plausible if weather or demand varies. Each month occurs in only one year here; do not infer a seasonal cycle.',
            'carrier': 'Unordered differences. Schedule buffers and the mix of flights with recorded times can shift means. No carrier ranking assumed.',
        })
    return notes


def aggregate(db):
    db.execute("""
        create table flights as select FlightDate::date as day_key,
        nullif(trim(DOT_ID_Reporting_Airline::varchar),'') as carrier,
        nullif(trim(OriginAirportID::varchar),'') as orig, nullif(trim(DestAirportID::varchar),'') as dest,
        nullif(Cancelled,'')::double as cancelled_flag,
        nullif(DepDelay,'')::double as dep, nullif(ArrDelay,'')::double as arr
        from source_flights""")
    if db.execute("""select count(*) from flights where day_key is null or carrier is null
        or orig is null or dest is null or cancelled_flag is null or cancelled_flag not in (0,1)""").fetchone()[0]:
        raise ValueError('Incomplete grouping keys or invalid cancellation flag')
    db.execute("""
        create table daily as with origins as (
          select carrier,day_key,orig,count(*) as n,count(distinct dest) as routes,
                 sum(cancelled_flag) as cancellations, sum(dep) as d, count(dep) as nd,
                 sum(arr) as a, count(arr) as na from flights group by 1,2,3
        ), totals as (
          select carrier,day_key,sum(n)::bigint as scheduled_flights,
                 sum(routes)::bigint as directed_routes,max(n)/sum(n) as largest_origin_share,
                 count(*) as origin_count, sum(n*n)/pow(sum(n),2) as origin_concentration,
                 sum(n)/sum(routes) as flights_per_route,
                 sum(cancellations) as cancelled_count, sum(d) as departure_sum,
                 sum(cancellations)/sum(n) as cancellation_rate,
                 sum(nd)::bigint as departures_observed,sum(na)::bigint as arrivals_observed,
                 sum(d)/nullif(sum(nd),0) as departure_minutes,
                 sum(a)/nullif(sum(na),0) as arrival_minutes
          from origins group by 1,2
        )
        , history as (
          select *, case when count(*) over w=7 then sum(cancelled_count) over w / sum(scheduled_flights) over w end as prior_week_cancel_share,
          case when count(*) over w=7 then sum(departure_sum) over w / nullif(sum(departures_observed) over w,0) end as prior_week_departure_minutes,
          case when count(*) over w=7 then scheduled_flights / avg(scheduled_flights) over w end as schedule_vs_prior_week
          from totals window w as (partition by carrier order by day_key
              range between interval 7 day preceding and interval 1 day preceding)
        )
        select t.*,p.cancellation_rate as prior_day_cancel_share,
               strftime(t.day_key,'%u %a') as weekday,strftime(t.day_key,'%m %b') as calendar_month
        from history t left join totals p on p.carrier=t.carrier and p.day_key=t.day_key-1
        order by t.day_key,t.carrier""")
    if not db.execute("""select
        sum(scheduled_flights)=(select count(*) from flights)
        and round(sum(cancellation_rate*scheduled_flights))=(select sum(cancelled_flag) from flights)
        and sum(departures_observed)=(select count(dep) from flights)
        and sum(arrivals_observed)=(select count(arr) from flights) from daily""").fetchone()[0]:
        raise ValueError('Carrier-day exposure reconciliation failed')


def ord_pilot(db, temp, months):
    """Compare flights originating at ORD with local daily context only."""
    selected = sorted(set(months) & {'2023-01','2024-07'})
    if not selected:
        return
    db.read_parquet([f'data/raw/noaa/GHCNh_USW00094846_{m[:4]}.parquet' for m in selected]).create_view('weather')
    db.read_parquet([f'data/interim/faa/OPSNET_operations_ORD_{m}.parquet' for m in selected]).create_view('operations')
    db.execute("""
        create table pilot as with wx as (
          select timezone('America/Chicago', timezone('UTC', "DATE"::timestamp))::date as day_key,
            max(wind_speed) filter(where wind_speed_quality_code in ('1','5')) as peak_reported_wind,
            min(temperature) filter(where temperature_quality_code in ('1','5')) as minimum_temperature
          from weather where station='USW00094846' group by 1
        ), ops as (
          select strptime(source_date,'%m/%d/%Y')::date as day_key,
            replace(total_operations,',','')::integer as reported_operations
          from operations where facility='ORD'
        ), bts as (
          select FlightDate::date as day_key,count(*) as scheduled,
            sum(Cancelled::double) as cancelled_count, count(distinct DestAirportID) as destinations
          from source_flights where Origin='ORD' and strftime(FlightDate::date,'%Y-%m') in (select unnest(?))
          group by 1
        )
        select *,cancelled_count/scheduled as cancellation_share from bts
        left join wx using(day_key) left join ops using(day_key) order by day_key
    """, [selected])
    n, days, ops, wind, temp_days = db.sql("""select count(*),count(distinct day_key),
        count(reported_operations),count(peak_reported_wind),count(minimum_temperature) from pilot""").fetchone()
    if n != days or days != 31*len(selected):
        raise ValueError('Unexpected ORD pilot day count or duplicate keys')
    path = str(Path(temp)/'ord.parquet')
    db.table('pilot').write_parquet(path)
    notes = {
        'peak_reported_wind':'Higher wind may raise cancellations beyond operating limits. A daily maximum is not a gust or runway crosswind.',
        'minimum_temperature':'Cold extremes could increase cancellations through deicing constraints. Season and year are confounded.',
        'reported_operations':'Realized traffic may fall when flights cancel. This same-day outcome is not available capacity or a forecast input.',
        'destinations':'More destinations may diversify local exposures or complicate coordination. No fixed slope.',
    }
    run(dict(input=path, title='ORD · Daily cancellation share · provisional weather alignment',
             target='cancellation_share',target_type='rate',numerator='cancelled_count',
             exposure='scheduled',date='day_key',observation_unit='ORD departure date',
             features=list(notes),feature_notes=notes,post_outcome=['reported_operations','peak_reported_wind','minimum_temperature'],
             context=['ORD only: '+', '.join(selected)+'. Weather timestamps assumed UTC, converted to Chicago dates. FAA dates treated as local.',
                      'NOAA source values, codes 1 and 5 only; units, QC and within-day completeness need verification. Same-day context, not a forecast.',
                      'FAA operations include other traffic and are not capacity.'],
             output='reports/eda/ord_context.html',summary_csv='reports/eda/ord_context.csv'))
    print('ORD days / operations / wind / temperature:',days,ops,wind,temp_days)


def weekday_baseline(db, *, carrier, start, end, reference_dates):
    """Pool scheduled-flight exposure by weekday on user-reviewed pre-event dates."""
    left, right = map(date.fromisoformat, (start, end))
    dates = [date.fromisoformat(value) for value in reference_dates]
    if not dates or len(dates) != len(set(dates)) or max(dates) >= left or right < left:
        raise ValueError('Supply distinct, reviewed reference dates strictly before the event window')
    rows = db.execute("""select day_key, scheduled_flights, cancelled_count from daily
                        where carrier=? and day_key in (select unnest(?::date[]))""",
                      [carrier, dates]).fetchall()
    if {day for day, _, _ in rows} != set(dates) or len(rows) != len(dates):
        raise ValueError('Reference dates must each have one covered carrier-day')
    if any(not 0 <= cancelled <= scheduled or scheduled <= 0 for _, scheduled, cancelled in rows):
        raise ValueError('Invalid reference exposure or cancellations')
    by_weekday = {}
    for day, scheduled, cancelled in sorted(rows):
        by_weekday.setdefault(day.weekday(), []).append(
            dict(date=day.isoformat(), scheduled=scheduled, cancelled=int(cancelled)))
    expected = {}
    for offset in range((right-left).days+1):
        day = left + timedelta(days=offset)
        references = by_weekday.get(day.weekday())
        if not references:
            raise ValueError(f'No reference exposure for weekday of {day}')
        expected[day.isoformat()] = (sum(row['cancelled'] for row in references)
                                     / sum(row['scheduled'] for row in references))
    return expected, by_weekday


def recovery(db, *, carrier, start, end, tolerance, consecutive_days, source, baseline_notes,
             baseline=None, reference_dates=None):
    """One explicitly bounded carrier window. Rates and tolerance are fractions."""
    left, right = map(date.fromisoformat, (start, end))
    if (left > right or not source or not baseline_notes or not carrier or
            type(consecutive_days) is not int or consecutive_days < 1 or not 0 <= tolerance <= 1):
        raise ValueError('Specify evidence, carrier, ordered dates, baseline notes, tolerance and positive run length')
    if (baseline is None) == (reference_dates is None):
        raise ValueError('Supply exactly one of baseline or reference_dates')
    references = None
    if reference_dates is not None:
        baseline, references = weekday_baseline(db, carrier=carrier, start=start, end=end,
                                               reference_dates=reference_dates)
    rows = db.execute("""select day_key,scheduled_flights,cancelled_count from daily
        where carrier=? and day_key between ? and ? order by day_key""",[carrier,left,right]).fetchall()
    if [row[0] for row in rows] != [left+timedelta(days=i) for i in range((right-left).days+1)]:
        raise ValueError('Incomplete carrier-day window; do not bridge missing dates')
    series, total, streak = [], 0., 0
    breach = confirmed = onset = None
    for day, flights, cancelled in rows:
        if not 0 <= cancelled <= flights or flights <= 0:
            raise ValueError(f'Invalid event exposure or cancellations: {day}')
        key = day.isoformat()
        rate = baseline.get(key)
        if type(rate) not in (int,float) or not 0 <= rate <= 1:
            raise ValueError('Missing or invalid baseline: '+key)
        excess = cancelled - flights * rate
        total += excess
        series.append(dict(date=key, scheduled=flights, cancelled=int(cancelled),
                           baseline=rate, excess=excess, cumulative=total))
        if confirmed is not None:
            continue
        if cancelled/flights > rate + tolerance + 1e-12:
            breach = breach or day
            streak = 0
        elif breach:
            streak += 1
            if streak == consecutive_days:
                confirmed = day
                onset = rows[len(series)-streak][0]
    return dict(carrier=carrier, start=start, end=end, source=source, baseline_notes=baseline_notes,
                baseline_method='matched_weekday' if references is not None else 'supplied_rates',
                reference_days_by_weekday=references,
                tolerance=tolerance, consecutive_days=consecutive_days,
                status='confirmed' if confirmed else 'right_censored' if breach else 'no_breach',
                first_breach=breach, recovery_start=onset, confirmed_on=confirmed,
                duration_days=(onset-left).days if onset else None,
                signed_excess=total, daily=series)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('config/aviation_eda.json'))
    parser.add_argument('--recovery-only', action='store_true', help='Write recovery results without regenerating dashboards')
    parser.add_argument('--recovery-output', type=Path, default=Path('reports/eda/aviation_recovery.json'))
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text())
    settings = cfg.pop('recovery', None)
    sensitivity = cfg.pop('recovery_sensitivity', {})
    if not settings and (args.recovery_only or sensitivity):
        parser.error('Recovery-only and sensitivity runs require a recovery configuration')
    months, targets = cfg.pop('months'), cfg.pop('targets')
    pilot = cfg.pop('ord_pilot', False)
    if not set(cfg['features']) <= NOTES.keys():
        raise ValueError('Choose documented features only; exclude same-day outcomes and observation counts')
    if not months or len(set(months)) != len(months) or not targets or not set(targets) <= TARGETS.keys():
        raise ValueError('Check months and targets')
    files, expected = [], 0
    for month in months:
        if not re.fullmatch(r'\d{4}-\d{2}', month):
            raise ValueError(month)
        path = Path('data/interim/bts') / (month+'.parquet')
        meta = json.loads(path.with_suffix('.json').read_text())
        if meta['rows'] <= 0:
            raise ValueError(f'Empty cache: {month}')
        if sha256(path) != meta['parquet_sha256']:
            raise ValueError(f'Cache checksum mismatch: {month}')
        files.append(str(path))
        expected += meta['rows']
    with TemporaryDirectory() as temp:
        dataset = str(Path(temp)/'daily.parquet')
        with _database() as db:
            for path in files:
                source = db.read_parquet(path)
                required = {'FlightDate','DOT_ID_Reporting_Airline','OriginAirportID',
                            'DestAirportID','Cancelled','DepDelay','ArrDelay'}
                if required - set(source.columns):
                    raise ValueError(f'Missing columns in {path}: {required - set(source.columns)}')
            db.read_parquet(files, union_by_name=True).create_view('source_flights')
            aggregate(db)
            if db.sql('select count(*) from flights').fetchone()[0] != expected:
                raise ValueError('Cache row mismatch')
            if settings:
                result = recovery(db, **settings)
                if sensitivity:
                    result['sensitivity'] = {
                        label: recovery(db, **(settings | rule))
                        for label, rule in sensitivity.items()
                    }
                out = args.recovery_output
                if out.suffix != '.json' or not out.resolve().is_relative_to(Path('reports/eda').resolve()):
                    parser.error('Recovery output must be a JSON file under reports/eda')
                out.parent.mkdir(parents=True,exist_ok=True)
                out.write_text(json.dumps(result,default=str,indent=2))
                print(out, result['status'])
            if args.recovery_only:
                return
            db.table('daily').write_parquet(dataset)
            if pilot:
                ord_pilot(db, temp, months)
        for target in targets:
            weight, title, scope = TARGETS[target]
            prefix = 'reports/eda/aviation_'+target
            config = dict(cfg,input=dataset,target=target,exposure=weight,date='day_key',
                          observation_unit='Reporting carrier × flight date',
                          target_type='proportion' if target=='cancellation_rate' else 'signed',
                          title='BTS · '+title,output=prefix+'.html',summary_csv=prefix+'.csv',
                          feature_notes=hypotheses(target),
                          aviation_targets={t:TARGETS[t][1] for t in targets},
                          context=[scope, 'Months: '+', '.join(months),
                          'Retrospective schedule and lag values are not verified as available at forecast time.',
                          'All reported flights, not identified incidents. Repeated carriers and shared dates. No causal or recovery estimate.',
                          'Profiles and correlations describe unweighted carrier-days. One-way means use flight exposure. Hypotheses are not findings.',
                          'Delays are conditional on being recorded: cancellations can remove would-be late flights.'])
            result = run(config)
            print(expected, 'flights;', result['rows'], 'carrier-days;', config['output'])


if __name__ == '__main__':
    main()
