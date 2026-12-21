<!-- markdownlint-disable-file -->
# AVI-POC implementation · 21 December 2026

[Approved plan](../../plans/2026-12-20/aviation-technical-poc-plan.md) · P01-T01–T05 complete. Offline verification only. No business alignment changes; no BRD/PRD/ADR cited.

### P01-T01 — Resolve months offline

config/bts_months.json and scripts/download/bts_months.py: all eight disabled/missing in the dry run. Both protected inputs resolved by registry hash. Configuration and override tests passed.

### P01-T02 — Gate access on validated bytes

scripts/validation/{validate_bts,bts_monthly}.py, tests/test_bts_monthly.py: two successful new profiles, 31 days each, 1,173,450 rows total, compatible 110 positions; nine airport sequence changes retained for review. Both unchanged receipts reused.

### P01-T04 — Limit transfers to explicit opt-ins

scripts/download/{http_download,bts_months}.py, scripts/utilities/acquisition_registry.py, tests/test_bts_months.py: mocked transport and recovery tests passed, 13 real registry entries checked. No live acquisition.

### P01-T03 — Local DuckDB access and verified caches

scripts/utilities/bts_access.py and tests/test_bts_access.py: exact ordered Arrow comparisons of both temporary Parquet copies (20,796,937 / 26,469,049 bytes), matching empty-field counts, raw and cached filters, exports and stale-cache handling. Reduced writer groups to 16,384 rows after initial memory failure; moved fixture outside report directory.

### P01-T05 — Blank template and offline verification

docs/{incident_evidence_template,collection_guide,data_quality,ai_usage_log}.md and tests/test_bts_access.py: template shape checked; macOS temporary directory resolved before symlink guard. BTS_VERIFY_LOCAL=1 python -m pytest -q --tb=short: 56 passed, 0 failed. Dry run, check_source_registry, validate twice and combined inspect --schema --missing passed. Reproduction in [guide](../../../docs/collection_guide.md).

### P01 — Complete

All five items verified offline. No source registry changes or retained pilot cache. No live transfer test by request. No implementation blockers; review airport sequence flags before linkage.

### P01-T01–T05 · approved live extension, 21 December 2026

User authorized eight candidates only. Disk preflight: 778 GiB free. Start with dry run and one verified month; preserve both existing CSVs.

P01 extension complete: [approved configuration](../../../config/bts_months_approved.json), registry and acquisition history, inventory, guide, quality notes and AI log. Eight sequential live fetches passed; ten validated CSVs, 5,782,548 records, ten equivalent Parquet copies. All 34 registry assets matched local checksums and sizes. Nine airport sequence flags retained. Tests: 56 passed, zero failures. [Reproduction](../../../docs/collection_guide.md#approved-ten-month-run--21-december-2026). No code or plan changes.
