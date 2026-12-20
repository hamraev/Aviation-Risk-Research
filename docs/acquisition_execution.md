# Acquisition execution and review

19 December 2026 (America/Chicago; machine receipts use UTC). Technical engineering record, not competition submission material. Student verification remains pending. No models, causal interpretation, incident classification or financial estimates were produced. No commits or pushes were performed.

## Plan and scope

1. Read AGENTS, README, the acquisition checklist, source registry, quality notes and collection guide; preserve their historical notes.
2. Search nested repository data and Downloads before any new flight-data download. Reuse July in place, since moving requires a separate reference/migration review.
3. Use the checklist's **ORD pilot** for January 2023 and July 2024 as a bounded access/engineering test. No different scope was supplied. ORD is not a student-approved research sample or a national dataset. Retain T-100 All Carriers and Form 41 source scopes rather than choosing carriers or classes for research.
4. Follow actual public forms and published object listings. Do not guess export filenames, forge privileges, bypass authentication or request guest-hidden bulk actions.
5. Acquire without clobbering existing data, validate actual file/container/schema/period contents, and update registry evidence after each acquisition. Keep technical receipts under ignored logs; keep raw files unmodified.
6. Test preservation, failed-download handling, archive extraction, period checks and derived outputs. Review limitations and provide manual steps for genuine blockers. Stop before analysis.

## Completed acquisitions and technical checks

| Source | Actual local scope | Technical result |
| --- | --- | --- |
| July 2024 BTS on-time | Existing Downloads CSV, 287485513 bytes; no redownload, copy or move | 634613 rows, 110 columns, all 31 July dates, all 21 required fields; zero malformed rows, exact duplicates or implemented domain violations; SHA-256 unchanged |
| OPSNET Airport Operations | ORD, Jan 2023 and Jul 2024; two public Standard Report HTML files | 31 dated rows and 11 displayed columns each; expected dates/facility, numeric-cell syntax and duplicate checks pass; raw display strings retained in optional Parquet |
| Historical FAA advisories | All ATCSCC categories for 2023-01-11 and 2024-07-19; two saved dated index pages | Historical indexes return populated results; original advisory 027 is untouched and was not redownloaded. Availability of two days is not proof of full archive completeness |
| NOAA GHCNh | Official station USW00094846, named CHICAGO OHARE INTL AP in the published station list; annual 2023/2024 original Parquet | 12912 / 13851 annual rows; 329 native fields each; source station, date parse, schema, duplicates and missing values profiled |
| NOAA target-month subsets | Jan 2023: 1352 rows; Jul 2024: 1118 rows, retaining all 329 fields | Each target month has observations in all 744 source-clock hour bins. This does **not** verify every variable, QC flag, sentinel, timezone conversion or spatial representativeness |
| BTS T-100 Domestic Segment (All Carriers) | Jan 2023 and Jul 2024, all original table fields | 34771 / 38251 rows; 45 columns; expected YEAR/MONTH values on every row, required fields, nonnegative passenger/departure values, shape, duplicates and missingness checked |
| BTS Form 41 Schedule P-5.2 | 2023 Q1 and 2024 Q3, all original table fields | 582 / 594 rows; 63 columns; expected YEAR/QUARTER values, strict record shape, duplicates and missingness checked. No cost calculations or sign-based financial reclassification |

All completed table profiles report `quality_checked` under their implemented technical criteria. That stage is not a claim of research fitness. Nulls, source QC codes and classifications were not filled, removed or changed. Flight-level source readmes, BTS ZIP archives, extracted CSVs, Documentation.csv and Term.csv are retained. Existing January data was not downloaded again.

### Evidence locations

- [Source registry](source_registry.json): each dataset's top-level path describes its latest recorded asset; `assets` preserves earlier files, archives and per-file validation references. `acquisition_attempts` preserves failed attempts separately from successful acquisition stage.
- [Technical schema snapshot](acquired_schemas.json): observed columns/types and supplied BTS definitions for the newly acquired tables. Native NOAA definitions/units require its official documentation; unknown metadata remains unknown.
- Existing July CSV stays at `/Users/gayrathamraev/Downloads/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_7/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_7.csv`. The registry records this external absolute path. Portable relocation is a remaining task, not performed silently.
- Raw files: data/raw/faa/OPSNET_operations_ORD_2023-01.html and OPSNET_operations_ORD_2024-07.html; data/raw/faa/advisory_indexes/; data/raw/noaa/GHCNh_USW00094846_2023.parquet and GHCNh_USW00094846_2024.parquet; data/raw/bts/t100_2023_01/, t100_2024_07/, p52_2023_01/ and p52_2024_03/, with their corresponding ZIPs.
- Optional derived subsets: data/interim/noaa/ and data/interim/faa/. Raw NOAA is already official Parquet. The monthly NOAA subsets filter only Year/Month and preserve every selected row/column/null. FAA derivatives preserve displayed cell strings; they are not full bulk-export schemas.
- Local reports: logs/validation/bts-2024-07-acquisition/report.json; noaa-ORD-2023/report.json; noaa-ORD-2024/report.json; opsnet-operations-ORD-2023-01.json; opsnet-operations-ORD-2024-07.json; t100-2023-01.json; t100-2024-07.json; p52-2023-Q1.json; p52-2024-Q3.json.
- HTTP/form/listing/manifests: logs/acquisition/. Raw sources and technical logs remain Git-ignored.

## Blocked acquisition: equipment-related OPSNET delays

The observed public [Delays view](https://www.aspm.faa.gov/opsnet/sys/Delays.asp) redirects to `https://www.aspm.faa.gov`, including when reached with a normal public session initialized from Airport Operations. The portal response is HTTP 200 **but is not equipment-delay data**. No equipment rows were acquired. Evidence is in logs/acquisition/opsnet-delays-ORD-2023-01/blocked.json and opsnet-delay-session-check.json.

The Airport Operations page's public Standard Report works, but its Data Download option is hidden for guests (`guest=true`, `lvl=-1`). The automation does not change those values or submit the guest-hidden bulk-download command. Access to that public standard report does not establish permission for individual-flight or preliminary data. The Delays redirect does not by itself establish why access is blocked or that all historical data is unavailable.

### Exact manual FAA delay export handoff

1. Open [FAA Operations & Performance Data](https://www.aspm.faa.gov/) and follow **OPSNET → Delays**. If redirected, use the offered **MyAccess Login** only with the student's/authorized user's own account. Do not request another user's credentials or assume access approval. Record whether the view actually becomes available. If it does not, save the access error and request assistance/permission through the site's normal support route.
2. On an accessible Delays view, select **Dates → Range**, from **01/01/2023** through **01/31/2023**, **All Days**. Under **Facilities**, choose **Facility**, enter **ORD** and add/select it. Do not leave facilities blank: the public form indicates blank means all facilities.
3. In **Output**, use **Delay By Cause Report** if offered, then **Groupings → Date and Facility** where supported. Select **MS Excel** (or retain the original HTML report if that is the only available format), and **Run**. Preserve equipment counts and equipment-specific minutes as actually reported; do not multiply equipment counts by an all-cause average or assign all ground-stop minutes to equipment.
4. If the account offers **Summary Data Download**, export it separately with the same dates/facilities. Verify the supplied documented fields `LOCID`, `YYYYMMDD`, `EQUIP`, `WX`, `VOL`, `RW`, `OTHER`, `GS_DEL`, `GS_MIN` and available additional fields. Summary equipment counts do not automatically supply equipment-specific minutes. Do not assume absent facility-days mean zero.
5. Save each original export to a **new** path under data/raw/faa/, for example `OPSNET_delays_ORD_2023-01_original.xlsx`. Record retrieval time, view, filters, facility selection, reporting population, attribution basis and exact export URL if available. A title/HTML landing page is not a successful export.
6. Repeat with **07/01/2024–07/31/2024**. Keep System Impact/causal-facility and Occurred At measures distinct. Do not label equipment-category days as independent technology incidents.
7. For a completed **CSV** summary export, run the strict generic validator below. If Excel is provided, preserve the workbook; a CSV validator cannot inspect an HTML-disguised .xls or a real .xlsx. Add a format-specific adapter based on the observed schema rather than silently converting it. Update the registry only after local presence and format checks.

Official references: [OPSNET manual](https://aspmhelp.faa.gov/index/OPSNET_Manual.html), [Summary Data Download fields](https://aspmhelp.faa.gov/index/OPSNET_Delays__Summary_Data_Download.html), [Delay by Cause](https://www.aspm.faa.gov/aspmhelp/index/OPSNET_Delays__Delay_By_Cause_Report.html), [Airport Operations dictionary](https://aspmhelp.faa.gov/index/Airport_Operations__Data_Download_Dictionary.html). Menu availability must be confirmed in the authorized session; it was not observed behind a login in this task.

```sh
python -m scripts.validation.validate_table \
  'data/raw/faa/OPSNET_delays_ORD_2023-01.csv' \
  --required LOCID --required YYYYMMDD --required EQUIP \
  --date-column YYYYMMDD --date-format '%Y%m%d' --expected-month 2023-01 \
  --station-column LOCID --expected-station ORD --nonnegative EQUIP \
  --output logs/validation/opsnet-delays-manual-2023-01.json
```

The path is a proposed filename for a future actual CSV, not an acquired file. Do not run that command against an Excel workbook or claim it has already passed.

## Implementation

- scripts/download/http_download.py: bounded streaming HTTPS GET/POST, existing-file reuse before network transfer, container checks, SHA-256, atomic no-clobber publication, incomplete-response detection and preserved failed partials; safe ZIP extraction to a new directory.
- scripts/download/bts_table.py: actual form options/hidden fields and all original table-variable controls; parameterized dataset/year/period. Original archives and supplied definitions retained. Existing extracts must match their archive before reuse.
- scripts/download/noaa_hourly.py: station/year validation and confirmation in the official explorer object listing before fetching a file; no unlisted object is marked available.
- scripts/download/opsnet.py: public operations Standard Report replay only, with bounded facilities/month and a stop on view redirects. It deliberately does not implement a hidden authenticated export or a fabricated equipment adapter.
- scripts/download/faa_advisories.py: parameterized date query with all original category flags; saves indexes, not incident labels.
- scripts/validation/validate_table.py: independent streaming CSV width/syntax audit plus disk-backed DuckDB profiling; exact period values, required columns, missingness, dates, station/facility and selected numeric checks. Parser failures cannot be reported as zero malformed records.
- scripts/validation/validate_weather.py and validate_opsnet_report.py: source-specific technical checks and optional no-clobber Parquet subsets without raw-value remediation.
- scripts/utilities/acquisition_registry.py and html_forms.py: evidence-only updates, file-locked atomic registry metadata writes, asset history and actual form parsing. File locking currently uses POSIX fcntl (macOS/Linux).

## Review findings and corrections

- Initial BTS export selected a separate U.S. government **search** form and returned a 404. This was an **adapter bug**, not evidence that BTS data was unavailable. Corrected by selecting the observed `DL_SelectFields.aspx` action; all four exports then succeeded. Original failed attempts remain in history and are explicitly superseded.
- A minimal advisory request omitted category checkboxes and returned no matches. Corrected by submitting the original form's actual category flags; both historical dates return populated indexes. Empty filtered results were not treated as archive unavailability.
- Regression tests found DuckDB's CSV sniffer could infer an extra field from a malformed width. Corrected with an independent strict streaming width/syntax audit before DuckDB. Raw values were not repaired.
- Updated the operations replay to use the form's actual `facilityType=l` value. Saved reports were independently checked for ORD, all expected dates and the displayed schema; no existing report was overwritten or redownloaded.
- Review added checks for extracted-file/archive equality, registry writer locking, failed-attempt preservation, selected-period mismatches, and derivative null/column preservation.
- Candidate-key validation, official conditional missingness rules, weather variable/QC interpretation and timezone alignment remain student-reviewed gaps. Date coverage and successful downloads alone cannot establish causal attribution or research fitness.

## Reproduction

From the repository root, activate the existing Python 3.12 environment. No new dependencies were needed. A new log/report directory is required for each rerun; raw downloads will be reused after format checks, not transferred again.

```sh
source .venv/bin/activate
python -m pytest -q
python scripts/utilities/check_source_registry.py

python -m scripts.validation.validate_bts \
  '/Users/gayrathamraev/Downloads/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_7/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_7.csv' \
  --expected-month 2024-07

python -m scripts.download.opsnet --kind operations --facilities ORD --month 2024-07 \
  --log-dir logs/acquisition/opsnet-operations-ORD-2024-07-rerun
python -m scripts.download.opsnet --kind delays --facilities ORD --month 2023-01 \
  --log-dir logs/acquisition/opsnet-delays-ORD-2023-01-rerun
python -m scripts.download.faa_advisories --date 2023-01-11 \
  --log-dir logs/acquisition/faa-advisories-2023-01-11-rerun
python -m scripts.download.noaa_hourly --station USW00094846 --year 2023 \
  --log-dir logs/acquisition/noaa-ORD-2023-rerun
python -m scripts.download.noaa_hourly --station USW00094846 --year 2024 \
  --log-dir logs/acquisition/noaa-ORD-2024-rerun
python -m scripts.download.bts_table --dataset t100 --year 2023 --period 1 \
  --log-dir logs/acquisition/t100-2023-01-rerun
python -m scripts.download.bts_table --dataset t100 --year 2024 --period 7 \
  --log-dir logs/acquisition/t100-2024-07-rerun
python -m scripts.download.bts_table --dataset p52 --year 2023 --period 1 \
  --log-dir logs/acquisition/p52-2023-Q1-rerun
python -m scripts.download.bts_table --dataset p52 --year 2024 --period 3 \
  --log-dir logs/acquisition/p52-2024-Q3-rerun
```

A reused file does not get a fabricated new download date. Preserve earlier receipts for the actual acquisition timestamp. The FAA delays command currently exits blocked (2); continue the independent commands after that expected blocker. To repeat weather/operations derivation choose **new** report and derived directories; they will not overwrite existing artifacts. Full validation CLI options are available using `--help`.

## Final verification results

- `python -m pytest -q`: **32 passed**; original and acquisition regression tests included.
- Registry checker: **13 dataset entries valid**, including all registered per-file asset paths. Acquired assets match their recorded SHA-256 checksums.
- `python -m compileall -q scripts tests`: no compilation errors. `python -m pip check`: no broken requirements.
- Relative links resolve across **12 Markdown documents**. `git diff --check` reported no whitespace errors.
- **Four original research source files** match the initial inventory checksums (macOS .DS_Store metadata excluded); the existing external July CSV also still matches its validation SHA-256.
- Original committed research inventory remains preserved byte-for-byte at the beginning of docs/data_inventory.md.
- Git staged diff is empty. No raw source files, logs, commits or remote history were staged/published by this task.

## Remaining work

- Acquire actual equipment-related FAA delay rows through an authorized accessible report. No such rows are present yet.
- Have students confirm airport/station scope before expanding beyond the bounded ORD pilot. No national weather/operations coverage is claimed.
- Review actual FAA/BTS reporting populations, missingness/codebooks and NOAA QC/sentinel/time conventions. Do not infer zeros, independent incidents or causal labels.
- Propose a separate migration/reference map before moving July out of Downloads; external absolute paths reduce portability but avoid duplicate transfer and unauthorized relocation in this task.
- GAO/OIG/ASRS, A4A and additional SEC/FAA evidence remain outside this acquisition implementation unless students request specific source collection. Prior source gaps and research notes remain preserved.
