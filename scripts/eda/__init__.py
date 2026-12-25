"""Generate a standalone aggregate report from an explicit local configuration."""
import csv
import json
import math
from pathlib import Path

from scripts.utilities.bts_access import _database
from . import associations
from .engine import prepare, profile, histogram, ecdf, rows
from .oneway import groups, one_way, temporal, measures, ratio, scatter


def analyze(db, c):
    warnings = ['Exploratory associations are not coefficients or causal effects. Multiple comparisons can produce chance patterns.',
                'Check for repeated observations, structural missingness and information unavailable at the decision time.']
    db.execute("SET memory_limit='1GB'")
    db.execute("SET threads=1")
    db.execute("SET preserve_insertion_order=false")
    specs, n, ci = prepare(db, c, warnings)
    if c.get('group_by') and db.execute('select count(distinct stratum) from eligible').fetchone()[0] > 100:
        raise ValueError('At most 100 distinct reporting strata; choose a coarser grouping')
    target = dict(name=c['target'], type=c['target_type'], col='y', bin='ybin', warnings=[])
    projections = []
    for s in [target]+specs:
        numeric = s is target or s['type']=='numeric'
        p = s['profile'] = profile(db,s['col'],numeric)
        if p['missing']:
            s['warnings'].append('Missing values: distinguish structural absence from unavailable information.')
        if p['distinct'] <= 1:
            s['warnings'].append('No variation or no observations; association undefined.')
        if numeric:
            s['histogram'] = histogram(db,s['col'],p)
            s['ecdf'] = ecdf(db,s['col'],p)
            if p['observed'] and (p['minimum'] < p['p25']-1.5*p['iqr'] or p['maximum'] > p['p75']+1.5*p['iqr']):
                s['warnings'].append('Values beyond 1.5 IQR fences retained.')
        if s is target and c['target_type']=='binary':
            expr, labels = "cast(cast(y as integer) as varchar)", ['0','1']
        else:
            expr, labels = groups(db,dict(s,type='numeric') if s is target else s,p,c)
        s['labels'] = labels
        projections.append(expr+' as '+s['bin'])
    db.execute('create table base as select * exclude(event_key), '+','.join(projections)+' from eligible')
    overall = rows(db,'select '+measures(c)+' from base')[0]
    p = target['profile']
    p['source_missing'] = db.execute('select countif(original_y is null) from base').fetchone()[0]
    p.update(overall_rate=overall['rate'],eligible=overall['eligible'],exposure=overall['exposure'])
    if c['exposure']:
        p['weighted_mean'] = overall['rate']
    if c['target_type']=='rate':
        p.pop('mean')
        p['observed_numerator'] = overall['numerator']
    if c['target_type']=='duration':
        p['censored'] = db.execute('select countif(cens=1) from base').fetchone()[0]
    if not overall['rate']:
        warnings.append('Overall rate zero or undefined: no stable baseline for relativities.')
    if c['exposure']:
        missing, total = db.execute('select countif(w is null),sum(w) from base').fetchone()
        if missing:
            warnings.append(f'{missing} missing exposures; weighted summaries use complete pairs only.')
    else:
        total = n
    warnings.extend(target['warnings'])
    target['monthly'],target['periods'] = temporal(db,target,c)
    gaps = [r['period'] for r in target['monthly'] if r.get('gap')]
    if gaps:
        warnings.append('No observations in: '+', '.join(gaps)+'. No interpolation.')
    metrics, matrices, alerts = associations.analyze(db,specs,c['target_type'],c.get('correlation_threshold',.9))
    warnings.extend(alerts)
    summary = []
    for s in specs:
        key, kind = s['name'], s['type']
        notes = s['warnings']
        result = metrics[key]
        notes.extend(result.pop('warnings'))
        s['metrics'] = result
        table = s['groups'] = one_way(db,s,c,ci,overall)
        if c.get('group_by'):
            s['strata'] = one_way(db,s,c,ci,overall,strata=True)
        if kind=='numeric':
            s['scatter'] = scatter(db,s,p,c.get('scatter_sample'))
            if c.get('scatter_sample'):
                s['sampled_rows'] = sum(r['count'] for r in s['scatter'])
        if kind=='binary':
            values = [r['rate'] for r in table if not r['missing']]
            if len(values)==2 and None not in values:
                s['binary_difference'] = values[1]-values[0]
                s['binary_relative_difference'] = ratio(s['binary_difference'],values[0])
        if any(r['eligible']<30 for r in table):
            notes.append('Small groups: fewer than 30 eligible rows, including empty bins.')
        if any(r['low_exposure'] for r in table):
            notes.append('Low or absent exposure; ratios may be unstable.')
        if any(r['rare'] for r in table):
            notes.append('Rare categories present.')
        s['monthly'],s['periods'] = temporal(db,s,c)
        psis = [r['psi'] for r in s['monthly'] if r.get('psi') is not None]
        covered = sum(r['exposure'] or 0 for r in table if not r['missing'])
        summary.append(dict(feature=key,type=kind,distinct=s['profile']['distinct'],
            missing_pct=s['profile']['missing_pct'],**result,
            exposure_coverage_pct=min(100.,100*covered/total) if total else None,
            groups=sum(r['records']>0 for r in table),
            max_psi=max(psis,default=None),warnings=' '.join(notes)))
    return dict(title=c.get('title','One-way exploration'),unit=c['observation_unit'],rows=n,
                exposure=c['exposure'],target=target,features=specs,summary=summary,
                matrices=matrices,warnings=warnings,group_by=c.get('group_by',[]))


def clean(value):
    if isinstance(value,float) and not math.isfinite(value):
        return None
    if isinstance(value,dict):
        return {k:clean(v) for k,v in value.items()}
    if isinstance(value,list):
        return [clean(v) for v in value]
    return value


def run(config):
    """Return aggregate results and write only designated report paths."""
    from plotly.offline import get_plotlyjs
    html, summary = (Path(config[k]) for k in ('output','summary_csv'))
    for path, suffix in ((html,'.html'), (summary,'.csv')):
        if (path.suffix.lower()!=suffix or path.resolve()==Path(config['input']).resolve()
                or path.is_symlink() or path.resolve().is_relative_to(Path('data/raw').resolve())):
            raise ValueError(f'Unsafe output: {path}')
    with _database() as db:
        payload = clean(analyze(db,config))
    payload['warnings'] = config.get('context', []) + payload['warnings']
    payload['aviation_targets'] = config.get('aviation_targets', {})
    for feature in payload['features']:
        feature['hypothesis'] = config.get('feature_notes', {}).get(feature['name'])
    encoded = json.dumps(payload,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    template = Path(__file__).with_name('dashboard.html').read_text(encoding='utf8')
    report = template.replace('__PLOTLY_JS__',get_plotlyjs(),1).replace('__DATA_JSON__',encoded,1)
    for path in (html,summary):
        path.parent.mkdir(exist_ok=True,parents=True)
    html.write_text(report,encoding='utf8')
    with summary.open('w',newline='',encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=list(payload['summary'][0]))
        writer.writeheader()
        for row in payload['summary']:
            writer.writerow({k:"'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v
                             for k,v in row.items()})
    return payload
