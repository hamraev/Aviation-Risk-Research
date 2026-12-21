# Data quality

## Current evidence

No missingness profile, row-count validation, duplicate audit, coverage validation or linkage validation has been performed as part of this reorganization.

- The preserved notes report an earlier VS Code spot check of the January 2023 CSV header and early January rows containing carrier, tail, flight and origin fields. That observation is not a completeness or linkage validation.
- The preserved notes report that Quick Look did not finish loading the January CSV.
- The local BTS readme supplies field definitions; actual CSV types, formats and missing-value representations remain unverified.
- The July 2024 download status is historical and has not been rechecked. No NOAA dataset is present in this repository.

## Planned validation

| Check | Status | Required evidence |
| --- | --- | --- |
| File integrity and parseability | Not run | File sizes, checksums, encoding, parser settings and errors |
| Period and reporting coverage | Not run | Row counts by date, carrier and airport; comparison with source scope |
| Missingness | Not run | Per-field counts and rates, stratified by cancellation/diversion status |
| Duplicate records | Not run | Candidate-key definition and duplicate examples; do not assume flight number alone is unique |
| Value and code validity | Not run | Codebooks, indicator domains, timing and delay consistency |
| Advisory deduplication | Not run | Replacement chains and distinct-event register |
| Joins and time alignment | Not run | Key match rates, unmatched examples, time zones and overnight handling |
| Event-study controls | Not run | Event windows, traffic/weather controls and comparable non-event periods |

Source-documented nulls for diverted flights must not automatically be classified as data defects. Do not convert missing delays to zero without justification. Record future results with date, input files, method, output location and unresolved limitations.


## Completed technical validation — 19 December 2026

The initial “not run” checklist above is preserved as history; this section is the current technical status. Student verification is pending. No causal interpretation, model selection or incident classification was performed.

Input: data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_1.csv

Local report: logs/validation/bts-2023-01-initial/report.json; parser rejects: logs/validation/bts-2023-01-initial/rejects.jsonl (empty). These outputs are ignored by Git. Validation timestamp: 2026-12-20T00:31:39.179296+00:00.

| Check | Result |
| --- | --- |
| File size | 243337180 bytes |
| SHA-256 | `3d26a67c290b5356c4fdbb5ec7412ed82eecd0a89084b431d5ee44c801482816` |
| Source unchanged | Size and SHA-256 match before/after profiling |
| Record count | 538837 |
| Column count | 110: 109 source-defined fields plus an unnamed trailing field |
| Required fields | All 21 requested fields present exactly once |
| Dates | 2023-01-01 through 2023-01-31; 31 distinct dates; no missing, invalid or out-of-month dates |
| Carriers | 15 |
| Origin / destination airports | 339 / 339 |
| Exact duplicate rows | 0 |
| Malformed records | 0 DuckDB rejects, 0 width errors, 0 blank records; independent count reconciles |
| Implemented value checks | No violations of implemented indicator, HHMM, numeric finiteness or nonnegative distance/cause-delay checks |
| All 110 columns | Names, inferred logical types, missing counts and percentages recorded in report and dictionary |

### Selected missingness results

| Field | Missing count | Missing % |
| --- | ---: | ---: |
| Tail_Number | 1006 | 0.186698 |
| DepTime | 9978 | 1.851766 |
| DepDelay | 9982 | 1.852508 |
| ArrTime | 10519 | 1.952167 |
| ArrDelay | 11640 | 2.160208 |
| CancellationCode | 528542 | 98.089404 |
| ActualElapsedTime | 11640 | 2.160208 |
| CarrierDelay | 422124 | 78.339832 |
| WeatherDelay | 422124 | 78.339832 |
| NASDelay | 422124 | 78.339832 |
| SecurityDelay | 422124 | 78.339832 |
| LateAircraftDelay | 422124 | 78.339832 |
| (unnamed trailing column) | 538837 | 100.000000 |

### Structural versus unclassified missingness

The supplied BTS readme explicitly states that ArrDelay and ActualElapsedTime remain null for diverted flights. Each has 1345 missing values on rows with Diverted=1 and 10295 other missing values requiring review. No diverted rows had a nonmissing value in either field. This partitions observed blanks; it does not establish why the remaining blanks occur.

CancellationCode and the five delay-cause fields have extensive missingness. Their conditional reporting requirements and code meanings are not supplied in the local readme, so these blanks remain unclassified rather than labeled errors or replaced with zero. The unnamed column is retained and flagged as a schema inconsistency.

### Scope and remaining checks

Duplicate equality compares parsed field strings across all 110 columns, without numeric coercion or trimming; differences only in CSV quoting are not separate values. Logical types are inferred from all accepted records, but raw columns stay VARCHAR. A successful technical profile is not an assertion that every official BTS business rule has been verified. HHMM and other domain checks are disclosed technical heuristics; 2400 is allowed. Source completeness relative to the reporting universe, official cancellation code mappings, timezone semantics, joins and conditional missingness still require verification. No quality remediation was applied.

July 2024 validation was not run: no completed local file was found. No data was downloaded for this setup. FAA/SEC HTML files were inventoried and checksummed, not semantically validated. No statistical modeling or research analysis was performed.


## Acquisition validation update — 19 December 2026

The earlier absent-July/no-NOAA statements above are retained as history. July was found in Downloads and validated without relocation or redownload. Current acquisition evidence is in [the execution/review record](acquisition_execution.md) and per-file registry assets. Student verification remains pending.

| Source/report | Rows | Columns | Technical status |
| --- | ---: | ---: | --- |
| July BTS | 634613 | 110 | quality_checked |
| T-100 Jan 2023 | 34771 | 45 | quality_checked |
| T-100 Jul 2024 | 38251 | 45 | quality_checked |
| P-5.2 2023 Q1 | 582 | 63 | quality_checked |
| P-5.2 2024 Q3 | 594 | 63 | quality_checked |
| ORD operations Jan 2023 | 31 | 11 | quality_checked |
| ORD operations Jul 2024 | 31 | 11 | quality_checked |
| GHCNh ORD annual 2023 | 12912 | 329 | quality_checked |
| GHCNh ORD annual 2024 | 13851 | 329 | quality_checked |

July SHA-256: `08894d7a211469ff69234ea0ba5c8bad1abe565d0bfe3f1b547798a605078173`. Size: 287485513 bytes. All requested fields and all 31 dates are present, with no invalid/out-of-month dates, malformed records or exact duplicate rows detected; source unchanged. All-column names, inferred types and blank counts/percentages are in the local JSON report. The unnamed 110th column is retained.

T-100 actual YEAR/MONTH values and P-5.2 actual YEAR/QUARTER values match the requested periods on every row. Archive CRCs, strict CSV shape and required fields passed. No exact duplicates were found under each validator’s stated equality definition. Missing values remain unchanged and are profiled, not reinterpreted.

NOAA monthly subsets contain 1352 rows for January 2023 and 1118 for July 2024, retaining all 329 native fields. All 744 source-clock hour bins have observations in each month. This is not variable-level hourly completeness or proof that flags/sentinel values are acceptable. No timezone conversion, weather matching or missing-value filling was performed. FAA standard-report derivatives preserve 11 displayed cell strings, not the bulk-download dictionary.

FAA equipment-delay validation is **not run**: no equipment rows were acquired because the public Delays view redirects to the FAA portal. Initial BTS search-form and CSV-sniffer adapter issues were corrected and regression-tested; they are not unresolved data-source blockers. See [manual steps and review](acquisition_execution.md).

## Offline monthly BTS verification — 21 December 2026

[Reproduction commands](collection_guide.md#monthly-bts-pilot--21-december-2026) · [source locations](data_coverage_audit.md). Both version-1 monthly profiles passed. Registered SHA-256 values matched before and after; July was read in Downloads. The unchanged validation rerun reused both receipts.

| Month | Records | Distinct days | Fields | Missing requested fields | Malformed / exact duplicate rows | Temporary Parquet bytes |
|---|---:|---:|---:|---:|---:|---:|
| 2023-01 | 538,837 | 31 | 110 | 0 | 0 / 0 | 20,796,937 |
| 2024-07 | 634,613 | 31 | 110 | 0 | 0 / 0 | 26,469,049 |

DuckDB read 1,173,450 rows from each combined representation. All calendar dates present, same ordered headers (including last unnamed position), no inferred type differences. No within-month mapping conflicts. Cross-month comparison flags nine airport IDs with different sequence IDs. These are review flags, not proof of errors or different airports; do not silently substitute either key. No reporting or IATA carrier mapping conflicts detected in observed nonempty pairs.

Per-column empty counts matched both validation reports in aggregate for CSV and temporary Parquet. Each copy passed ordered batch equality on every field and row. Date, airline and origin filters passed on both representations. The technical receipts under `logs/validation/bts-monthly-v1/` contain missing counts and percentages and counts split by cancellation/diversion status. These groups do not establish why a value is absent. Retain the earlier documented diverted-flight exceptions; do not treat missing actual times for cancellations as automatic errors or zero delays. Comparison receipts are in `logs/bts_access/`. No research suitability or successful external joins implied.
