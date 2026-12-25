"""Small-sample exploration helpers. No implicit file reads or column selection.

Accept a pandas DataFrame or a DuckDB relation. Filter large relations first:
only the requested columns are collected, but all selected rows must fit in memory.
Nulls and empty strings are missing; numeric zero is never a missing marker.
"""
from statistics import NormalDist

import duckdb
import numpy as np
import pandas as pd


def _select(data, *names):
    keys = list(dict.fromkeys(names))
    if not keys or not all(isinstance(k, str) and k for k in keys):
        raise ValueError("Supply explicit column names")
    if not isinstance(data, (pd.DataFrame, duckdb.DuckDBPyRelation)):
        raise TypeError("Expected a DataFrame or DuckDB relation")
    if any(list(data.columns).count(k) != 1 for k in keys):
        raise ValueError(f"Missing or ambiguous column in {keys}")
    if isinstance(data, duckdb.DuckDBPyRelation):
        # Quote column names, never execute user-supplied expressions.
        data = data.project(', '.join('"' + k.replace('"', '""') + '"' for k in keys)).df()
    frame = data.loc[:, keys].copy()
    for k in keys:
        frame[k] = frame[k].mask(frame[k].eq('').fillna(False))
    return frame


def _numeric(frame, *names):
    for k in names:
        if pd.api.types.is_datetime64_any_dtype(frame[k]):
            raise ValueError(f"{k} is a timestamp, not a numeric measure")
        values = pd.to_numeric(frame[k], errors='raise')
        if np.iscomplexobj(values) or np.isinf(values.dropna()).any():
            raise ValueError(f"{k} must contain finite real values")
        frame[k] = values
    return frame


def counts(data, column):
    """Counts use all records; distinct excludes missing entries."""
    x = _select(data, column)[column]
    return dict(records=len(x), observed=int(x.count()), missing=int(x.isna().sum()),
                missing_pct=100 * x.isna().mean() if len(x) else np.nan,
                distinct=int(x.nunique()))


def frequencies(data, column):
    """Include a missing category. Percentages use the full column."""
    x = _select(data, column)[column]
    result = x.value_counts(dropna=False).rename('count').to_frame()
    result['percent'] = 100 * result['count'] / len(x)
    return result


def describe(data, column, *, percentiles=(5, 25, 50, 75, 95)):
    """Sample variance/SD (n−1), adjusted skew and excess kurtosis, linear quantiles.

    Levels are percentages, 0–100. Undefined or insufficient statistics return NaN.
    """
    levels = np.asarray(list(percentiles), dtype=float)
    if levels.ndim != 1 or not np.isfinite(levels).all() or ((levels < 0) | (levels > 100)).any():
        raise ValueError("Percentiles must be between 0 and 100")
    frame = _select(data, column)
    x = _numeric(frame, column)[column]
    result = counts(frame, column)
    x = x.dropna().astype(float)
    varying = result['distinct'] > 1
    result.update(mean=x.mean(), median=x.median() if len(x) else np.nan,
                  std=x.std(ddof=1), variance=x.var(ddof=1), minimum=x.min(), maximum=x.max(),
                  iqr=x.quantile(.75) - x.quantile(.25),
                  skewness=x.skew() if varying and len(x) >= 3 else np.nan,
                  excess_kurtosis=x.kurt() if varying and len(x) >= 4 else np.nan,
                  zeros=int(x.eq(0).sum()), negatives=int(x.lt(0).sum()))
    result.update({f'p{p:g}': x.quantile(p / 100) for p in levels})
    return result


def correlation(data, x, y, *, method):
    """Complete pairs only. Spearman uses average ranks for ties; no p-values."""
    if method not in ('pearson', 'spearman'):
        raise ValueError("Choose pearson or spearman")
    pairs = _numeric(_select(data, x, y), x, y).dropna().astype(float)
    if method == 'spearman':
        pairs = pairs.rank(method='average')
    defined = len(pairs) >= 2 and pairs.nunique().min() > 1
    return dict(pairs=len(pairs), coefficient=pairs[x].corr(pairs[y]) if defined else np.nan)


def crosstab(data, rows, columns):
    """Counts for complete pairs; missing groups are not silently made zero."""
    frame = _select(data, rows, columns).dropna()
    return pd.crosstab(frame[rows], frame[columns])


def bins(data, column, *, edges=None, quantiles=None):
    """Return (interval series, actual edges). Right-closed, include lowest.

    Ties can reduce quantile bins. Missing and out-of-range values have no bin.
    """
    if (edges is None) == (quantiles is None):
        raise ValueError("Provide either strictly increasing edges or a quantile count")
    x = _numeric(_select(data, column), column)[column]
    if edges is not None:
        limits = np.asarray(edges, dtype=float)
        if limits.ndim != 1 or len(limits) < 2 or not np.all(np.diff(limits) > 0):
            raise ValueError("Edges must be strictly increasing")
        return pd.cut(x, limits, include_lowest=True, retbins=True)
    if type(quantiles) is not int or quantiles < 2 or x.nunique() < 2:
        raise ValueError("Need an integer >= 2 and at least two distinct values")
    return pd.qcut(x, quantiles, duplicates='drop', retbins=True)


def _summarize(data, by, fields, calculate):
    if isinstance(by, str):
        by = [by]
    elif by is not None:
        by = list(by)
    if by is not None and (not by or len(set(by)) != len(by) or set(by) & set(fields)):
        raise ValueError("Supply distinct group keys separate from the measures")
    frame = _select(data, *(by or []), *fields)
    if by is None:
        return calculate(frame)
    records, keys = [], []
    for key, part in frame.groupby(by, dropna=False, observed=True, sort=False):
        # A missing group label is not a missing measure or exposure.
        records.append(calculate(part[fields].copy()))
        keys.append(key)
    return pd.DataFrame(records, index=pd.MultiIndex.from_tuples(keys, names=by))


def grouped_describe(data, column, *, by, **options):
    """One summary per observed group including groups with missing keys."""
    if by is None:
        raise ValueError("Specify grouping columns")
    return _summarize(data, by, [column], lambda f: describe(f, column, **options))


def _exposure(data, outcome, exposure, by, scale, weighted):
    if outcome == exposure or not np.isfinite(scale) or scale <= 0:
        raise ValueError("Use distinct columns and a positive finite scale")

    def calculate(frame):
        frame = _numeric(frame, outcome, exposure)
        if frame[exposure].lt(0).any():
            raise ValueError("Negative exposure")
        pairs = frame.dropna().astype(float)
        y, w = pairs[outcome], pairs[exposure]
        if not weighted and ((w == 0) & (y != 0)).any():
            raise ValueError("Nonzero numerator with zero exposure")
        total = w.sum()
        numerator = (y * w).sum() if weighted else y.sum()
        return {'records': len(frame), 'complete_pairs': len(pairs), 'exposure': total,
                'weighted_mean' if weighted else 'rate': scale * numerator / total if total else np.nan}

    return _summarize(data, by, [outcome, exposure], calculate)


def weighted_mean(data, outcome, *, exposure, by):
    """Sum(outcome × exposure) / sum(exposure); by=None explicitly pools rows."""
    return _exposure(data, outcome, exposure, by, 1, True)


def rate(data, numerator, *, exposure, by, scale=1):
    """Ratio of paired sums times scale (e.g. 100); not a mean of row rates."""
    return _exposure(data, numerator, exposure, by, scale, False)


def confidence_interval(data, outcome, *, kind, confidence=.95):
    """Two-sided unweighted intervals on observed independent rows.

    mean: large-sample normal approximation using sample SD; assumes independent,
    identically distributed observations with finite variance. Not a small-n t interval.
    proportion: Wilson score for independent binary trials with common probability.
    Neither handles clustering, informative missingness or weighted exposure.
    """
    if kind not in ('mean', 'proportion') or not 0 < confidence < 1:
        raise ValueError("Choose mean or proportion and confidence between 0 and 1")
    x = _numeric(_select(data, outcome), outcome)[outcome].dropna().astype(float)
    n = len(x)
    if n < (2 if kind == 'mean' else 1):
        raise ValueError("Insufficient observations")
    z = -NormalDist().inv_cdf((1 - confidence) / 2)
    p = x.mean()
    if kind == 'mean':
        half = z * x.std(ddof=1) / np.sqrt(n)
        lo, hi = p - half, p + half
    else:
        if not x.isin([0, 1]).all():
            raise ValueError("Wilson interval requires 0/1 observations")
        center = (p + z*z/(2*n)) / (1 + z*z/n)
        half = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
        lo, hi = max(0., center-half), min(1., center+half)
    return dict(n=n, estimate=p, confidence=confidence, lower=lo, upper=hi)
