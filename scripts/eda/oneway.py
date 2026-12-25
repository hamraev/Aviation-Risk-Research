"""Full-data one-way tables, fixed bins, monthly drift and aggregate plot points."""
from datetime import date
from math import isfinite, log, sqrt
from statistics import NormalDist

from .engine import rows, bucket

MISSING = '(Missing)'
OTHER = '(Other categories)'


def literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def groups(db, spec, p, config):
    x, name = spec['col'], spec['name']
    if not p['observed']:
        return 'NULL::VARCHAR', []
    if spec['type'] != 'numeric':
        if spec['type'] == 'binary' and p['distinct'] > 2:
            raise ValueError(f'{name}: more than two nonmissing binary levels')
        limit = config.get('max_categories', 40)
        top = db.execute(f"""select {x}, count(*) from eligible where {x} is not null
            group by 1 order by 2 desc, 1 limit {limit}""").fetchall()
        labels = sorted(a for a, _ in top)
        if set(labels) & {MISSING, OTHER, 'All records'}:
            raise ValueError('Rename categories conflicting with reserved display labels')
        if len(labels) == 2 and spec['type'] == 'binary':
            spec['warnings'].append('Binary difference compares second displayed level minus first.')
        if len(labels) < p['distinct']:
            spec['warnings'].append(f'High cardinality: {limit} largest categories shown; remainder pooled for display and association.')
            allowed = ','.join(map(literal, labels))
            return f'case when {x} is null or {x} in ({allowed}) then {x} else {literal(OTHER)} end', labels+[OTHER]
        return x, labels
    method = config.get('bins', {}).get(name, 'quantile')
    n = config.get('quantile_bins', 10)
    lo, hi = p['minimum'], p['maximum']
    custom = isinstance(method, list)
    if custom:
        edges = list(map(float, method))
        if not 2 <= len(edges) <= 101 or not all(map(isfinite,edges)) or edges != sorted(set(edges)):
            raise ValueError('Provide 2–101 strictly increasing finite bin edges')
    elif method == 'width':
        edges = [lo + (hi-lo)*i/n for i in range(n)] + [hi]
    elif method == 'quantile':
        if p['distinct'] <= n:
            levels = db.execute(f'select cast({x} as varchar) from eligible where {x} is not null group by {x} order by {x}').fetchall()
            return f'cast({x} as varchar)', [v for v, in levels]
        edges = db.execute(f'select quantile_cont({x}, ?) from eligible',
                           [[i/n for i in range(n+1)]]).fetchone()[0]
    else:
        raise ValueError(f'Unknown bin method: {method}')
    edges = sorted(set(edges))
    if len(edges) == 1:
        return f"case when {x} is not null then 'Constant' end", ['Constant']
    def fmt(v):
        return str(int(v)) if v.is_integer() else str(v)
    labels, clauses = [], [f'when {x} is null then null']
    if lo < edges[0]:
        labels.append('< '+fmt(edges[0]))
        clauses.append(f'when {x} < {edges[0]} then {literal(labels[-1])}')
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        label = ('(' if i else '[') + fmt(a) + ', ' + fmt(b) + ']'
        labels.append(label)
        clauses.append(f'when {x} <= {b} then {literal(label)}')
    if hi > edges[-1]:
        labels.append('> '+fmt(edges[-1]))
        clauses.append('else '+literal(labels[-1]))
    return 'case '+' '.join(clauses)+' end', labels


def measures(c):
    # Exposure is paired with an observed outcome; absent weights do not become ones.
    rate = c['target_type'] == 'rate'
    weighted = bool(c['exposure'])
    den = 'sum(w) filter(where y is not null)' if weighted else 'count(y)'
    if rate:
        den = 'sum(w) filter(where amount is not null)'
    num = 'sum(amount)' if rate else ('sum(y*w)' if weighted else 'sum(y)')
    num += ' filter(where y is not null)'
    return f"""count(*) as records, count(y) as observed,
        count(y) filter(where {'w>0' if weighted else 'true'}) as eligible,
        {den} as exposure, {num} as numerator, {num}/nullif({den},0) as rate"""


def interval(n, mean):
    z = NormalDist().inv_cdf(.975)
    mid = mean + z*z/(2*n)
    half = z*sqrt(mean*(1-mean)/n + z*z/(4*n*n))
    return max(0,(mid-half)/(1+z*z/n)), min(1,(mid+half)/(1+z*z/n))


def ratio(a, b):
    return a/b if a is not None and b not in (0,None) else None


def one_way(db, s, c, ci, overall, *, strata=False):
    b = s['bin']
    keep = c.get('missing','separate') == 'separate'
    extra = '' if strata else """, min(y) as minimum, max(y) as maximum,
        quantile_cont(y,[.25,.5,.75]) as quartiles"""
    if not strata and c['target_type'] != 'rate':
        extra += ',avg(y) as target_mean'
    key = 'stratum,' if strata else ''
    where = '' if keep else f'where {b} is not null'
    data = rows(db,f"""select {key} coalesce({b},'{MISSING}') as label,
        {measures(c)} {extra} from base {where} group by {key} {b} order by 1""")
    if not strata:
        found = {r['label']:r for r in data}
        data = [found.get(k, dict(label=k,records=0,observed=0,eligible=0,exposure=0,
                                numerator=None,rate=None)) for k in s['labels']]
        if MISSING in found:
            data.append(found[MISSING])
    for r in data:
        name, value = r.pop('label'), r['rate']
        base = overall['rate']
        if not strata:
            r.update(zip(('p25','median','p75'),r.pop('quartiles',None) or [None]*3))
        rel = ratio(value,base)
        pct = 100*r['records']/overall['records']
        share = ratio(r['exposure'],overall['exposure'])
        r.update(feature=s['name'], group=name, percent=pct,
                 exposure_pct=100*share if share is not None else None, overall_rate=base,
                 relativity=rel if c['target_type']!='signed' else None,
                 difference=value-base if value is not None and base is not None else None,
                 relative_difference=rel-1 if rel is not None and c['target_type']!='signed' else None,
                 missing=name==MISSING, low_exposure=not r['exposure'] or r['exposure']<c.get('min_exposure',0),
                 rare=s['type']!='numeric' and pct < c.get('rare_fraction',.01)*100)
        r['lower_ci'],r['upper_ci'] = interval(r['eligible'],value) if ci and r['eligible'] else (None,None)
    return data


def scatter(db, s, target, sample=None, grid=36):
    x, p = s['col'], s['profile']
    if not p['observed'] or not target['observed']:
        return []
    a = bucket(x,p['minimum'],p['maximum'],grid)
    b = bucket('y',target['minimum'],target['maximum'],grid)
    # Use geometric cell centers, never individual records or response averages.
    def center(key, stats):
        lo,hi = stats['minimum'],stats['maximum']
        return f'({lo})::double+({key}+0.5)::double*({hi-lo})::double/{grid}'
    source = f'(select {x},y from base where {x} is not null and y is not null)'
    if sample:
        # Sample a stable ordered stream, and still transmit counts only.
        source = (f'(select * from (select * from {source} order by {x},y) '
                  f'using sample reservoir({sample} rows) repeatable(42))')
    return rows(db,f"""with cells as (select {a} as i,{b} as j,count(*) as n
        from {source} group by 1,2)
        select {center('i',p)} as x,{center('j',target)} as y,n as count from cells order by i,j""")


def temporal(db, spec, c):
    if not c.get('date'):
        return [], []
    b = spec['bin']
    # Frequency drift includes missing even when the one-way table excludes it.
    monthly = rows(db, f"""select strftime(moment,'%Y-%m') as period,
        coalesce({b},'{MISSING}') as label, {measures(c)}
        from base where moment is not null group by 1,2 order by 1,2""")
    if not monthly:
        return [], []
    lookup = {}
    for row in monthly:
        lookup.setdefault(row['period'], {})[row.pop('label')] = row
    def ordinal(month):
        return int(month[:4])*12 + int(month[5:])-1
    start, end = ordinal(min(lookup)), ordinal(max(lookup))
    if end-start > 1200:
        raise ValueError('Check dates: monthly range exceeds 100 years')
    periods = {f'{i//12:04d}-{i%12+1:02d}':lookup.get(f'{i//12:04d}-{i%12+1:02d}',{})
               for i in range(start,end+1)}
    custom = {}
    for label, limits in c.get('periods', {}).items():
        left,right = (date.fromisoformat(v) for v in limits)
        if left > right or label in periods:
            raise ValueError('Use distinct period names and ordered inclusive ISO dates')
        custom[label] = {r.pop('label'):r for r in rows(db, f"""select coalesce({b},'{MISSING}') as label,
            {measures(c)} from base where moment::date between ? and ? group by 1""",[left,right])}
    labels = spec['labels'] + [MISSING]
    def render(series):
        result, ref = [], None
        for period, groups_by_name in series.items():
            total = sum(v['records'] for v in groups_by_name.values())
            if not total:
                result.append(dict(period=period,group='All records',gap=True,records=None,
                                   exposure=None,rate=None,psi=None,missing_pct=None))
                continue
            shares = [(groups_by_name.get(k,{}).get('records',0)+.5)/(total+.5*len(labels)) for k in labels]
            if ref is None:
                ref = shares
            psi = sum((a-b)*log(a/b) for a,b in zip(shares,ref))
            exp = sum(r['exposure'] or 0 for r in groups_by_name.values())
            numerator = sum(r['numerator'] or 0 for r in groups_by_name.values())
            result.append(dict(period=period,group='All records',records=total,exposure=exp,
                               rate=ratio(numerator,exp),psi=psi,
                               missing_pct=100*groups_by_name.get(MISSING,{}).get('records',0)/total))
            for label in labels:
                row = groups_by_name.get(label,dict(records=0,rate=None,exposure=0))
                result.append(dict(row,group=label,period=period,percent=100*row['records']/total))
        return result
    return render(periods), render(custom)
