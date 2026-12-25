import duckdb
import pytest

from scripts.eda.aviation import recovery


def test_weekday_baseline_weights_and_preserves_reference_dates():
    with duckdb.connect() as db:
        db.execute("""create table daily as select * from (values
            ('X',date '2024-07-05',20,2), ('X',date '2024-07-12',80,0),
            ('X',date '2024-07-19',100,12), ('Y',date '2024-07-12',80,80)
            ) t(carrier,day_key,scheduled_flights,cancelled_count)""")
        settings = dict(carrier='X', start='2024-07-19', end='2024-07-19',
                        tolerance=0, consecutive_days=1, source='fixture', baseline_notes='invented',
                        reference_dates=['2024-07-05','2024-07-12'])
        result = recovery(db, **settings)
        assert result['daily'][0]['baseline'] == pytest.approx(.02)
        assert result['signed_excess'] == pytest.approx(10)
        assert result['reference_days_by_weekday'][4][1]['scheduled'] == 80
        assert result['status'] == 'right_censored'
        for dates in [['2024-07-19'], ['2024-07-05','2024-07-05'], ['2024-07-06']]:
            with pytest.raises(ValueError):
                recovery(db, **dict(settings, reference_dates=dates))


def test_history_and_recovery():
    with duckdb.connect() as db:
        db.execute("""create view source_flights as select date '2024-01-01'+i::int FlightDate,
            'X' DOT_ID_Reporting_Airline,'1' OriginAirportID,'2' DestAirportID,
            if(i in (0,2,7),'1','0') Cancelled, i::varchar DepDelay,'' ArrDelay
            from range(10) r(i) where i<>8""")
        aggregate(db)
        assert db.sql("""select prior_week_cancel_share,prior_week_departure_minutes,
            schedule_vs_prior_week,origin_count,origin_concentration,flights_per_route
            from daily where day_key='2024-01-08'""").fetchone() == pytest.approx((2/7,3,1,1,1,1))
        assert db.sql('select count(prior_week_cancel_share) from daily').fetchone() == (1,)
        c = dict(carrier='X',start='2024-01-01',end='2024-01-05',tolerance=0,
                 consecutive_days=2,source='fixture',baseline_notes='invented',
                 baseline={f'2024-01-0{i}':.25 for i in range(1,6)})
        result = recovery(db,**c)
        assert result['signed_excess'] == .75 and result['duration_days'] == 3
        assert str(result['confirmed_on']) == '2024-01-05'
        assert recovery(db,**dict(c,end='2024-01-04'))['status']=='right_censored'
        assert recovery(db,**dict(c,start='2024-01-04'))['status']=='no_breach'
        with pytest.raises(ValueError,match='Incomplete'):
            recovery(db,**dict(c,end='2024-01-10'))
        with pytest.raises(ValueError,match='baseline'):
            recovery(db,**dict(c,baseline={}))

from scripts.eda.aviation import aggregate, hypotheses, NOTES, TARGETS
from scripts.eda.oneway import scatter


def test_calendar_and_exposure():
    with duckdb.connect() as db:
        db.execute("""create view source_flights as select * from (values
            ('2024-05-31','A','1','2','0','-3',''),
            ('2024-05-31','A','1','2','1','',''),
            ('2024-05-31','A','2','1','0','5','2'),
            ('2024-06-01','A','1','2','1','',''),
            ('2024-06-01','B','1','2','0','1','1'),
            ('2024-06-03','A','1','2','0','1','1'))
            t(FlightDate,DOT_ID_Reporting_Airline,OriginAirportID,DestAirportID,Cancelled,DepDelay,ArrDelay)""")
        aggregate(db)
        assert db.sql("""select scheduled_flights,directed_routes,largest_origin_share,
            cancellation_rate,departure_minutes,arrival_minutes from daily order by day_key limit 1""").fetchone() == pytest.approx((3,2,2/3,1/3,1,2))
        assert db.sql("""select prior_day_cancel_share,departure_minutes from daily
            where day_key>'2024-05-31' order by day_key,carrier""").fetchall() == [(1/3,None),(None,1),(None,1)]


def test_precise_fraction_grid():
    with duckdb.connect() as db:
        db.execute('create table base as select 0.31::double as x, 0.31::double as y')
        p = dict(minimum=0.,maximum=0.7751403777437468,observed=1)
        assert scatter(db,dict(col='x',profile=p),p)[0]['count'] == 1
    for target in TARGETS:
        assert hypotheses(target).keys() == NOTES.keys()
