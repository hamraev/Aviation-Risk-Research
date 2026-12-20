# Collection guide

## Preserved collection guidance

The original README recorded the following instructions and observations. The full original notes remain in [the data inventory](data_inventory.md). Any earlier, separate download instructions are not present in the available repository or conversation and have not been reconstructed as though they were supplied.

- BTS: verify that January 2023 and July 2024 monthly downloads have completed before moving or inspecting them. January 2023 is present locally; July 2024 availability has not been rechecked.
- Inspect both BTS files and reporting coverage before modeling. Validate missingness and actual values; the earlier Quick Look attempt did not finish loading.
- FAA OPSNET: check export access, definitions, coverage and whether cause fields identify a specific technology failure.
- NOAA: check weather access and station-to-airport matching; the earlier notes reported a cloud-migration warning and a 404 from the Launch Data Access link. No NOAA dataset is present here.

## Repository workflow

1. Record the source URL, retrieval date, requested period and selection options in [the inventory](data_inventory.md). Distinguish a started download from a completed local file.
2. Store completed source files unchanged under data/raw/bts/, data/raw/faa/, data/raw/noaa/ or data/raw/sec/. Retain supplied readmes and codebooks alongside the data.
3. Record filename, size and, when available, a checksum. Do not overwrite an earlier source snapshot silently.
4. Document actual schema and source-defined units in [the dictionary](data_dictionary.md). Verify code mappings and date/time conventions before interpretation.
5. Run and record checks in [data quality](data_quality.md) before producing derived data in data/interim/ or data/processed/.
6. Keep CSV data local and excluded from version control. There is no automated downloader yet.

Source links and the original download observations are maintained in the inventory; this reorganization did not recheck live websites or resume downloads.

## Current technical workflow — 19 December 2026

Earlier statements above describe the initial scaffold. A validator and environment are now available; no live datasets were downloaded in this setup. Existing sources must not be replaced, moved or redownloaded merely to follow this guide.

### Before acquiring anything

1. Inspect [the inventory](data_inventory.md) and [source registry](source_registry.json); check nested raw folders and temporary browser-download files. A started download is not a completed dataset.
2. If a valid local file exists, validate it in place. Record SHA-256 before/after use; do not download it again. Do not infer retrieval dates from file mtime.
3. Students select the source, dates, geography, carrier universe, variables and document scope. Record all selections and any access restrictions. Do not invent direct URLs, bypass logins or assume permission for nonpublic reports.
4. Save a new approved download to a new temporary filename. Check HTTP success, file format (not an HTML error page), completion and archive integrity if applicable. Do not overwrite raw files or extract an archive over an existing directory.
5. Record successful acquisition separately from documentation verification. Retain supplied metadata and update actual file size, checksum and dates. Failed attempts remain failed/blocked; do not label them downloaded.

### Manual source procedures

- **BTS on-time:** open [TranStats](https://www.transtats.bts.gov/) and select Reporting Carrier On-Time Performance (1987-present), not a different marketing-carrier table. For July 2024, first determine whether the earlier browser download completed outside this repository. If a new download is necessary, select the student-approved month/fields or official monthly pre-zipped option, save under a new filename and retain its readme. Validate the completed CSV with expected month 2024-07.
- **BTS T-100 / P-5.2:** use the official pages linked in the registry. Confirm domestic segment carrier scope and P-5.2 table identity. Record period, selected columns and units. Export manually where a stable direct URL has not been confirmed. No guessed table-ID download commands are supplied.
- **FAA OPSNET:** use the official portal and manual linked in [registry notes](source_registry_notes.md). Select Delays or Airport Operations and explicitly record facilities, dates, report type, filters and units before export. Public aggregate access is not permission for nonpublic individual-flight reports; stop and record access limits if authorization is needed.
- **FAA ATCSCC:** retain the saved advisory. Verify an actual historical archive endpoint before collecting additional notices. The former root currently redirects to a JavaScript NAS status app; do not assume it provides bulk history. Students decide how to reconcile replacement notices and incidents.
- **NOAA GHCNh:** begin with the official product page linked in the registry, follow its current station search/bulk links and record station IDs, years and product version. Check current migration notices and actual endpoint access. Student-approved station selection/matching is required; no weather files have been acquired.
- **SEC:** use EDGAR to locate a student-selected company, filing date/type and accession number. Keep source HTML and record the exact filing URL. The existing Delta filing must not be downloaded again. Respect SEC access requirements for any future automated retrieval.
- **A4A:** follow the benchmark page in the registry and record vintage, units and stated scope for any student-approved saved table. Do not apply a cost benchmark to flight outcomes automatically.
- **GAO / DOT OIG:** students select reports independently from the official candidate pages, save originals under a clearly named additional provider folder if needed, and record report IDs, publication dates and URLs. No report summaries or competition conclusions are generated by this setup.
- **NASA ASRS:** consult the official database and request instructions. Record actual search dates, filters, export limits and format only after observing them. Do not treat voluntary reports as a complete incident register or classify incidents using AI.

### Download command template (not executed)

A stable direct-file endpoint has not been confirmed for most candidates. The following is an explicit template, not a working dataset-specific command; replace both placeholders only after student verification. Use a brand-new path, retain incomplete downloads and never rename over an existing file.

```sh
# Examples of values must come from observed official download links, not guessed URLs.
# curl --fail --location --retry 2 --output 'NEW_PATH.part' 'CONFIRMED_DIRECT_URL'
```

The command is intentionally commented to prevent accidental placeholder downloads. A download must be independently checked before it is treated as valid. No download command was run against research datasets in this task.

### Reproduce local checks

```sh
source .venv/bin/activate
python -m pip check
python -m pytest -q
python scripts/utilities/check_source_registry.py
python scripts/utilities/inventory_repository.py --output logs/setup/new-inspection.json
python scripts/utilities/inventory_repository.py --verify logs/setup/inspection_before.json
python -m scripts.validation.validate_bts \
  'data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_1.csv' \
  --expected-month 2023-01
```

Technical outputs are JSON and JSONL under ignored logs/. The full registry and dictionary JSON live under docs/ so they can be reviewed without committing datasets. A fresh report/inventory filename is required for each rerun. Optional derived Parquet belongs under data/interim/ or data/processed/, with transformation provenance; no Parquet was produced here.


## Pilot downloads and checks

Start with the [data acquisition checklist](data_acquisition.md) for source links, July validation, FAA exports, optional datasets and proxy checks.
