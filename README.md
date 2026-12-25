# Aviation Risk Research

Data engineering support for the 2026–2027 Modeling the Future Challenge (MTFC). These technical working notes are not a competition submission. Updated 19 December 2026.

## Project overview

This project investigates aviation disruption outcomes around documented technology failures, using public flight outcomes, dated advisories and company disclosures. Data collection is preliminary. A read-only technical validation utility is implemented; no statistical analysis pipeline or model has been implemented.

## Educational statistics lab · 21 December 2026

**Aviation dashboard:** run `python -m scripts.eda.aviation` from the repository root with the project environment active, then open `reports/eda/aviation_cancellation_rate.html`. See [carrier-day definitions and limits](docs/eda_user_guide.md#aviation-carrier-days). These retrospective comparisons are not incident recovery estimates.

For an interactive offline report, follow the [Fieldbook quick start](docs/eda_user_guide.md) or run the [one-way tutorial](notebooks/eda_tutorial.ipynb). The [example configuration](config/eda_example.json) uses only fictional insurance policy terms.

Open [Exploring a synthetic claims desk](notebooks/claims_exploration.ipynb) in VS Code with the Jupyter extension, select the repository's `.venv` Python kernel and choose **Run All**. It generates fictional claims in memory and reads no project records. To refresh an older environment or check the examples from the repository root:

```sh
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q tests/test_exploration.py
```

The [statistics helpers](scripts/utilities/exploration.py) and [plot helpers](scripts/utilities/exploration_plots.py) accept a pandas DataFrame or DuckDB relation. Filter large inputs first: requested columns are collected into memory. Supply field names explicitly. Use `by=None` for pooled exposure calculations or name the grouping columns. Missing values (nulls and empty strings) are not zeros. See the notebook for examples, assumptions and limits.

Plots return Matplotlib axes without saving files. Keep generated files under `notebooks/outputs/` or save a local notebook copy as `notebooks/claims_exploration.executed.ipynb` (both ignored). Keep the shared example output-free. This is a teaching utility, not an aviation analysis pipeline.

## Research objectives and student responsibilities

Support reproducible acquisition, provenance tracking, variable documentation and technical validation for Aviation Systemic Technology Risk Research. Students independently determine research questions, methodology, causal interpretation, incident classifications and conclusions, and author all competition submissions. AI assistance here is limited to engineering, source discovery, technical documentation and educational support.

## Current feasibility assessment

Public flight outcomes and dated advisories support a preliminary event-study or disruption model, subject to inspecting the files, defining comparable controls and validating joins. They do not by themselves establish independent technology-failure frequency, incident loss, insurance claims or mitigation effectiveness. One failure can produce many notices and delayed flights.

This assessment is retained from the original research notes, not a model selection by the coding assistant. Students must independently assess feasibility and methodology.

## Initial setup progress (historical)

- Existing January 2023 BTS CSV: 243337180 bytes, 538837 records, 110 columns, 31 reporting dates spanning the full expected month. All 21 requested fields are present; no malformed records or exact duplicate rows were detected by the implemented checks.
- The extra unnamed column and observed missingness are retained and documented; data was not cleaned or reclassified. Technical profiling is not proof of research suitability.
- Saved FAA and SEC HTML documents and BTS metadata remain unchanged at their current paths. No new data was downloaded or moved during this setup.
- Python 3.12 environment, requested dependencies, source registry and synthetic-data tests are prepared. Detailed results and limitations are in [data quality](docs/data_quality.md).

## Current acquisition status — 21 December 2026

Ten technically validated BTS reporting-carrier months cover November 2022–March 2023 and May–September 2024. All have verified local Parquet copies. July 2024 remains in Downloads. See [inventory](docs/data_inventory.md), [quality and airport sequence notes](docs/data_quality.md#ten-month-bts-verification--21-december-2026) and [offline commands](docs/collection_guide.md#approved-ten-month-run--21-december-2026). This extends flight coverage only.

## Earlier acquisition status — 19 December 2026

- July 2024 BTS was found in Downloads and validated in place: 634613 rows, 110 columns, all 31 dates; no redownload or relocation.
- Acquired and technically checked: ORD public airport-operations reports for both pilot months; ORD NOAA GHCNh annual 2023/2024 Parquet and lossless-column month subsets; domestic All Carriers T-100 for January 2023/July 2024; Form 41 P-5.2 for 2023 Q1/2024 Q3.
- Populated FAA advisory indexes are saved for 2023-01-11 and 2024-07-19. Historical accessibility is demonstrated for those dates, not all archive history.
- Equipment-delay acquisition remains blocked: the public OPSNET Delays view redirects to the FAA portal. No credentials, guest-hidden bulk actions or access controls were bypassed.
- [Acquisition execution and review](docs/acquisition_execution.md) contains scope, actual files/counts, blockers, manual steps and replay commands. [Source registry assets](docs/source_registry.json) retain per-file evidence; [new schema metadata](docs/acquired_schemas.json) accompanies the existing dictionary.

ORD is a bounded engineering access test, not a research sample selected for the students. Raw sources/nulls/classifications are preserved. No statistical analysis, incident classification, commits or pushes were performed in this acquisition phase.

## Documentation

- [Data inventory](docs/data_inventory.md): all original research notes, source status, download updates, SEC disclosures, missing datasets and limitations.
- [Collection guide](docs/collection_guide.md): available collection guidance and storage workflow; unavailable earlier instructions are explicitly identified.
- [Data dictionary](docs/data_dictionary.md): source-documented variable definitions; actual CSV schema remains to be validated.
- [Data quality](docs/data_quality.md): available observations and pending missingness/validation checks.
- [Research questions](docs/research_questions.md): proposed questions and evidence needs.
- [AI usage log](docs/ai_usage_log.md): assistance history and verification limits.
- [Assistant instructions](AGENTS.md): repository conventions and research-integrity rules.
- [Source registry](docs/source_registry.json) and [status notes](docs/source_registry_notes.md): candidate sources, local acquisition evidence and unknown metadata.
- [Repository inspection](docs/repository_files.json): recursively discovered project files, sizes and raw checksums; environments, Git internals and runtime logs are excluded.
- [Machine-readable dictionary](docs/data_dictionary.json): all observed columns and source-supplied definitions.
- [Execution record](docs/setup_execution.md): commands, test outcomes, blocked checks and acquisition handoff.
- [Acquisition checklist](docs/data_acquisition.md) and [execution/review](docs/acquisition_execution.md): preserved original guidance and current acquisition outcomes.

## Repository structure

```text
Aviation-Risk-Research/
├── README.md
├── AGENTS.md
├── .gitignore
├── requirements.txt
├── docs/
│   ├── data_inventory.md
│   ├── data_dictionary.md
│   ├── collection_guide.md
│   ├── data_quality.md
│   ├── research_questions.md
│   └── ai_usage_log.md
├── data/
│   ├── raw/
│   │   ├── bts/
│   │   ├── faa/
│   │   ├── noaa/
│   │   └── sec/
│   ├── interim/
│   ├── processed/
│   └── manual/
├── scripts/
│   ├── download/
│   ├── validation/
│   └── utilities/
├── notebooks/
├── tests/
└── logs/
```

The diagram is a logical layout; the existing local project folder has not been renamed. Empty directories use `.gitkeep` placeholders. Raw sources retain their contents; optional derived Parquet belongs in the interim/processed directories. All data and logs are Git-ignored. Already tracked historical source paths are reported in the inventory; no files were untracked automatically. No commit or push was made.

## Environment setup

Use Python 3.11 or newer. This setup was executed with Python 3.12.16. For a fresh clone without a virtual environment:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip check
python -m pytest -q
```

Do not overwrite an existing environment blindly: inspect its version first. The automatically created Python 3.9 bootstrap environment was retained locally as `.venv-bootstrap-3.9/`, then a compatible `.venv/` was created. No global packages were installed. [requirements.txt](requirements.txt) lists requested dependencies; [requirements-lock.txt](requirements-lock.txt) captures the versions installed here, not a universal cross-platform lock.

## Reproduce January validation

From the repository root with the environment activated:

```sh
python -m scripts.validation.validate_bts \
  'data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_1.csv' \
  --expected-month 2023-01
```

The default creates a new timestamped local output directory under `logs/validation/`. Exit codes: 0 = implemented checks completed without failing findings; 1 = technical findings requiring review; 2 = blocked/error. Existing report directories and raw files are never overwritten. A bounded-memory DuckDB database and spill directory are temporary scratch storage; no derived dataset is substituted for the source. See [execution record](docs/setup_execution.md) for exact commands used and [collection guide](docs/collection_guide.md) for acquisition procedures.

## Initial data gaps (historical; see current acquisition status above)

No completed July 2024 BTS CSV was found locally, so July validation could not run. OPSNET delays/operations, T-100, P-5.2, NOAA GHCNh, A4A benchmark files, GAO/OIG reports and ASRS exports are not locally acquired. FAA/SEC collections are incomplete. Download history is preserved but is not evidence of current browser activity. See the [inventory](docs/data_inventory.md) and source registry before acquiring more data. Students decide which sources are relevant; no original research analysis has been performed.

The preceding absence statements describe the initial repository-only inspection. July and the bounded acquisition pilots are now available as documented above. Remaining gaps include actual equipment-delay rows, broader student-defined facility/station/date coverage, source-population/QC/timezone verification and the out-of-scope report/benchmark collections. July's external Downloads path still requires a separately reviewed migration plan for portability.
