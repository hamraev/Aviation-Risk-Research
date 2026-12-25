<!-- markdownlint-disable-file -->
# Statistical exploration toolkit · 21 December 2026

Direct implementation request, tasks 1–6. Scope: explicit-column utilities, plots and a synthetic claims notebook. Synthetic verification only. No aviation data access, modeling, new acquisition or publication.

## Completed tasks 1–6

- [Statistics](../../../scripts/utilities/exploration.py): explicit DataFrame/DuckDB inputs, counts, summaries, correlation, grouping, bins, exposure and interval utilities. Fixed group keys being converted to numbers; added a missing-label regression check.
- [Plots](../../../scripts/utilities/exploration_plots.py) and [lab](../../../notebooks/claims_exploration.ipynb): six plot types, fictional claims only. Fresh local ipykernel run passed all seven executable cells and emitted three figure images; no stored cell outputs.
- [Tests](../../../tests/test_exploration.py): 12 passed via python -m pytest -q tests/test_exploration.py. Dependency check passed. README, ignore rules, requirements, installed version snapshot and AI usage log updated. No project-data tests run, no residual blockers or business-document changes.
