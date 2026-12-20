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
