"""Unstyled inputs, reusable Matplotlib axes. Nothing is saved or shown implicitly."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .exploration import _numeric, _select, crosstab

INK = '#16586d'
ACCENT = '#bf4c28'


def _axes(ax, xlabel, ylabel):
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 3.4), layout='constrained')
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y', alpha=.18)
    return ax


def _values(data, column):
    values = _numeric(_select(data, column), column)[column].dropna()
    if values.empty:
        raise ValueError('No observed values')
    return values.to_numpy(dtype=float)


def histogram(data, column, *, bins, ax=None):
    values = _values(data, column)
    ax = _axes(ax, column, 'Records')
    ax.hist(values, bins=bins, color=INK, edgecolor='white')
    return ax


def boxplot(data, column, *, ax=None):
    values = _values(data, column)
    ax = _axes(ax, '', column)
    ax.boxplot(values, patch_artist=True, boxprops={'facecolor': '#b0dfe2'},
               medianprops={'color': ACCENT, 'linewidth': 2})
    ax.set_xticks([])
    return ax


def ecdf(data, column, *, ax=None):
    """Right-continuous fraction of observed values at or below each x."""
    values = _values(data, column)
    ax = _axes(ax, column, 'Cumulative fraction')
    x, sizes = np.unique(values, return_counts=True)
    ax.step(np.r_[x[0], x], np.r_[0, sizes.cumsum() / len(values)], where='post', color=INK)
    ax.set_ylim(-.03, 1.03)
    return ax


def scatterplot(data, x, y, *, ax=None):
    pairs = _numeric(_select(data, x, y), x, y).dropna()
    ax = _axes(ax, x, y)
    ax.scatter(pairs[x], pairs[y], color=INK, alpha=.65, edgecolors='none')
    return ax


def time_series(data, time, outcome, *, frequency, ax=None):
    """Require one row per timestamp. Show gaps on an explicit regular grid."""
    series = _numeric(_select(data, time, outcome), outcome)
    series[time] = pd.to_datetime(series[time], errors='raise')
    if series.empty or series[time].isna().any() or series[time].duplicated().any():
        raise ValueError('Supply one observation per valid timestamp')
    values = series.set_index(time)[outcome].sort_index()
    grid = pd.date_range(values.index.min(), values.index.max(), freq=frequency)
    if not values.index.isin(grid).all():
        raise ValueError('Timestamps do not match frequency')
    ax = _axes(ax, time, outcome)
    ax.plot(grid, values.reindex(grid).to_numpy(dtype=float, na_value=np.nan),
            marker='o', markersize=4, color=INK)
    ax.tick_params(axis='x', labelrotation=30)
    return ax


def grouped_frequency(data, category, *, by, ax=None):
    """Bar counts for complete category/group pairs."""
    table = crosstab(data, category, by)
    ax = _axes(ax, category, 'Records')
    if not table.empty:
        table.plot.bar(ax=ax, rot=0, color=[INK, ACCENT, '#829946', '#755c97'])
        ax.legend(title=by, frameon=False)
    return ax
