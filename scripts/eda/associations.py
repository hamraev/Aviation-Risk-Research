"""Pairwise, complete-case descriptions. DuckDB retains all row-level data.

Numeric fields are explicitly typed by the caller. Categorical measures use
the displayed groups; MI uses the displayed bins for both axes. No fitted
models, significance tests, rankings, or assumptions about independence.
"""
import math
import re


def _bounded(value, low=0.0):
    """Return JSON null for undefined statistics and clip round-off only."""
    if value is None or not math.isfinite(value):
        return None
    return min(1.0, max(low, value))


def _correlations(db, x, y):
    # RANK is the first position of a tie; the default RANGE frame of
    # cumulative COUNT ends at its last position. Rank only complete pairs.
    r, rho = db.execute(f"""
        WITH ranked AS (
            SELECT {x} AS a, {y} AS b,
                   (rank() OVER wx + count(*) OVER wx) / 2.0 AS ra,
                   (rank() OVER wy + count(*) OVER wy) / 2.0 AS rb
            FROM base WHERE {x} IS NOT NULL AND {y} IS NOT NULL
            WINDOW wx AS (ORDER BY {x}), wy AS (ORDER BY {y})
        )
        SELECT corr(a,b), corr(ra,rb) FROM ranked
    """).fetchone()
    return _bounded(r, -1), _bounded(rho, -1)


def _discrete(db, x, y):
    """Empirical MI (nats) and uncorrected Cramér's V from nonempty cells.

    Sum(O²/E) - N equals Pearson's chi-square, including the contribution
    from empty cells; no Cartesian product of labels is needed.
    """
    info, phi2, degrees = db.execute(f"""
        WITH cells AS (
            SELECT {x} AS a, {y} AS b, count(*)::DOUBLE AS n
            FROM base WHERE {x} IS NOT NULL AND {y} IS NOT NULL
            GROUP BY 1, 2
        ), margins AS (
            SELECT *, sum(n) OVER (PARTITION BY a) AS nx,
                      sum(n) OVER (PARTITION BY b) AS ny,
                      sum(n) OVER () AS total FROM cells
        )
        SELECT sum((n / total) * ln(n * total / (nx * ny))),
               sum(n * n / (nx * ny)) - 1,
               least(count(DISTINCT a), count(DISTINCT b)) - 1
        FROM margins
    """).fetchone()
    mi = max(0.0, info) if info is not None else None
    v = math.sqrt(_bounded(phi2 / degrees)) if degrees > 0 else None
    return mi, v


def _eta(db, group, measure):
    """Correlation ratio: variation of group means / total, square rooted."""
    fraction = db.execute(f"""
        WITH partitions AS (
            SELECT {group} AS label, count(*) AS n, avg({measure}) AS center,
                   var_pop({measure}) AS within_var
            FROM base WHERE {group} IS NOT NULL AND {measure} IS NOT NULL
            GROUP BY 1
        ), centered AS (
            SELECT *, sum(n * center) OVER () / sum(n) OVER () AS grand
            FROM partitions
        ), squares AS (
            SELECT sum(n * (center-grand)**2) AS ss_between,
                   sum(n * within_var) AS ss_within, count(*) AS k FROM centered
        )
        SELECT ss_between / nullif(ss_between + ss_within, 0)
        FROM squares WHERE k >= 2
    """).fetchone()
    ratio = _bounded(fraction[0]) if fraction else None
    return math.sqrt(ratio) if ratio is not None else None


def _target(db, feature, target_type):
    result = dict(pearson=None, spearman=None, mutual_information=None,
                  association=None, warnings=[])
    if target_type == 'rate':
        result['warnings'].append('Rate: unweighted row associations omitted; compare pooled rates.')
        return result

    col, group = feature['col'], feature['bin']
    mi, v = _discrete(db, group, 'ybin')
    result['mutual_information'] = mi
    if feature['type'] == 'numeric':
        result['pearson'], result['spearman'] = _correlations(db, col, 'y')
        if result['pearson'] is None or result['spearman'] is None:
            result['warnings'].append('Undefined correlation: check complete pairs and variation.')
        if target_type == 'binary':
            result['association'] = _eta(db, 'ybin', col)
    else:
        result['association'] = v if target_type == 'binary' else _eta(db, group, 'y')
        if result['association'] is None:
            result['warnings'].append('Undefined association: check group count and outcome variation.')
    return result


def analyze(db, specs, target_type, threshold):
    """Return feature-target metrics, symmetric display matrices and warnings.

    Only internal SQL aliases are permitted. Mixed eta always treats the
    categorical field as grouping variable regardless of display orientation.
    """
    if not 0 <= threshold <= 1:
        raise ValueError('Correlation threshold must be between 0 and 1')
    for spec in specs:
        for key in ('col', 'bin'):
            if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', spec[key]):
                raise ValueError('Invalid internal column alias')
    labels = [s['name'] for s in specs]
    metrics = {s['name']: _target(db, s, target_type) for s in specs}
    matrices = {key: dict(labels=labels, values=[[None] * len(specs) for _ in specs])
                for key in ('pearson', 'spearman', 'cramers_v', 'eta')}
    warnings = []

    for i, a in enumerate(specs):
        for j, b in enumerate(specs[:i+1]):
            x, y = a['col'], b['col']
            numeric = a['type'] == 'numeric'
            same_kind = numeric == (b['type'] == 'numeric')
            if i == j:
                column = x if numeric else a['bin']
                varying = db.execute(f'SELECT min({column}) <> max({column}) FROM base').fetchone()[0]
                keys = ('pearson', 'spearman') if numeric else ('cramers_v',)
                values = {k: 1.0 if varying else None for k in keys}
            elif not same_kind:
                values = {'eta': _eta(db, b['bin'], x) if numeric else _eta(db, a['bin'], y)}
            elif numeric:
                r, rho = _correlations(db, x, y)
                values = {'pearson': r, 'spearman': rho}
            else:
                values = {'cramers_v': _discrete(db, a['bin'], b['bin'])[1]}
            for key, value in values.items():
                matrix = matrices[key]['values']
                matrix[i][j] = matrix[j][i] = value
            if i == j:
                continue
            # Binary and categorical columns may have incompatible SQL types.
            a_value, b_value = (x, y) if numeric else (f'{x}::VARCHAR', f'{y}::VARCHAR')
            duplicate = same_kind and db.execute(f"""
                SELECT count({x}) > 0 AND bool_and({a_value} IS NOT DISTINCT FROM {b_value}) FROM base
            """).fetchone()[0]
            high = [key for key, value in values.items()
                    if value is not None and abs(value) >= threshold]
            if duplicate or high:
                reason = ('Potential duplicate: identical observed columns and null positions'
                          if duplicate else f'High association (≥ {threshold:g} in magnitude): ' + ', '.join(high))
                warnings.append(f"{a['name']} / {b['name']}: {reason}.")
                for left, right in ((a, b), (b, a)):
                    metrics[left['name']]['warnings'].append(f"{reason} with {right['name']}.")
    return metrics, matrices, warnings
