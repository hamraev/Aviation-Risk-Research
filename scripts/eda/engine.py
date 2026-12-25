"""DuckDB input projection and full-population numeric summaries."""
import math
from pathlib import Path
import re

TYPES = {'binary', 'continuous', 'count', 'signed', 'proportion', 'rate', 'duration'}


def rows(db, sql, params=None):
    cur = db.execute(sql, params or [])
    names = [d[0] for d in cur.description]
    return [dict(zip(names, row)) for row in cur.fetchall()]


def ident(name):
    return '"' + name.replace('"', '""') + '"'


def text(name):
    return f"nullif(cast({ident(name)} as varchar),'')"


def num(name):
    return f'cast({text(name)} as double)' if name else 'NULL::DOUBLE'


def validate(c):
    for key in ('input', 'target', 'target_type', 'features', 'observation_unit'):
        if not c.get(key):
            raise ValueError(f'Explicit {key} required')
    if 'exposure' not in c:
        raise ValueError('Supply exposure or explicitly use null')
    if c['target_type'] not in TYPES:
        raise ValueError('Unknown target type')
    if c['target_type'] == 'rate' and not (c.get('numerator') and c['exposure']):
        raise ValueError('Rates require numerator and exposure')
    if c.get('numerator') and c['target_type'] != 'rate':
        raise ValueError('Numerator applies to rate targets only')
    if c.get('censor') and c['target_type'] != 'duration':
        raise ValueError('Censor applies to duration only')
    if c.get('missing', 'separate') not in ('separate', 'exclude'):
        raise ValueError('missing must be separate or exclude')
    for key in ('features','binary','categorical','numeric','group_by','excluded','post_outcome'):
        v = c.get(key, [])
        if not isinstance(v, list) or not all(isinstance(i, str) and i for i in v) or len(set(v)) != len(v):
            raise ValueError(f'{key} must be a list of distinct column names')
    for key in ('quantile_bins', 'max_categories'):
        value = c.get(key, 10)
        if type(value) is not int or not 2 <= value <= 100:
            raise ValueError(f'{key} must be 2–100')
    for key in ('correlation_threshold', 'rare_fraction'):
        if not 0 <= c.get(key, .9) <= 1:
            raise ValueError(key)
    if not 0 <= c.get('min_exposure', 0) < math.inf:
        raise ValueError('min_exposure')
    if c.get('availability') and not (c.get('cutoff') or c.get('date')):
        raise ValueError('Availability timestamps require a cutoff column or date')
    if c.get('periods') and not c.get('date'):
        raise ValueError('Periods require date')
    if 'scatter_sample' in c and (type(c['scatter_sample']) is not int or c['scatter_sample'] < 1):
        raise ValueError('scatter_sample must be a positive integer')
    overrides = sum((c.get(k, []) for k in ('numeric','categorical','binary')), [])
    if len(set(overrides)) != len(overrides):
        raise ValueError('Conflicting feature type overrides')
    if c.get('interval') not in (None, 'wilson'):
        raise ValueError('Only explicit Wilson intervals are supported')


def prepare(db, c, warnings):
    validate(c)
    path = Path(c['input']).resolve(strict=True)
    if not path.is_file() or any(ch in str(path) for ch in '*?[]'):
        raise ValueError('Supply one local file without wildcard characters')
    if path.suffix.lower() == '.parquet':
        source = db.read_parquet(str(path), hive_partitioning=False)
    elif path.suffix.lower() == '.csv':
        source = db.read_csv(str(path), header=True, all_varchar=True)
    else:
        raise ValueError('Input must be Parquet or CSV')
    source.create_view('source_data')
    schema = dict(zip(source.columns, map(str, source.types)))
    features = [f for f in c['features'] if f not in c.get('excluded', [])]
    if not features:
        raise ValueError('No features remain after explicit exclusions')
    if set(c.get('excluded', [])) & set(c['features']):
        warnings.append('Excluded features omitted by explicit configuration.')
    required = features + c.get('group_by', []) + list(c.get('availability', {}).values())
    required += [c[k] for k in ('target','exposure','numerator','date','event_id','censor','cutoff')
                 if c.get(k)]
    if set(required) - set(schema):
        raise ValueError(f'Missing columns: {sorted(set(required) - set(schema))}')
    specs, projection = [], []
    for i, name in enumerate(features):
        notes = []
        identifier = bool(re.search(r'(^|[_\s])(id|key|identifier|code|number)($|[_\s])', name, re.I)
                          or name.endswith(('ID', 'Id', 'Identifier', 'Code', 'Number')))
        kind = 'numeric' if re.match('^(U?((TINY|SMALL|BIG|HUGE)?INT|FLOAT|DOUBLE)|DECIMAL)',schema[name]) else 'categorical'
        if identifier or name == c.get('event_id'):
            kind = 'categorical'
            notes.append('Identifier-like field: check cardinality and privacy.')
        for override in ('categorical', 'numeric', 'binary'):
            if name in c.get(override, []):
                kind = override
        if name == c['target'] or name in (c.get('numerator'), c.get('exposure'), c.get('censor')):
            notes.append('Leakage risk: target or direct calculation component.')
        if name in c.get('post_outcome', []):
            notes.append('Post-outcome information declared.')
        if name in c.get('bins', {}) and kind != 'numeric':
            raise ValueError(f'{name}: declare numeric before binning')
        col = f'x{i}'
        projection.append(f"{num(name) if kind == 'numeric' else text(name)} as {col}")
        if name in c.get('availability', {}):
            stamp = text(c['availability'][name])
            cutoff = text(c.get('cutoff') or c['date'])
            projection.append(f'cast({stamp} as timestamptz) > cast({cutoff} as timestamptz) as late{i}')
        specs.append(dict(name=name, col=col, bin=f'b{i}', type=kind, warnings=notes))
    kind = c['target_type']
    target = num(c['target'])
    censor = num(c.get('censor')) if c.get('censor') else '0'
    date = f"cast({text(c['date'])} as timestamptz)" if c.get('date') else 'NULL::TIMESTAMPTZ'
    event = text(c['event_id']) if c.get('event_id') else 'NULL::VARCHAR'
    keys = ','.join(text(k) for k in c.get('group_by', []))
    strata = f'cast(to_json(list_value({keys})) as varchar)' if keys else 'NULL::VARCHAR'
    db.execute("SET TimeZone='UTC'")
    db.execute(f"""create table projected as select {target} as original_y,
        {num(c['exposure'])} as w, {num(c.get('numerator'))} as amount,
        {censor} as cens, {date} as moment, {event} as event_key, {strata} as stratum,
        {','.join(projection)} from source_data""")
    bad = {'binary':'original_y not in (0,1)', 'count':'original_y<0 or floor(original_y)<>original_y',
           'duration':'original_y<0','proportion':'original_y not between 0 and 1'}.get(kind,'false')
    checks = ['w<0','not isfinite(w)','not isfinite(original_y)','not isfinite(amount)',
              'cens not in (0,1)',bad]
    checks += [f"not isfinite({s['col']})" for s in specs if s['type']=='numeric']
    n, invalid, repeated, unknown, zero, censored, undated = db.execute(f"""
        select count(*), countif({' or '.join(checks)}),
        count(event_key)-count(distinct event_key),countif(event_key is null),
        countif(w=0),countif(cens=1 or cens is null),countif(moment is null) from projected""").fetchone()
    if not n or invalid:
        raise ValueError(f'Empty input or {invalid} violations of declared target, censor, exposure or finite-value domains')
    if n < 30:
        warnings.append('Small dataset: fewer than 30 observations.')
    if c.get('date') and undated:
        warnings.append(f'{undated} undated rows omitted from temporal summaries.')
    if repeated:
        warnings.append(f'{repeated} repeated event rows beyond first occurrences: shared-event dependence possible.')
    if c.get('event_id') and unknown:
        warnings.append(f'{unknown} unknown event IDs: independence cannot be checked.')
    if zero:
        warnings.append(f'{zero} zero exposures: undefined denominators are not treated as zero rates.')
    if kind == 'duration':
        warnings.append(f'{censored} censored or unknown completion flags excluded from duration statistics. Completed cases only; not a survival estimate.' if c.get('censor') else 'No censor flag supplied: verify all recorded durations are complete.')
    y = 'case when cens=0 then original_y end'
    if kind == 'rate':
        y = 'amount / nullif(w,0)'
        mismatch, unsupported = db.execute(f'''select countif(original_y is not null and
            abs(original_y-({y})) > 1e-8*(1+abs({y}))), countif(w=0 and amount<>0) from projected''').fetchone()
        if mismatch:
            warnings.append(f'{mismatch} supplied rates disagree with components; ratios use the components.')
        if unsupported:
            warnings.append(f'{unsupported} nonzero numerators with zero exposure excluded; investigate.')
        warnings.append('Rates use paired sums with positive exposure. Distribution statistics describe individual row ratios, not a portfolio mean.')
    db.execute(f'create view eligible as select *, {y} as y from projected')
    if kind == 'rate' and db.execute('select countif(not isfinite(y)) from eligible').fetchone()[0]:
        raise ValueError('Nonfinite derived rate; check exposure scale')
    ci = (kind=='binary' and c.get('interval')=='wilson' and c.get('independent_trials') is True
          and not c['exposure'] and not repeated and not unknown)
    if not ci:
        warnings.append('No confidence intervals: independence, complete unique event IDs and an unweighted binary trial design must be explicitly supported.')
    else:
        warnings.append('95% Wilson intervals assume independent binary trials with a common probability within each group, as declared.')
    for i,s in enumerate(specs):
        if s['name'] in c.get('availability', {}):
            late, missing = db.execute(f'select countif(late{i}),countif(late{i} is null) from projected').fetchone()
            if late or missing:
                s['warnings'].append(f'Availability check: {late} post-cutoff, {missing} unknown timestamps.')
    return specs, n, ci


def profile(db, col, numeric):
    extra = f""", avg({col}) as mean, stddev_samp({col}) as std, var_samp({col}) as variance,
        min({col}) as minimum, max({col}) as maximum,
        quantile_cont({col},[.05,.25,.5,.75,.95]) as quantiles,
        skewness({col}) as skewness,kurtosis({col}) as excess_kurtosis,
        100.0*countif({col}=0)/nullif(count({col}),0) as zero_pct,
        100.0*countif({col}<0)/nullif(count({col}),0) as negative_pct""" if numeric else ''
    p = rows(db, f"""select count(*) as records, count({col}) as observed,
        count(*)-count({col}) as missing, 100.0*(count(*)-count({col}))/count(*) as missing_pct,
        count(distinct {col}) as distinct_values {extra} from eligible""")[0]
    p['distinct'] = p.pop('distinct_values')
    if numeric:
        p.update(zip(('p5','p25','median','p75','p95'),p.pop('quantiles') or [None]*5))
        p['iqr'] = p['p75'] - p['p25'] if p['observed'] else None
        if p['distinct'] < 2:
            p['skewness'] = p['excess_kurtosis'] = None
    return p


def bucket(col, low, high, size):
    if low == high:
        return '0'
    return f'least({size-1},greatest(0,floor(({col}-({low}))/({high-low})*{size})))::int'


def histogram(db, col, p):
    if not p['observed']:
        return []
    lo, hi = p['minimum'], p['maximum']
    size = 30 if hi != lo else 1
    freq = dict(db.execute(f"""select {bucket(col,lo,hi,size)}, count(*) from eligible
        where {col} is not null group by 1""").fetchall())
    result, total = [], 0
    for i in range(size):
        total += freq.get(i, 0)
        result.append(dict(lower=lo+(hi-lo)*i/size, upper=lo+(hi-lo)*(i+1)/size,
                           count=freq.get(i,0), cumulative=total/p['observed']))
    return result


def ecdf(db, col, p):
    """Exact cumulative proportions at at most 200 observed endpoints."""
    if not p['observed']:
        return []
    key = col if p['distinct'] <= 200 else bucket(col, p['minimum'], p['maximum'], 200)
    return rows(db, f"""select max({col}) as endpoint,
        sum(count(*)) over (order by max({col})) / {p['observed']} as fraction
        from eligible where {col} is not null group by {key} order by endpoint""")
