"""Known examples only; no project datasets or external services."""
import json
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from scripts.utilities import exploration as s
from scripts.utilities import exploration_plots as plots


def test_summary_and_duckdb():
    frame = pd.DataFrame({'minutes': ['-2', '-1', '0', '1', '2', '', None]})
    for data in (frame, duckdb.from_df(frame)):
        r = s.describe(data, 'minutes', percentiles=[10, 90])
        assert (r['records'], r['missing'], r['distinct']) == (7, 2, 5)
        assert r['missing_pct'] == pytest.approx(200 / 7)
        assert r['mean'] == r['median'] == r['skewness'] == 0
        assert r['variance'] == 2.5 and r['std'] == pytest.approx(np.sqrt(2.5))
        assert r['excess_kurtosis'] == pytest.approx(-1.2)
        assert (r['minimum'], r['maximum'], r['iqr']) == (-2, 2, 2)
        assert (r['zeros'], r['negatives']) == (1, 2)
        assert (r['p10'], r['p90']) == pytest.approx((-1.6, 1.6))
    assert frame.iloc[5, 0] == ''


@pytest.mark.parametrize('values', [[], [None], [1], [1, 1]])
def test_sparse(values):
    data = pd.DataFrame({'x': values})
    assert np.isnan(s.describe(data, 'x')['skewness'])
    assert np.isnan(s.correlation(data, 'x', 'x', method='pearson')['coefficient'])


def test_categories_and_groups():
    data = pd.DataFrame({'desk': ['A', 'A', 'B', None], 'status': ['X', 'Y', 'X', 'X'],
                         'minutes': [1, 3, 5, 7]})
    freq = s.frequencies(data, 'desk')
    assert freq.loc['A', 'percent'] == 50 and freq['count'].sum() == 4
    table = s.crosstab(data, 'desk', 'status')
    assert table.loc['B', 'Y'] == 0 and table.to_numpy().sum() == 3
    result = s.grouped_describe(data, 'minutes', by='desk')
    assert result.loc[('A',), 'mean'] == 2 and result.records.sum() == 4
    assert len(s.grouped_describe(data, 'minutes', by=['desk', 'status'])) == 4


def test_bins_and_correlations():
    data = pd.DataFrame({'x': [1, 2, 2, 4, None], 'y': [4, 3, 2, 1, 99]})
    assert s.correlation(data, 'x', 'y', method='spearman') == pytest.approx(
        {'pairs': 4, 'coefficient': -np.sqrt(.9)})
    assert s.correlation(data, 'x', 'y', method='pearson')['coefficient'] == pytest.approx(
        -4.5 / np.sqrt(4.75 * 5))
    fixed, _ = s.bins(data, 'x', edges=[1, 2, 3])
    assert fixed.cat.codes.tolist() == [0, 0, 0, -1, -1]
    quantile, edges = s.bins(data, 'x', quantiles=2)
    assert list(edges) == [1, 2, 4] and quantile.notna().sum() == 4


def test_pairwise_exposure():
    d = pd.DataFrame({'cost': [10, 20, None, 40], 'hours': [1, 3, 10, None],
                      'team': ['A', 'A', 'B', 'B']})
    r = s.weighted_mean(d, 'cost', exposure='hours', by=None)
    assert r == dict(records=4, complete_pairs=2, exposure=4, weighted_mean=17.5)
    grouped = s.rate(d, 'cost', exposure='hours', by='team', scale=100)
    assert grouped.loc[('A',), 'rate'] == 750
    assert np.isnan(grouped.loc[('B',), 'rate'])
    unnamed = s.weighted_mean(d.assign(team=None), 'cost', exposure='hours', by='team')
    assert unnamed.iloc[0]['weighted_mean'] == 17.5
    for bad in (0, -1):
        with pytest.raises(ValueError):
            s.rate(d.assign(hours=bad), 'cost', exposure='hours', by=None)


def test_intervals():
    d = pd.DataFrame({'review': [1, 0] * 5 + [None]})
    wilson = s.confidence_interval(d, 'review', kind='proportion')
    assert wilson['n'] == 10
    assert (wilson['lower'], wilson['upper']) == pytest.approx((.23659309, .76340691))
    mean = s.confidence_interval(pd.DataFrame({'x': [1, 3]}), 'x', kind='mean')
    assert (mean['lower'], mean['upper']) == pytest.approx((.040036015, 3.959963985))
    with pytest.raises(ValueError):
        s.confidence_interval(d.assign(review=2), 'review', kind='proportion')


def test_invalid_input():
    d = pd.DataFrame({'cost': [1, 2]})
    for fn in (lambda: s.describe(d, 'missing'), lambda: s.describe(d, 'cost', percentiles=[110]),
               lambda: s.describe(d.assign(cost=np.inf), 'cost'),
               lambda: s.describe(d.assign(cost='not numeric'), 'cost'),
               lambda: s.bins(d, 'cost', edges=[2, 1]),
               lambda: s.bins(d, 'cost', quantiles=2, edges=[1, 2]),
               lambda: s.correlation(d, 'cost', 'cost', method='other')):
        with pytest.raises(ValueError):
            fn()


def test_plot_data():
    data = pd.DataFrame({'cost': [1, 1, 3], 'day': ['2025-01-01', '2025-01-03', '2025-01-04']})
    assert plots.ecdf(data, 'cost').lines[0].get_ydata().tolist() == [0, 2/3, 1]
    line = plots.time_series(data, 'day', 'cost', frequency='D').lines[0]
    np.testing.assert_equal(line.get_ydata(), [1, np.nan, 1, 3])
    with pytest.raises(ValueError):
        plots.time_series(data.assign(day='2025-01-01'), 'day', 'cost', frequency='D')
    plt.close('all')


def test_notebook_runs_without_files(monkeypatch):
    notebook = json.loads(Path('notebooks/claims_exploration.ipynb').read_text())
    namespace = {}
    rendered = []

    def draw():
        for i in plt.get_fignums():
            fig = plt.figure(i)
            fig.canvas.draw()
            rendered.extend(fig.axes)
        plt.close('all')

    monkeypatch.setattr(plt, 'show', draw)
    for cell in notebook['cells']:
        if cell['cell_type'] == 'code':
            # Execute source afresh, regardless of a user's saved local outputs.
            exec(compile(''.join(cell['source']), cell['id'], 'exec'), namespace)
    assert len(rendered) == 6
