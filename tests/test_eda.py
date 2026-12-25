"""Small known portfolios and offline, synthetic-only integration checks."""
import json
from pathlib import Path

import duckdb
import pytest

from scripts.eda import analyze, clean, run
from scripts.eda.synthetic import generate


@pytest.fixture
def portfolio(tmp_path):
    path = tmp_path / 'policies.parquet'
    with duckdb.connect() as db:
        db.sql("""select * from (values
            (1,'A',1,1,2,1,2,1,0,1,DATE '2025-01-01'),
            (2,'A',1,3,0,1,4,2,0,0,DATE '2025-01-02'),
            (3,'B',2,2,2,1,6,3,1,1,DATE '2025-03-01'),
            (4,'C',3,0,0,1,8,4,1,0,DATE '2025-03-02'),
            (5,NULL,4,2,0,1,10,5,0,0,DATE '2025-03-03')
        ) t(policy_id,territory,event_id,exposure,claims,constant,pages,age,censored,flag,day)
        """).project('*, claims::DOUBLE/nullif(exposure,0) as frequency, age as duplicate').write_parquet(str(path))
    return dict(input=str(path), observation_unit='policy', target='frequency', target_type='rate',
                numerator='claims', exposure='exposure', features=['territory','age','flag','constant'],
                bins={'age':[0,2,2.5,5]}, binary=['flag'], event_id='event_id', date='day',
                min_exposure=3, output=str(tmp_path/'demo.html'), summary_csv=str(tmp_path/'summary.csv'))


def calculate(c, **updates):
    with duckdb.connect() as db:
        return clean(analyze(db, dict(c, **updates)))


def test_pooled_rate_and_nulls(portfolio):
    result = calculate(portfolio)
    assert result['target']['profile']['overall_rate'] == .5
    assert 'mean' not in result['target']['profile']
    a,b,c,missing = result['features'][0]['groups']
    assert a['rate'] == .5 and a['exposure_pct'] == 50
    assert b['rate'] == 1 and b['relativity'] == 2 and b['difference'] == .5
    assert b['relative_difference'] == 1 and b['low_exposure']
    assert c['rate'] is None and c['eligible'] == 0
    assert c['exposure'] == 0
    assert result['features'][1]['ecdf'] == [
        {'endpoint': i, 'fraction': i/5} for i in range(1, 6)]
    assert missing['missing'] and missing['records'] == 1 and missing['rate'] == 0
    assert result['summary'][0]['exposure_coverage_pct'] == 75
    assert result['features'][1]['groups'][1]['records'] == 0
    assert result['features'][1]['groups'][1]['rate'] is None
    assert result['features'][3]['profile']['distinct'] == 1
    # Flag 1 has four claims over three exposure units; flag 0 has none over five.
    assert result['features'][2]['binary_difference'] == pytest.approx(4/3)
    assert result['features'][2]['binary_relative_difference'] is None
    assert any('shared-event' in w for w in result['warnings'])


def test_censoring_and_time(portfolio):
    result = calculate(portfolio,target='pages',target_type='duration',censor='censored',
                       exposure=None,numerator=None,periods={'First':['2025-01-01','2025-01-31'],
                                                          'Last':['2025-03-01','2025-03-31']})
    p = result['target']['profile']
    assert p['censored'] == 2 and p['observed'] == 3
    assert p['mean'] == pytest.approx(16/3)
    monthly = [r for r in result['features'][0]['monthly'] if r['group']=='All records']
    assert monthly[0]['psi'] == 0 and monthly[1]['gap'] and monthly[2]['psi'] > 0
    assert monthly[1]['rate'] is None
    assert len({r['period'] for r in result['target']['periods']}) == 2


def test_association_metrics(portfolio):
    result = calculate(portfolio, target='pages',target_type='continuous',numerator=None,
                       exposure=None,features=['age','duplicate','constant','territory','flag'])
    assert result['summary'][0]['pearson'] == pytest.approx(1)
    assert result['summary'][0]['spearman'] == pytest.approx(1)
    assert result['matrices']['pearson']['values'][0][1] == pytest.approx(1)
    assert result['matrices']['eta']['values'][0][3] is not None
    assert result['matrices']['cramers_v']['values'][3][4] is not None
    assert result['summary'][2]['pearson'] is None
    assert any('Potential duplicate' in w for w in result['warnings'])


def test_intervals_and_leakage(portfolio):
    opts = dict(target='flag', target_type='binary', numerator=None, exposure=None,
                interval='wilson', independent_trials=True,availability={'age':'day'})
    repeat = calculate(portfolio,**opts)
    assert repeat['features'][0]['groups'][0]['lower_ci'] is None
    result = calculate(portfolio,event_id='policy_id',**opts)
    a = result['features'][0]['groups'][0]
    assert a['lower_ci'] == pytest.approx(.0945312, abs=1e-6)
    assert result['summary'][2]['association'] == pytest.approx(1)
    assert result['summary'][2]['mutual_information'] > 0
    assert 'Leakage' in result['summary'][2]['warnings']


def test_configuration(portfolio):
    for update in [dict(features=[]),dict(observation_unit=''),dict(numerator=None),
                   dict(exposure=None),dict(bins={'age':[3,1]}),dict(features=['absent']),
                   dict(target_type='binary',target='age',numerator=None)]:
        with pytest.raises(ValueError):
            calculate(portfolio,**update)
    result = calculate(portfolio,missing='exclude',excluded=['constant'],group_by=['flag'])
    assert len(result['features'])==3
    assert len(result['features'][0]['groups'])==3 and result['features'][0]['strata']


@pytest.mark.parametrize('kind,field', [('binary','any_claim'),('count','claim_count'),
    ('signed','net_adjustment'),('proportion','paid_fraction'),('duration','duration_days'),
    ('continuous','claim_amount'),('rate','claim_rate')])
def test_synthetic_types(tmp_path,kind,field):
    c = json.loads(Path('config/eda_example.json').read_text())
    c.update(input=str(generate(tmp_path/'demo.parquet',rows=1200)),target_type=kind,target=field)
    if kind!='rate':
        c.update(numerator=None, exposure=None)
    if kind=='duration':
        c['censor']='censored'
    result = calculate(c)
    assert result['rows']==1200 and len(result['features'])==5
    json.dumps(result,allow_nan=False)


def test_report(portfolio):
    p = run(dict(portfolio,title='</script><script>bad()'))
    html = Path(portfolio['output']).read_text()
    assert 'plotly.js' in html.lower() and '<script src=' not in html
    assert '</script><script>bad()' not in html
    assert len(p['features']) == 4
    assert Path(portfolio['summary_csv']).read_text().startswith('feature,type,')


def test_display_sample_only(portfolio):
    first = calculate(portfolio, scatter_sample=2)
    age = first['features'][1]
    assert age['sampled_rows'] == 2
    assert age['scatter'] == calculate(portfolio,scatter_sample=2)['features'][1]['scatter']
    assert age['groups'] == calculate(portfolio)['features'][1]['groups']


def test_csv_zero_exposure_and_timing(portfolio,tmp_path):
    p = tmp_path/'claims.csv'
    p.write_text('id,frequency,exposure,claims,day,known,age\n'
                 '001,,0,0,2025-01-01,2025-01-02,3\n'
                 '002,,0,0,2025-01-02,2025-01-01,4\n')
    result = calculate(portfolio,input=str(p),features=['id','age'],numeric=['age'],
                       event_id='id',availability={'age':'known'})
    assert result['target']['profile']['overall_rate'] is None
    assert result['features'][0]['type']=='categorical'
    assert result['features'][0]['groups'][0]['group']=='001'
    assert '1 post-cutoff' in result['summary'][1]['warnings']
    assert all(row['relativity'] is None for row in result['features'][0]['groups'])
