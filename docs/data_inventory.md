# Aviation Risk Research — data inventory

Working research inventory, not a competition submission. Updated 19 December 2026.

## Feasibility
Public flight outcomes and dated advisories support a preliminary event-study or disruption model, subject to inspecting the files, defining comparable controls and validating joins. They do not by themselves establish independent technology-failure frequency, incident loss, insurance claims or mitigation effectiveness. One failure can produce many notices and delayed flights.

## Sources and status
- BTS TranStats, Reporting Carrier On-Time Performance: https://www.transtats.bts.gov/ . Official download page inspected; January 2023 and July 2024 pre-zipped monthly files were started in Safari. Verify download completion and move them to data/ before analysis. These are flight outcomes, not technology-outage labels.
- FAA ATCSCC Advisories Database: https://www.fly.faa.gov/ . The 11 January 2023 result list contains NOTAM-related notices. data/FAA_ATCSCC_2023-01-11_027.html is a saved example: it reports the NOTAM system down and replaces advisory 025. Notices are not independent incidents; historical completeness and bulk access remain to be checked.
- FAA OPSNET delay detail: official ASPMHelp documentation describes aircraft ID for individual delay entries, duration, delay types and causes. Check export, definitions, coverage and whether causes identify a specific technology failure. https://www.aspm.faa.gov/aspmhelp/

## Still to verify or obtain
- Incident register with distinct events, timestamps, affected systems, locations, providers and authoritative attribution.
- FAA OPSNET summary delays and operations; BTS T-100 exposure; NOAA hourly weather; Form 41 and A4A cost benchmarks. These were candidates in the research chat, not yet inspected here.
- Incident-specific financial losses, claims, passenger impacts, redundancy costs and mitigation results. Public completeness and access are unknown; seek official reports, operator records or insurer data as appropriate.

## Next checks
Inspect the two BTS files and reporting coverage; document event windows from authoritative reports; align dates, time zones, carriers and airports; compare with suitable non-event periods and traffic/weather controls. Check missingness and duplicate advisories. Keep observed outcomes separate from modeled assumptions and estimates.

- SEC, Delta Air Lines Form 8-K (8 August 2024), saved as data/SEC_Delta_8K_2024-08-08.html. Source: https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm. Delta reports about 7,000 cancellations over five days following the 19 July CrowdStrike-caused outage; estimated September-quarter revenue impact of $380m, non-fuel expense of $170m and a $50m fuel-expense reduction. It claims damages of at least $500m while pursuing legal claims. These are one company's estimates and claims, not a comprehensive incident-loss dataset or adjudicated recovery.

## Download and availability update
- January 2023 BTS file completed and was moved into data/ as an extracted folder. It contains a 243.3 MB CSV and BTS readme.html. The readme lists flight date, carrier, flight number, tail, origin and destination, scheduled/actual times, delays, cancellation indicator and code, and broad delay categories. Quick Look did not finish loading. Verify coverage, missingness and actual values before modeling.
- July 2024 BTS file is still downloading in Safari; move and inspect it when complete.
- NOAA NCEI Global Hourly / Integrated Surface Database documentation describes hourly and synoptic observations including wind, visibility and precipitation, with data from more than 20,000 stations. This is a candidate weather control; station-to-airport matching, time alignment and missingness need checking. The page warned of a cloud migration affecting access, and its Launch Data Access link returned 404 during this check. No NOAA data was downloaded. Documentation: https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database
- A spot check in VS Code displayed the January CSV header and early January 2023 rows with carrier, tail, flight and origin fields. This is not a completeness or linkage validation.

## Repository organization update — 19 December 2026

All research notes above are preserved verbatim from the original README, including historical paths and download observations. The feasibility paragraph is also retained in the current [project overview](../README.md). Historical browser status is not a live status check.

### Current local source locations

| Original location | Current location |
| --- | --- |
| data/FAA_ATCSCC_2023-01-11_027.html | [FAA advisory](../data/raw/faa/FAA_ATCSCC_2023-01-11_027.html) |
| data/SEC_Delta_8K_2024-08-08.html | [SEC disclosure](../data/raw/sec/SEC_Delta_8K_2024-08-08.html) |
| data/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/ | [BTS January 2023 source folder](../data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/) |

The BTS source folder includes the original CSV and [source field definitions](../data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/readme.html). CSV contents were not edited and remain excluded from Git. No July 2024 BTS or NOAA data file was found in this repository during reorganization; external download state was not checked.

See [collection guidance](collection_guide.md), [variable definitions](data_dictionary.md), [validation status](data_quality.md) and [AI assistance history](ai_usage_log.md). No missing datasets were acquired during this change, and the original limitations still apply.

## Current status — technical setup, 19 December 2026

This section supersedes historical availability claims only where supported by new local evidence. Original notes above remain unchanged. This is engineering documentation, not a student competition submission.

| File and current location | Format | Size (bytes) | Current evidence |
| --- | --- | ---: | --- |
| data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_1.csv | CSV | 243337180 | Technical profile completed; 538837 accepted rows and 110 columns; source unchanged |
| data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/readme.html | HTML | 12152 | Local source metadata; 109 field definitions |
| data/raw/faa/FAA_ATCSCC_2023-01-11_027.html | HTML | 9418 | Saved advisory; not a complete archive |
| data/raw/sec/SEC_Delta_8K_2024-08-08.html | HTML | 29788 | Saved filing; not a comprehensive financial-loss dataset |

A recursive repository inspection included ignored files and nested directories, excluding Git internals, virtual-environment packages, caches and runtime logs from the delivered inventory. No ZIP archive, July 2024 CSV, NOAA file, OPSNET export, T-100 file or Form 41 dataset was found. The only additional non-placeholder data item is data/.DS_Store (10244 bytes), which is macOS metadata, not a dataset. The complete file listing and raw-data SHA-256 hashes are in local logs/setup/inspection_before.json; a shareable repository inventory is in [repository_files.json](repository_files.json).

### Stale or contradictory notes

- Historical “July 2024 BTS file is still downloading” and “inspect the two BTS files” are not proof of two locally completed files. Only January was found; browser/download-folder state was not checked. July validation is blocked pending a completed file.
- Historical January download-in-progress instructions are superseded by the existing, technically validated January CSV.
- Historical source paths refer to locations before the earlier reorganization. The mapping table above identifies their current locations. No raw files were moved during this technical setup.
- Original NOAA notes refer to ISD. The [official GHCNh product page](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) describes GHCNh as replacing ISD and currently warns of migration-related access disruptions. Product documentation was located; no station data was acquired. A historical 404 does not establish global unavailability.
- The original “not a competition submission” wording describes these working notes. The repository now supports the 2026–2027 MTFC project; AI-authored technical documentation is not submission text.

### Acquisition tracking

[source_registry.json](source_registry.json) registers all 12 requested candidate sources plus a separate July 2024 BTS entry. [Registry notes](source_registry_notes.md) explain statuses and verification limits. A source page being found is not a successful download; null metadata means unknown, not zero. Download dates are not inferred from local modification times or dates inside documents.

### Outstanding data gaps

Missing locally: July 2024 BTS; FAA OPSNET delays and airport operations; BTS T-100; Form 41 P-5.2; NOAA GHCNh; A4A benchmark data files; GAO and DOT OIG reports; NASA ASRS exports. FAA advisories and SEC disclosures are only isolated saved documents, not complete collections. Independently verified incident records, exposure denominators, losses/claims, redundancy costs and mitigation evidence remain gaps from the original notes. Students determine which evidence is required and how it may be used.

## Safe migration plan — proposal only

1. Keep all existing raw files at their current paths. No further migration is needed for the requested provider layout.
2. Before any future move, search README, AGENTS, docs, scripts, notebooks and the registry for the exact old path; distinguish executable references from historical evidence.
3. Record file size and SHA-256 and check for destination collisions; never overwrite or redownload a valid source.
4. Present the source/destination/reference mapping for student review before moving. Preserve historical notes verbatim and add a dated mapping instead of silently changing them.
5. After an authorized move, verify checksums, update current executable links and registry paths, and rerun affected tests. Record the action in the AI usage log.

### Git tracking caveat

The initial commit already tracks three HTML source documents at their historical paths and data/.DS_Store, plus root .DS_Store and README. No tracked blob reaches 50 MiB; the 243 MB CSV is not tracked. The historical paths were already absent in the working tree at the start of this request because of the earlier move, so Git reports three deletions. This setup neither staged those deletions nor removed files from the index. The new data/ ignore rule also hides the relocated untracked HTML files; review source-retention policy before a future commit. No tracked files were automatically untracked, no history was rewritten, and no commit or push was made.


## Acquisition phase update — 19 December 2026

Earlier local-absence statements are historical, not current availability. A completed July CSV (287485513 bytes) was located in Downloads and validated in place (634613 rows); no duplicate download or migration occurred. Newly acquired files include two public ORD operations reports, two populated historical advisory indexes, ORD GHCNh original station-year Parquet for 2023/2024, all-carrier domestic T-100 for Jan 2023/Jul 2024, and P-5.2 for 2023 Q1/2024 Q3, with original ZIPs/readmes/definitions preserved. [Execution details](acquisition_execution.md) and [registry assets](source_registry.json) provide current paths, sizes, hashes and exact scope.

Equipment-related OPSNET delay rows remain unacquired; public view access redirects even in a normal session. FAA individual-flight/bulk access was not bypassed. All FAA/NOAA collection here is a bounded ORD access pilot, not national research coverage. Weather null/QC/time semantics and source-population comparability remain gaps. No records were cleaned, no estimates or causal labels were generated, and no commit or push was performed.

## BTS acquisition update — 21 December 2026

The earlier two-month inventory is historical. Ten Reporting Carrier On-Time Performance CSVs now cover November 2022–March 2023 and May–September 2024 (two separate blocks, not continuous history). Eight [BTS PREZIP](https://www.transtats.bts.gov/PREZIP/) ZIPs are retained under `data/raw/bts/ontime_YYYY_MM/` with extracted CSVs and source notes in `extracted/`. January 2023 and external July 2024 remain at their [original locations](data_coverage_audit.md). [Registry](source_registry.json) entries bts_ontime_YYYY_MM give exact paths and digests; see assets for archives. Derived Parquet and checksum receipts: `data/interim/bts/YYYY-MM.parquet` and `YYYY-MM.json`. Raw and derived data remain local. [Technical verification](data_quality.md#ten-month-bts-verification--21-december-2026) covers counts, storage, field availability and identifier changes. No other dataset scope was expanded.
