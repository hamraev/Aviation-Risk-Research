# AI assistance history

This log covers assistance visible in the current conversation and repository. It is not a reconstruction of unavailable earlier conversations.

| Date | Assistance | Verification and limits |
| --- | --- | --- |
| 2026-12-19 | Committed the existing inventory and non-CSV source files at user request; commit 2c1a155. | CSV remained local and untracked. Nothing was pushed. |
| 2026-12-19 | Reorganized the repository to the user-specified layout and content mapping; preserved the original README notes in the data inventory, retained overview/feasibility in README, added documentation and assistant instructions, and moved raw source files by provider. | Read local notes and BTS source readme. No live source checks, new downloads, statistical validation or modeling were performed. Dictionary definitions are source metadata, not verified CSV schema. |

The pre-existing README mentions earlier browser/download observations and a CSV spot check. Those notes are preserved in [the inventory](data_inventory.md); this assistant did not independently repeat them during the reorganization.

## Reorganization checks

- Compared the original committed README with the beginning of the inventory: notes preserved byte-for-byte.
- Compared Git blob hashes for all three relocated HTML files with their original committed versions: unchanged.
- Checked relative documentation links and every requested directory: all exist.
- Checked Git exclusion for the relocated CSV: ignored. The CSV directory was moved without editing its contents; no CSV checksum comparison or data profiling was performed.
- Ran `git diff --check` and editor diagnostics on the Markdown documents: no issues reported.
- No new commit or push was made for this reorganization.

## Technical setup for MTFC — 19 December 2026

| Date | AI tool | Task | Files affected | Student verification | Influence on research decisions |
| --- | --- | --- | --- | --- | --- |
| 2026-12-19 | OpenAI Codex | Inspect repository, ignored datasets, source references and Git tracking; propose safe future migration; preserve all existing research notes | docs/data_inventory.md, docs/repository_files.json, local logs/setup/inspection_before.json | Pending; files and check evidence are available for independent review | Engineering organization only; no new moves, data acquisition or research conclusions |
| 2026-12-19 | OpenAI Codex | Prepare Python 3.12 venv and install requested dependencies; preserve automatically created 3.9 bootstrap environment; capture installed versions | requirements.txt, requirements-lock.txt, .gitignore, .vscode/settings.json, local .venv/ and .venv-bootstrap-3.9/ | Pending; runtime version and pip check recorded | Enables permitted programming; no methodological choice |
| 2026-12-19 | OpenAI Codex | Implement/test read-only disk-backed DuckDB CSV validator, repository inventory and registry checker; profile existing January data | scripts/validation/validate_bts.py, scripts/utilities/inventory_repository.py, scripts/utilities/check_source_registry.py, tests/test_validate_bts.py, tests/test_registry.py, pytest.ini, docs/data_quality.md, docs/data_dictionary.md, docs/data_dictionary.json, local validation JSON/JSONL | Pending; 12 automated tests pass; source checksum unchanged; July not run because completed file absent | Technical findings only; no cleaning, filling, classification, causal interpretation or modeling |
| 2026-12-19 | OpenAI Codex | Locate official candidate source descriptions/interfaces and create acquisition tracker | docs/source_registry.json, docs/source_registry_notes.md, docs/collection_guide.md | Pending; documentation access is not actual successful acquisition or permission verification | Discovery only; students determine relevance and independently interpret sources |
| 2026-12-19 | OpenAI Codex | Document reproduction commands, scope and academic-integrity boundaries | README.md, AGENTS.md, docs/setup_execution.md, docs/ai_usage_log.md | Pending; students must verify technical outputs and current competition rules independently | No competition submission text or visuals authored; prior research questions not expanded or selected |

Current execution evidence and limitations are recorded in [setup execution](setup_execution.md). The earlier “no new datasets downloaded” statements concern research data; installing programming dependencies is not dataset acquisition. Existing source contents were not overwritten, no records were changed, and no commits or pushes were made.

## Local setup commit preparation — 19 December 2026

At the user's request to proceed with the commit workflow, OpenAI Codex checked the configured Git author identity and reviewed the staged setup files. Historical data-path deletions were excluded from the setup commit by unstaging them; no raw files were changed or removed. Earlier no-commit statements describe the preceding setup phase. The new local commit records the environment, utilities, tests and documentation only; no push is authorized or performed. Student verification of research sources and interpretation remains pending, and this action introduces no research decisions.


## 19 December 2026 — Acquisition planning

ChatGPT checked the GitHub registry and public source documentation, added docs/data_acquisition.md and linked it in docs/collection_guide.md. Suggested a two-month technical pilot and candidate proxy checks for student review. No local datasets were downloaded, correlations tested, incidents classified or research results produced. Students must verify the original sources and independently decide scope and methodology.

## Acquisition implementation — 19 December 2026

| Date | AI tool | Task | Files affected | Student verification | Influence on research decisions |
| --- | --- | --- | --- | --- | --- |
| 2026-12-19 | OpenAI Codex | Locate completed July CSV in Downloads and validate it in place; avoid duplicate transfer and migration | docs/source_registry.json, docs/data_acquisition.md, docs/data_quality.md; local July validation report | Pending; size, checksum, schema, dates, malformed rows, duplicates and missingness recorded | Technical verification only; no event or causal labels |
| 2026-12-19 | OpenAI Codex | Implement and execute parameterized public acquisition for FAA standard operations reports, historical advisory indexes, NOAA station-years, T-100 months and P-5.2 quarters | scripts/download/http_download.py, bts_table.py, noaa_hourly.py, opsnet.py, faa_advisories.py; new ignored raw files, archives, metadata and receipts | Pending; pilot scope and per-file provenance in registry assets; actual equipment-delay access remains blocked | ORD uses the existing checklist's bounded access example after no alternative scope was supplied; not a student-approved research sample or national collection. No model, financial estimate, proxy validation or incident classification |
| 2026-12-19 | OpenAI Codex | Add generic/source-specific technical validators and optional raw-preserving month/display-string Parquet subsets | scripts/validation/validate_table.py, validate_weather.py, validate_opsnet_report.py; delimiter parameter in validate_bts.py; ignored logs/validation and data/interim | Pending; all implemented profiles and limitations recorded; variable/QC/time semantics not assumed | Engineering transformations only; nulls and source classifications retained |
| 2026-12-19 | OpenAI Codex | Implement file-locked registry updates, actual form parsing, safe existing-extraction reuse and regression tests | scripts/utilities/acquisition_registry.py, html_forms.py, check_source_registry.py; tests/test_acquisition.py; .gitignore | Pending; tests exercise no-clobber behavior, blocked transfers, archive safety, malformed records, periods and derivative preservation | No research interpretation; fixes affect reproducibility and correctness |
| 2026-12-19 | OpenAI Codex | Preserve prior notes and document current availability, implementation review, replay commands and exact FAA manual fallback | README.md, docs/acquisition_execution.md, docs/data_acquisition.md, docs/collection_guide.md, docs/source_registry_notes.md, docs/data_inventory.md, docs/data_dictionary.md, docs/acquired_schemas.json, docs/data_quality.md, docs/ai_usage_log.md | Pending; engineering record is not submission text. Tests and preservation checks recorded in execution/review | Students independently verify sources, choose scope/methodology, interpret findings and author all competition submissions |

No original raw source was overwritten, moved or deleted. Earlier Git commits are historical; no automatic commit or push was performed for this acquisition phase. The completed July source remains external in Downloads until a separately reviewed migration/reference plan is authorized. Technical profiling does not establish research fitness.

## Feature-source inventory and actuarial education — 20 December 2026

| Date | AI tool | Task | Files affected | Student verification | Influence on research decisions |
| --- | --- | --- | --- | --- | --- |
| 2026-12-20 | OpenAI Codex | Read the user's attachment and required repository/feasibility context; map all 55 supplied candidates to source cards, raw fields, local coverage, timing, missingness, leakage and technical acquisition tiers | docs/feature_inventory.md | Pending; prior source/schema profiles reused with limits. Derived candidates were not computed or validated | No relevance/importance scores, final shortlist, incident labels or final feature definitions selected |
| 2026-12-20 | OpenAI Codex | Document nine proxy-review families and unavailable-construct limitations | docs/proxy_candidates.md | Pending; no proxy-to-target correlation or empirical predictive evidence produced | No proxy is claimed validated/externally supported; unsupported substitutions remain unknown |
| 2026-12-20 | OpenAI Codex | Teach candidate mathematical families, validation, actuarial risk/financial distinctions, simulation uncertainty and mitigation concepts through unrelated hypothetical library/play-money examples | docs/modeling_options.md, docs/model_validation_checklist.md, docs/actuarial_learning_guide.md | Pending; authoritative educational reference locations checked; source-version caveat corrected for an archived ASB draft | No competition equation, fitted model, prediction, annual frequency/loss, mitigation effect, insurance coverage or simulation result selected/generated |
| 2026-12-20 | OpenAI Codex | Check document coverage, unique candidate IDs, scoring-weight arithmetic, local links, hypothetical-example arithmetic and editor diagnostics | The five new working documents; this append-only log entry; a new dated RPI research evidence note | 55 candidate IDs and 9 proxy cards checked; eight blank-scoring maxima total 100; links/toy arithmetic/editor checks passed. No code tests or data profiling rerun | Student-owned cutoff, baseline, endpoint, substantive scores and final variables/models remain unresolved by design |

The attachment and all raw data remain unchanged. No additional datasets were downloaded, no competition feature pipeline or model was implemented, no package was installed, and no commit or push was made. These are technical working/educational documents, not student-authored competition report content. Current competition rules and all project source interpretations still require independent student verification.

## 20 December 2026 — Data coverage and technical feasibility audit

Codex (RPI research) created the [coverage audit](data_coverage_audit.md), [local CSV matrix](feature_availability_matrix.csv), [source catalog](incident_source_catalog.md), [conditional acquisition checklist](historical_acquisition_plan.md) and [research record](../.copilot-tracking/research/2026-12-20/data-coverage-and-technical-feasibility-audit-research.md). The CSV is ignored by repository policy. Reviewed prior technical and educational notes, checked local file hashes against receipts, counted source codes and notice links, inspected existing validation outputs and public metadata, and checked matrix IDs, dimensions and weather fields. Did not rerun full profiles, retrieve bulk data, alter originals, test joins, classify events, evaluate predictors, choose methodology or publish changes.

Student verification pending: source scope, terms, publication vintages, identity and time mappings, document sufficiency and all substantive decisions. The checklist proposes future work only. Public descriptions do not resolve guest delay access or guarantee historical completeness. These materials support technical planning, not submission text.

## 21 December 2026 — Offline BTS proof of concept

Codex implemented the approved five tasks: opt-in monthly acquisition, validation receipts and compatibility diagnostics, DuckDB filters and exports, optional checked Parquet, synthetic and local tests, [blank template](incident_evidence_template.md) and [commands](collection_guide.md). See [file record](../.copilot-tracking/changes/2026-12-20/aviation-technical-poc-changes.md) and [technical results](data_quality.md). All 56 tests passed with local pilots enabled after correcting fixture paths, temporary-directory resolution and memory use. The registry check passed; the eight disabled candidates were inventoried offline. Only mocked requests tested transfer behavior. No live downloads, data moves, raw edits, dependency installation, commits or pushes. Student review remains necessary for airport sequence changes, scope, source meaning, missingness interpretation, evidence and all research decisions. No incidents, research features, models or submission content generated.

## 21 December 2026 — Approved BTS acquisition and verification

Codex used the existing tools, a separate eight-month opt-in configuration and sequential live acquisition after dry run and disk check. November 2022 passed before the remaining seven. Updated registry and acquisition history, inventory, collection guide and [quality results](data_quality.md). Reused both pilots without moving or redownloading. Verified ten monthly Parquet files, registry sizes and hashes, date/field coverage and identifier mappings. All 56 tests passed. BTS field definitions explain sequence semantics, not the cause or date of each change. No identifier edits, incident labels, feature selection, statistical modeling, submission writing or remote publication. Student review of source suitability remains independent.

## 21 December 2026 — Synthetic statistical exploration lab

Codex added [general statistics](../scripts/utilities/exploration.py), [plotting](../scripts/utilities/exploration_plots.py), a [fictional insurance claims notebook](../notebooks/claims_exploration.ipynb), [synthetic tests](../tests/test_exploration.py), README instructions and generated-output ignore rules. Added Matplotlib and ipykernel to the project environment and dependency records. No new statistical framework or external data source.

Verification: `python -m pytest -q tests/test_exploration.py` passed 12 tests after fixing numeric conversion of group keys. `python -m pip check` passed. A fresh project Jupyter kernel executed all seven code cells from the notebooks directory and rendered three figures containing six plots. The checked-in example is output-free. Only synthetic claims and known numerical fixtures were used; no aviation exploration, incident classification, competition decisions, model fitting or submission material. Student verification of assumptions, input meaning and any later application remains pending.

## 21 December 2026 — Interactive synthetic one-way lab

Codex implemented [Fieldbook](../scripts/eda/), its [JSON example](../config/eda_example.json), [tutorial](../notebooks/eda_tutorial.ipynb), [tests](../tests/test_eda.py) and [guide](eda_user_guide.md). Updated README, ignored generated reports, added Plotly and recorded dependencies. The earlier claims notebook now contains locally saved outputs; the source execution test allows these without clearing them.

Verification: `python -m pytest -q` (82 passed, optional local BTS pilot skipped), `python -m pip check` (clean), tutorial code cells and the guide’s synthetic CLI workflow passed. A separate 6,000,000-row synthetic run generated HTML and CSV in about 27.5 seconds locally; each of five one-way tables reconciled to the input count. Checked local navigation, sorting, filtering, themes, charts, comparisons and generated CSV payload; embedded browser download persistence not confirmed. This is not a performance guarantee. No aviation exploration, incident decisions, model or submission material. Student verification of data meaning, independence, exposure and timing remains outstanding.

## 21 December 2026 — Aviation dashboard follow-up

At the student's explicit request, Codex adapted [Fieldbook](../scripts/eda/aviation.py) to real BTS carrier-days, suggested seven exploratory inputs and conditional direction hypotheses, generated three descriptive reports and updated the configuration, dashboard, scatter arithmetic, tests and guide. This extends the preceding synthetic-only work. No fitted model, incident labeling, causal inference or submission writing. Students must independently review candidate choices, timing, assumptions, baseline and recovery definitions.

`python -m scripts.eda.aviation` checked ten local cache hashes against receipts and reconciled 5,782,548 records to 4,682 carrier-days, cancellations and recorded delay counts. Verified outcome switching and feature cards locally. `python -m pytest -q`: 84 passed, optional BTS pilot skipped. No fresh raw-file audit or live source verification.

## 21 December 2026 — Expanded operational context and recovery definitions

Codex extended the aviation configuration, generator, [guide](eda_user_guide.md) and tests. Rebuilt three 13-feature reports from 5,782,548 BTS rows. Separate ORD comparison matched 62 dates with FAA traffic and NOAA daily wind and temperature values. This does not verify weather QC, units, time alignment or capacity. The optional signed excess and sustained-return calculator was tested on invented examples only. Students retain responsibility for evidence, baseline, thresholds, windows and interpretation. No incident was selected or attributed. Commands: `python -m pytest -q` (85 passed, 1 optional skip) and `python -m scripts.eda.aviation` (four reports); checked both explorer layouts locally.

## 22 December 2026 — Incident evidence and baseline setup

Codex verified two primary-source review leads and documented data acquisition triggers in the [guide](eda_user_guide.md). Added a same-weekday baseline option to the [runner](../scripts/eda/aviation.py) using explicitly supplied pre-event reference dates. The calculator retains reference exposures and rejects incomplete inputs. Verified with synthetic tests: 86 passed, one optional local pilot skipped; checked CLI help. No bulk acquisitions, incident classification, real incident estimates, model fitting or publication. Students still verify scope, dates, reference comparability and recovery assumptions.

## 22 December 2026 — Student-approved Delta pilot

After the student confirmed the bounded Delta pilot and assumptions, Codex created an ignored local configuration, verified the DL-to-19790 mapping in the local June and July caches, and ran the approved comparison and two sensitivity rules. The reference dates include the July 4 period; approval for the pilot is not independent verification that these dates were unaffected. Results are descriptive deviations from the selected baseline, not outage attribution or submission material. No data acquisition, fitting, raw edits, commit or push. Tests: 86 passed, one optional check skipped.
