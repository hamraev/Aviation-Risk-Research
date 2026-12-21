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

## Ten-month BTS verification — 21 December 2026

This extends the two-month pilot. All eight new archives matched the official [BTS directory](https://www.transtats.bts.gov/PREZIP/) byte counts and passed ZIP integrity and extraction checks. The existing January and July originals matched prior SHA-256 values. All ten successful monthly receipts were reused on the combined check; no CSV was cleaned or replaced.

| Month | Records | Calendar days present/expected | CSV bytes | Parquet bytes | CSV : Parquet |
|---|---:|---:|---:|---:|---:|
| 2022-11 | 546,410 | 30/30 | 247107799 | 21148195 | 11.68:1 |
| 2022-12 | 557,095 | 31/31 | 251230458 | 21776241 | 11.54:1 |
| 2023-01 | 538,837 | 31/31 | 243337180 | 20796937 | 11.70:1 |
| 2023-02 | 502,749 | 28/28 | 226716225 | 18935227 | 11.97:1 |
| 2023-03 | 580,322 | 31/31 | 262501619 | 21957775 | 11.95:1 |
| 2024-05 | 609,743 | 31/31 | 276385363 | 24107589 | 11.46:1 |
| 2024-06 | 611,132 | 30/30 | 276835835 | 24178662 | 11.45:1 |
| 2024-07 | 634,613 | 31/31 | 287485513 | 26469049 | 10.86:1 |
| 2024-08 | 619,025 | 31/31 | 279954110 | 23644448 | 11.84:1 |
| 2024-09 | 582,622 | 30/30 | 262990818 | 21532740 | 12.21:1 |
| Total | 5,782,548 | 304/304 | 2614544920 | 224546863 | 11.64:1 |

- All months: identical ordered headers (109 named + trailing unnamed position), all 27 required fields, no invalid or out-of-month dates, malformed records, exact duplicate rows within a month or violations of implemented domain rules. Reporting dates are disjoint across files. Missing **values** remain: August 2024 has no populated Div2TailNum or Div2WheelsOff, so their inferred types are unknown rather than VARCHAR and BIGINT respectively. Neither column is absent. No automatic filling or type coercion.
- Parquet: ordered batch comparison of every parsed cell against its CSV before cache publication, including blanks and repeated rows. Verified each source/cache hash binding and all 110 combined empty-field counts against summed monthly profiles. CSV-to-Parquet reduction 91.41%. The eight ZIPs add 230321249 bytes; all 10 CSVs + 10 Parquet files + 8 ZIPs total 3069413032 bytes including external July, excluding metadata, logs and scratch.
- Registry: 21 entries passed schema/path checks. Recomputed SHA-256 and size matched all 34 unique registered assets across sources. These are local integrity checks, not publisher signatures. All 56 tests passed with BTS_VERIFY_LOCAL=1.
- Local receipts: `logs/validation/bts-monthly-v1/`, `logs/acquisition/bts-*/attempt.json`, `logs/bts_access/comparison-244bb6e9a74046ffa9d7fdf3e12f72fb.json` and adjacent Parquet JSON manifests. See [commands](collection_guide.md#approved-ten-month-run--21-december-2026).

### Airport identifier review

No conflicting nonempty reporting-code or IATA-code mappings to DOT airline IDs in either direction; no airport-code versus AirportID conflicts across origins and destinations. No within-month mapping flags. All nine cross-month flags are AirportID → AirportSeqID changes. The [BTS-supplied field definitions](../data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/readme.html) reproduced in the [dictionary](data_dictionary.md) distinguish the airport across years from its time-specific attribute record. The latter can change when attributes such as name or coordinates change. A sequence change alone does not identify the attribute, effective date or reason.

| Code | AirportID | Sequence observed Nov 2022–Mar 2023 | Sequence observed May–Sep 2024 |
|---|---:|---:|---:|
| BPT | 10728 | 1072804 | 1072805 |
| DIK | 11315 | 1131503 | 1131504 |
| FSM | 11778 | 1177802 | 1177803 |
| GUC | 12012 | 1201205 | 1201206 |
| MFE | 13256 | 1325602 | 1325603 |
| MLI | 13367 | 1336706 | 1336707 |
| MQT | 13459 | 1345903 | 1345904 |
| OAK | 13796 | 1379609 | 1379610 |
| RDD | 14487 | 1448702 | 1448703 |

The comparison covers sampled months only. April 2023–April 2024 is not observed. No identifier was merged, replaced or backfilled.
