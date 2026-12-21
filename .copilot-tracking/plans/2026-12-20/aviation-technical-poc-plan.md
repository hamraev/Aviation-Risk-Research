<!-- markdownlint-disable-file -->
# RPI Plan: Aviation technical proof of concept

**AVI-POC · 20 December 2026 · standalone, planning only** · `.copilot-tracking/plans/2026-12-20/aviation-technical-poc-plan.md`

## Executive Summary

Make a local DuckDB reader useful with **zero new downloads**. Add a separate opt-in path for eight months, feeding the same validation gate. Leave January 2023 in the repository and July 2024 in Downloads. No new packages, cloud services, research features or automatic acquisition. The following paths, flags and interfaces are proposals, not installed commands.

## Phase Checklist

### [ ] P01: One local pilot, from original file to student-requested subset

**Goals:** Reproduce access to selected validated records without changing source bytes. Before: single-file profiling and table-specific downloads. After: a shared monthly manifest, optional acquisition and explicit exports, tested offline first.

#### [ ] P01-T01: Resolve months and acquisition permissions

**Goals:** Separate existing inputs from permission to fetch.
**Requirements:** R1 — create `config/bts_months.json` with independent booleans under `enabled`:

```json
{"enabled":{"2022-11":false,"2022-12":false,"2023-02":false,"2023-03":false,
            "2024-05":false,"2024-06":false,"2024-08":false,"2024-09":false}}
```

**Details:** New `scripts/download/bts_months.py`: reject unknown, duplicate or nonboolean entries; absent keys disabled. Default dry run is offline, lists reuse/missing/blocked, writes nothing. Fetch requires both true and explicit month selection with --fetch. Never fetch 2023-01 or 2024-07. Resolve registry paths, assets, existing CSV/ZIP and validation receipts before network access; ambiguous, unreadable or changed registered files stop that month. Allow a checked local path override for July matching its registered hash; no migration.
**References:** [Registry](../../../docs/source_registry.json), [coverage and external path](../../../docs/data_coverage_audit.md).
**Dependencies:** Existing Python 3.11+ environment; user review before implementation.

#### [ ] P01-T02: Gate each file on validation

**Goals:** Apply the same checks to pilots and new months.
**Requirements:** R2 — reuse [validate_bts](../../../scripts/validation/validate_bts.py) and extend only missing checks. Compare ordered original headers, duplicate/blank columns, inferred types and parse failures by month. Reconcile counts, malformed rows, calendar completeness, null counts/percentages, flag domains, negative distance, HHMM including 2400 and exact duplicates. Check code↔ID conflicts within and across months for carriers and both airport roles. Flag code reuse and changes for review, not automatic remapping.
**Details:** Both pilot reports have the same 110 positions including a trailing unnamed field. Verify these exact names individually for each file:

- FlightDate, Reporting_Airline, DOT_ID_Reporting_Airline, IATA_CODE_Reporting_Airline, Flight_Number_Reporting_Airline, Tail_Number
- Origin, OriginAirportID, OriginAirportSeqID, Dest, DestAirportID, DestAirportSeqID
- CRSDepTime, CRSArrTime, DepTime, ArrTime, DepDelay, ArrDelay, Cancelled, CancellationCode, Diverted, Distance
- CarrierDelay, WeatherDelay, NASDelay, SecurityDelay, LateAircraftDelay

Preserve every column including extras and the blank position via reversible aliases. Missing required fields, invalid structure, failed validation or incompatible requested schemas block combined access; report drift by name rather than silently unioning. Retain raw strings, signed delays and original null conventions. Break out nulls by cancellation/diversion status; classify as structural only with field-specific documentation. Do not require actual arrival on a cancelled flight, infer zero delay or treat category blanks as technical failures. Add an offline validate subcommand to the T03 CLI. On missing or stale receipts call profile with a fresh per-month run directory, then run the cross-month checks. Never acquire missing inputs. Test that unchanged reruns reuse matching receipts and inspect rejects unvalidated inputs with the validation command. Save versioned receipts under `logs/validation/`; reuse only matching hash, month and check version.
**References:** [Dictionary](../../../docs/data_dictionary.md), [quality](../../../docs/data_quality.md), [validation checklist](../../../docs/model_validation_checklist.md).
**Dependencies:** T01 resolution; can run before any downloads.

#### [ ] P01-T03: Expose read-only student utilities

**Goals:** Students inspect and subset one or more validated months without loading all rows into memory.
**Requirements:** R3 — new `scripts/utilities/bts_access.py` exposes load_months, filter_dates (inclusive), filter_airlines (explicit identifier), filter_airports (origin/destination/either), inspect_schema, inspect_missing and export_subset. Require explicit months, parameterized values and allowlisted identifiers. No implicit aggregation, deduplication, outcomes or incident attribution.
**Details:** Use local disk-backed DuckDB with bounded memory and ignored scratch space. Preserve raw columns; parse dates separately for predicates. Optional per-month Parquet under `data/interim/bts/`: bind source hash, ordered header map and conversion version; compare counts, nulls and row multisets including duplicates before reuse. Reject stale cache, fall back to validated CSV. Explicit CSV/Parquet subset export only under `data/processed/`, no overwrite or symlink escape; record source hashes, filters and output count.
**References:** [Inventory](../../../docs/feature_inventory.md), [matrix](../../../docs/feature_availability_matrix.csv), [proxy cautions](../../../docs/proxy_candidates.md).
**Dependencies:** T02; no network dependency.

#### [ ] P01-T04: Add incremental acquisition

**Goals:** Download only approved missing archives, one at a time.
**Requirements:** R4 — reuse [HTTP and ZIP helpers](../../../scripts/download/http_download.py) and [extraction reuse](../../../scripts/download/bts_table.py), not the T-100 form. Verify exact [BTS listing](https://www.transtats.bts.gov/PREZIP/) href and bytes for `On_Time_Reporting_Carrier_On_Time_Performance_1987_present_YYYY_M.zip` (unpadded month). Reject redirects outside the expected HTTPS source, HTML, size mismatch and bad CRC. Add optional guarded checks to HTTP helper before publishing, leaving other callers unchanged. Use bounded GET retries/backoff for transient failures, not invalid content.
**Details:** Before transfer check free bytes for listed ZIP, extraction allowance and scratch reserve; recheck declared expanded sizes, member count and limits before CRC/extraction. Reject traversal, links and collisions. Use new staging paths and no-clobber publication under `data/raw/bts/ontime_YYYY_MM/`; require one matching flight CSV, preserve readme and ZIP. Reuse verified local archives offline. Compute ZIP and CSV SHA-256; distinguish local fingerprints from publisher verification. Pass CSV through T02. Log URLs, timestamps, attempts, sizes, hashes, reuse, errors and report path under `logs/acquisition/`. No partials as successful assets.
Extend [registry helper](../../../scripts/utilities/acquisition_registry.py) for locked, idempotent creation of `bts_ontime_YYYY_MM` rows (current functions require existing IDs). Update [registry](../../../docs/source_registry.json) only on execution, preserve prior attempts, distinguish downloaded ZIP from quality_checked CSV. Keep issues_found in reports, not registry status. Do not promote failed months.
**References:** [Historical plan](../../../docs/historical_acquisition_plan.md), [registry checker](../../../scripts/utilities/check_source_registry.py).
**Dependencies:** T01–T02; independent of T03.

#### [ ] P01-T05: Supply blank evidence form and verify offline

**Goals:** Give students a neutral recording form and reproducible checks.
**Requirements:** R5 — new `docs/incident_evidence_template.md`: one blank table row with Source URL, Source publication date, Event date, Original timestamp, Time zone, Reported restoration timestamp, Reporting organization, Affected organization, Source document location, Evidence notes. No examples or labels. Extend [collection guide](../../../docs/collection_guide.md) with commands and [AI log](../../../docs/ai_usage_log.md) with actual work and verification limits at implementation.
**Details:** Add `tests/test_bts_months.py`, `tests/test_bts_access.py`; extend [validator tests](../../../tests/test_validate_bts.py). Use temporary fixtures and mocked HTTP: disabled/invalid configuration, protected months, rerun without requests, redirects, retries, low space, truncation, checksum/CRC mismatch, unsafe ZIP, registry failure/restart, missing/renamed fields, bad dates/times, cancelled blanks, ID drift, duplicate retention, filter boundaries, empty results, export safety and Parquet equivalence. Check template blank. Optional local smoke test: January 538,837 and July 634,613 rows, 31 dates each, unchanged hashes; report unavailable external path separately. Never run live downloads in tests.
**References:** [Incident catalog](../../../docs/incident_source_catalog.md), [project rules](../../../AGENTS.md).
**Dependencies:** T01–T04 for integration; form independent.

## User Decisions and Requirements

User brief tasks 1–5 map to R1/R4, R2/R3, R2, R3 and R5. Students retain month approval, operator/airport scope, date boundaries, evidence interpretation and export choices. No selection needed for offline development. No full archive, modeling, rankings, classification, incident entries, commits or pushes.

## Planning Readiness and Next Step

Review required before implementation. No approval implied for transfers. The CSV matrix is Git-ignored; use the inventory if unavailable on another machine. Review copy: local planning artifact only.

### Storage and risks

The eight [directory entries](https://www.transtats.bts.gov/PREZIP/) total **230,321,249 bytes** at inspection. Eight CSVs at pilot sizes suggest **1.95–2.30 GB** additional, or **2.18–2.53 GB** with ZIPs, excluding working files. Existing CSVs total 0.531 GB. Proposed initial free-space budget: 5 GB for all eight without optional caches; not a guarantee. Check per filesystem and month, reserve 2 GB for temporary work, and re-estimate Parquet/export needs from the first conversion. Stop safely on insufficient space. Listing metadata is not proof of payload validity.

### Proposed commands after review and implementation

From repository root using the existing environment. First block is offline; new CLIs do not exist yet.

```sh
source .venv/bin/activate
python -m pytest -q
python -m scripts.utilities.check_source_registry
python -m scripts.download.bts_months --config config/bts_months.json --dry-run
python -m scripts.utilities.bts_access validate --months 2023-01 2024-07
python -m scripts.utilities.bts_access inspect --months 2023-01 2024-07 --schema --missing
python -m scripts.utilities.bts_access parquet --months 2023-01
python -m scripts.utilities.bts_access export --months 2023-01 --start 2023-01-01 --end 2023-01-31 --airport ORD --role either --output data/processed/ord-example.csv
```

Optional transfer example **only if students approve and enable this month**:

```sh
python -m scripts.download.bts_months --config config/bts_months.json --months 2022-11 --fetch
python -m scripts.utilities.check_source_registry
```

## Critique Disposition

[Standard critique](../../reviews/plans/2026-12-20/aviation-technical-poc-plan-critique.md): PC-001 accepted and addressed in T02 and the command sequence. Offline validation now precedes inspection with fresh output directories for changed inputs. Ready for user review; no open technical planning blockers.

## Follow-Up Items

No data migration, further sources or additional months in scope.
