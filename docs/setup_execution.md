# Technical setup execution record

Date: 19 December 2026. AI tool: OpenAI Codex. Scope: repository inspection, programming, environment setup, technical data validation and source discovery only. Student verification of all results remains pending. No modeling, causal interpretation, incident classification, competition submission text or visuals were produced.

## Files created or modified

- Root: README.md, AGENTS.md, .gitignore, requirements.txt, requirements-lock.txt, pytest.ini. Python environment selection also created/updated .vscode/settings.json.
- Documentation: docs/data_inventory.md, docs/data_dictionary.md, docs/data_dictionary.json, docs/data_quality.md, docs/collection_guide.md, docs/source_registry.json, docs/source_registry_notes.md, docs/repository_files.json, docs/ai_usage_log.md and this record. Existing docs/research_questions.md was not changed; questions remain for student review, not selected by the assistant.
- Utilities: scripts/validation/validate_bts.py, scripts/utilities/inventory_repository.py, scripts/utilities/check_source_registry.py.
- Tests: tests/test_validate_bts.py and tests/test_registry.py.
- Local-only runtime outputs: logs/setup/inspection_before.json; logs/validation/bts-2023-01-initial/report.json and rejects.jsonl; .venv/ (Python 3.12.16). The initial Python 3.9 environment created by automatic discovery was preserved under .venv-bootstrap-3.9/.
- Existing raw datasets, HTML contents and source paths were not changed in this request. All requested directories already existed and were retained. No notebook, downloader or statistical analysis pipeline is claimed to exist.

## Successful checks

- `python -m pytest -q`: 12 synthetic-data tests passed. Coverage includes complete month, leap month, string-exact duplicates, malformed widths, malformed quoting, missing required fields, invalid dates/values, diversion nulls, unnamed fields, fractional type inference, source/report overwrite protection, CLI exit status and registry status validation.
- `python -m pip check`: no broken requirements found. All eight requested packages installed into the isolated Python 3.12 environment; direct and transitive versions captured in requirements-lock.txt.
- `python scripts/utilities/check_source_registry.py`: 13 entries validated (12 candidates plus July BTS).
- January CSV profile: 538837 rows, 110 columns, all 21 requested fields, all 31 January dates, 15 reporting carriers and 339 origin / 339 destination airports; zero malformed records, exact duplicate rows or implemented value-domain violations. See data_quality.md for missingness and limitations.
- File checksum before/after January validation agrees. Raw-file snapshot verification checks all five non-placeholder data files, including data/.DS_Store; metadata is not a research dataset.
- Original committed README research notes remain a byte-for-byte prefix of docs/data_inventory.md. No notes were removed.
- Final relative-link check: links resolve across all 10 project Markdown documents. Machine dictionary contains 110 observed columns and 109 supplied definitions. `git diff --check` reported no whitespace errors.

## Failures, corrections and limits

- Automatic environment discovery initially selected Python 3.9.6, below the requested minimum. Corrected by creating a Python 3.12.16 virtual environment while retaining the bootstrap directory; no global packages were installed.
- Initial synthetic tests found that DuckDB does not accept an empty list for `nullstr`. Corrected to explicit empty-field handling with `force_not_null` for all raw string columns; the final suite passes. No failed parser configuration was used to report the real dataset as validated.
- Sandbox restrictions blocked access to the external installed runtime. Authorized escalated execution was used for environment creation, package installation and local Python checks. This is not a data-download failure.
- A computed logical type does not change raw strings. Local HHMM leading zeros and identifier formatting are retained. The extra all-empty, unnamed field is not silently removed.
- Structural missingness is established only for diversion-related ArrDelay and ActualElapsedTime nulls in the supplied readme. Other nulls, code mappings and reporting requirements remain unclassified/unverified.
- July 2024 validation is blocked by absence of a completed local file. Browser and external Downloads folder were not inspected. No claim is made that a historical download is still active.
- Source discovery verified documentation/interfaces, not actual dataset exports or permissions. NOAA access warnings and FAA interface changes are noted, not treated as global unavailability.
- No tracked blob is at least 50 MiB. The 243 MB CSV is not tracked. Existing tracked HTML at old paths and .DS_Store metadata are reported, not untracked automatically. Git deletion indicators for old HTML paths predate this request; their moved originals remain on disk. No staging, commits, pushes or history edits were performed.

## Exact reproduction commands

Run from the repository root. Use Python 3.11+; the executed runtime was Python 3.12.16. On a fresh setup only, create the environment; do not overwrite an existing environment automatically:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip check
python -m pytest -q
python scripts/utilities/check_source_registry.py
python scripts/utilities/inventory_repository.py --output logs/setup/new-inspection.json
python scripts/utilities/inventory_repository.py --verify logs/setup/inspection_before.json
python -m scripts.validation.validate_bts \
  'data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_1.csv' \
  --expected-month 2023-01
```

The snapshot-verify command requires the initial local snapshot; on another machine create an initial snapshot first. The validator's omitted output-dir option generates a new timestamped directory and refuses to overwrite reports. The first executed January scan explicitly used `--output-dir logs/validation/bts-2023-01-initial`; reusing that path intentionally fails rather than replacing the evidence. CLI exit 0 means the implemented checks found no failing criteria, 1 means findings, and 2 means blocked/error. An unnamed column and unresolved missingness are still disclosed when exit is 0.

Read-only Git inspection commands used:

```sh
git status --short
git ls-files -s
git ls-tree -rl HEAD
git diff --check
```

Original-note preservation check:

```sh
git show HEAD:README.md | .venv/bin/python -c \
  'import sys; from pathlib import Path; original=sys.stdin.buffer.read(); assert Path("docs/data_inventory.md").read_bytes().startswith(original); print("Original notes preserved")'
```

The above preservation check targets the unchanged initial HEAD (2c1a155); after a future commit use `git show 2c1a155:README.md` to compare the same historical notes.

## Recommended acquisition handoff (student decisions required)

1. Locate or finish the previously started July 2024 BTS download without duplicating a completed file; validate it with expected month 2024-07 after local presence/completion is confirmed.
2. Obtain the applicable official BTS cancellation codebook and conditional delay-reporting rules before assigning meaning to missing cause fields or codes. Preserve the supplied metadata.
3. Test a small, student-approved public OPSNET Delays and Airport Operations export; record date/facility filters and actual access restrictions, not presumed permission to individual-flight data.
4. Verify a current NOAA GHCNh station-file access route and have students specify station/year scope. Retain migration warnings and don't substitute a guessed ISD endpoint.
5. Have students select T-100 carrier universe, P-5.2 period/dimensions, additional FAA/SEC documents, benchmarks and report sources from the registry as needed. AI may help acquire/validate selected sources, but not choose research methodology, classify incidents or interpret results.
6. Track actual download and validation dates and maintain source-specific limitations. Do not mark absent datasets `downloaded` merely because documentation is accessible.
