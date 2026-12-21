# Aviation data acquisition checklist

19 December 2026 · Internal collection notes for the student team · [Registry](source_registry.json) · [Collection guide](collection_guide.md) · [Validation results](data_quality.md)

**First task** — find the July 2024 BTS file locally and validate it. Then test FAA access before collecting more years. This checklist assumes a U.S. pilot covering January 2023 and July 2024. These are two different types of disruption. The final research question determines the full data requirements.

The registry records January as quality checked, July as download started, and one FAA advisory and one SEC filing as saved. Verify local files before downloading. Links below are collection leads. A published field dictionary does not guarantee access to every export. No new data was downloaded for this guide.

## 1 · First local session (about 60–90 minutes)

### Flight outcomes — both months

- [ ] Check the repository and Downloads folder for extracts, ZIPs and incomplete browser downloads. Reuse completed files. Preserve the original archive and supplied readme. Keep data and logs out of Git.
- [ ] If missing, use the official [BTS archive](https://www.transtats.bts.gov/PREZIP/) or [January 2023 ZIP](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1.zip) and [July 2024 ZIP](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_7.zip). Choose Reporting Carrier On-Time Performance consistently. Mixing marketing and operating views can count the same flight twice.
- [ ] Extract July into its own folder in `data/raw/bts/` without overwriting existing files. From the repository root on macOS, with the project environment installed, run the following. Replace the last path with the actual CSV found by the search.

```bash
source .venv/bin/activate
find data "$HOME/Downloads" -type f \( -iname '*2024_7*' -o -iname '*2024_07*' \) -print
python -m scripts.validation.validate_bts 'data/raw/bts/REPLACE_WITH_ACTUAL_PATH.csv' --expected-month 2024-07
```

- [ ] Inspect the new report under `logs/validation/`. Check all 31 dates, malformed rows, duplicates, field names and blanks conditional on cancellation or diversion. Exit 1 means review findings, 2 means blocked. Preserve original values. Compare with the [BTS dictionary](https://transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ) and [cause definitions](https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations). Check reporting carrier, date, flight number, origin, destination and scheduled departure before treating a combination as unique.

### FAA equipment delays and exposure — test a small export

- [ ] Open [OPSNET](https://www.aspm.faa.gov/opsnet/sys/main.asp) and the [manual](https://aspmhelp.faa.gov/index/OPSNET_Manual.html). Try Delays → Summary Data Download for one facility, e.g. ORD, for January 2023. Repeat for July 2024 if successful. This is an access test. One airport cannot establish nationwide coverage.
- [ ] Save the original spreadsheet under `data/raw/faa/`. Compare [summary fields](https://aspmhelp.faa.gov/index/OPSNET_Delays__Summary_Data_Download.html) LOCID, YYYYMMDD, EQUIP, WX, VOL, RW, OTHER, GS_DEL and GS_MIN. Check whether absent days mean zero or missing. Record whether the report attributes delays to a causal facility or the location experiencing them.
- [ ] Try [Delay by Cause](https://www.aspm.faa.gov/aspmhelp/index/OPSNET_Delays__Delay_By_Cause_Report.html) for equipment-specific counts and minutes. Do not multiply EQUIP by the all-cause average or assign all ground-stop minutes to equipment. If [detail](https://aspmhelp.faa.gov/index/OPSNET_Delays__Detail_Data_Download.html) is available, inspect CAUSAL_FACTOR, CAUSE, DELAYS and times. DELAY_ID identifies a delay record. Multiple records may share one failure. Record access limits if blocked.
- [ ] Export [Airport Operations](https://aspmhelp.faa.gov/index/Airport_Operations__Data_Download_Dictionary.html) for the same dates and locations. Confirm compatible flight populations before computing any rate. FAA movement counts can include arrivals and departures. BTS scheduled departures are a separate exposure measure.

### Independent evidence for each event

- [ ] In the [FAA advisory archive](https://www.fly.faa.gov/adv/advAdvisoryForm), check 11 January 2023 notices 025 and 027 against the saved HTML and [FAA statement](https://www.faa.gov/newsroom/faa-notam-statement). Record replacements, updates and ending notices under a common event only when the evidence supports it.
- [ ] For 19 July 2024, compare the saved [Delta 8-K](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm) with the [subsequent disclosure](https://www.sec.gov/Archives/edgar/data/27904/000002790425000020/dal-20250930.htm). Store successive estimates separately. Keep the technical outage and operational recovery periods distinct.
- [ ] Read [GAO-19-514](https://www.gao.gov/assets/gao-19-514.pdf), especially Figure 2 and Appendix I, for historical airline IT incident discovery and reporting limitations. FAA equipment delays may miss airline-side failures. Search independently of cancellation spikes so quieter events can enter the register.

## 2 · Additional files by question

| Need | Download or inspect | Save and verify |
|---|---|---|
| Weather and comparison days | [NOAA GHCNh](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly), station list and bulk PSV or Parquet | Under `data/raw/noaa/`, collect matching airport stations for event and comparison dates. Verify station history, UTC offset, visibility, wind, precipitation, quality flags and missing hours. Record weather away from the airport as an unmeasured limitation. |
| Passenger exposure | [BTS T-100 Domestic Segment](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE) | Under `data/raw/bts/`, get matching months, operating carrier, directed route, service class, aircraft type, passengers, seats and departures performed. Monthly passengers per operated flight can approximate exposure. Cancelled-flight bookings remain unknown. Avoid duplicating rows across aircraft types. |
| Airline financial exposure | [BTS Form 41 P-5.2](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&V0s1_b0yB=D&gnoyr_VQ=FMK), [A4A cost benchmark](https://www.airlines.org/dataset/u-s-passenger-carrier-delay-costs/), [SEC search](https://www.sec.gov/search-filings) | Use matching quarters and currencies. Record cost year, units and applicable flight phase. Average block-minute cost cannot establish incremental gate delay expense. Separate revenue effects, extra expenses and avoided costs. Check [2016 Delta disclosure](https://www.sec.gov/Archives/edgar/data/27904/000002790416000029/dal930201610q.htm) for another historical lead. |
| Passenger time | [FAA travel time guidance](https://www.faa.gov/regulations_policies/policy_guidance/benefit_cost/econ-value-section-1-tx-time.pdf) | Preserve the valuation year and traveler category. Keep passenger time and airline accounting losses separate. |
| Backup activation and effectiveness | [FAA statements](https://www.faa.gov/newsroom/statements/general-statements), [GAO-26-107992](https://files.gao.gov/reports/GAO-26-107992/index.html), [DOT OIG](https://www.oig.dot.gov/library-item/46181) | Check February and March 2025 NOTAM records individually before adding BTS months. Record disagreements, outage duration, backup activation and traffic conditions. A before/after difference alone cannot establish effectiveness. |
| Mitigation cost | [USAspending](https://www.usaspending.gov/), [FAA program funding](https://modernskies.faa.gov/) | Match the intervention scope and year. Separate planning, implementation and recurring costs. If only broad program totals exist, document the gap and consider a break-even question. |
| Insurance or vendor risk | [NAIC market report](https://content.naic.org/resource-center/2026-report-cybersecurity-insurance-market), [SEC filings](https://www.sec.gov/search-filings), [NASA ASRS limitations](https://asrs.arc.nasa.gov/search/dbol/aboutdata.html) | Optional context. Require actual coverage and payment evidence for paid claims, and vendor exposure denominators for failure rates. Voluntary reports cannot establish prevalence. Mark unverified provider and claims fields unknown. |

## 3 · How to decide if a proxy is usable

No candidate below has a verified high correlation in this project. First decide what the proxy must measure.

| Target | Candidate | Student verification |
|---|---|---|
| FAA equipment disruption day | Facility-day with EQUIP above zero | Compare against independently documented FAA incidents and reviewed comparison days. Check both false alarms and missed events. Keep unverified days unlabeled. |
| Operational disruption severity | Cancellation share, delay minutes, affected routes, time to return to typical operations | Check comparable days, scheduled flight counts, storms, holidays and reporting changes. These outcomes alone cannot identify a cause. |
| Financial severity | Separately estimated delay and cancellation costs | Compare with comparable disclosures on events excluded from calibration. Check absolute error, direction of bias and sensitivity to unusually large events. |
| Vendor dependence, claims, redundancy benefits | No validated substitute identified | Shared disruption timing cannot identify a supplier. Legal demands cannot establish payments. Keep assumptions explicitly hypothetical. |

For continuous measures, check agreement as well as correlation. A proxy twice the actual value can correlate perfectly and still produce a 100% overestimate. Keep all flights from the same outage together when testing on unseen events. Two selected events cannot validate a national frequency estimate. If evidence is thin, narrow the claim to the observable outcome.

## 4 · Completion checks before expanding

- [ ] For each source save original file, public URL, retrieval time, filters, scope, units, checksum and validation outcome. Follow [registry conventions](source_registry_notes.md). Record blocked access separately. Do not move existing evidence or commit raw downloads.
- [ ] Keep student-maintained event, source and event-source link records in `data/manual/`. Track source locators, attribution certainty, time zones, UTC conversions, affected entities and conflicting evidence. Preserve unknowns. Check carrier and airport crosswalks, midnight rollover, unmatched keys and row counts before and after joins.
- [ ] Confirm a comparable non-event period for each pilot and collect the same variables for it. Expand dates only after the team defines the required coverage. For annual frequency, retain continuous observation periods, including quiet days, and a consistent event finding procedure.
- [ ] Students should explain one flight, one facility-day and one independent outage in their own words. Record AI assistance in the [usage log](ai_usage_log.md). This document is for acquisition planning only.


## Acquisition execution update — July BTS

Located the completed July file in Downloads; no redownload or relocation was performed. Validation status: quality_checked. Accepted records: 634613; columns: 110. The registry now records the actual external path and checksum; the earlier absence statements describe the initial repository-only search. Technical report: logs/validation/bts-2024-07-acquisition/report.json.

- Acquisition evidence 2026-12-20T01:38:31.530503+00:00: `noaa_ghcn_hourly` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/noaa/GHCNh_USW00094846_2023.parquet`; 1188782 bytes; `sha256:6f7f40dd5eb88588c5219f659a41f5ac1181551761aea2c97aab7ed1c0534ddd`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:38:42.295168+00:00: `noaa_ghcn_hourly` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/noaa/GHCNh_USW00094846_2024.parquet`; 1243216 bytes; `sha256:16312c595a0c78e042b479f72d8673d0eccd70bb74f6e3bcdd119235439743da`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:38:42.901299+00:00: `faa_atcscc_advisories` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/faa/advisory_indexes/ATCSCC_2023-01-11_index.html`; 33966 bytes; `sha256:089a9fb0e73bb3ea419f077f7fc4e03d11b6a8eb86d4a9d7b173e4aac4022124`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:38:43.382839+00:00: `faa_atcscc_advisories` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/faa/advisory_indexes/ATCSCC_2024-07-19_index.html`; 53963 bytes; `sha256:487299e3ee1c1cd75b86c420aa7d9e09f8ddbae52c3c391672f8be5cc2938d04`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:41:20.494979+00:00: `faa_opsnet_airport_operations` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/faa/OPSNET_operations_ORD_2023-01.html`; 18944 bytes; `sha256:928cd01c4001b29cebd023bec9b7e22e403f3d20ee9e681e959c79561a0eba26`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:42:34.899760+00:00: `bts_t100_domestic_segment` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/t100_2023_01.zip`; 1247290 bytes; `sha256:a4697133920ef9e0bf9e19d26884f91493e97d433d0709da5b9e294ff9db2e52`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:42:39.756360+00:00: `bts_form41_p52` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/p52_2023_01.zip`; 44072 bytes; `sha256:c7e7dad72789c932d6f629975ac0be505d3b1b0dc3d5854a0258c3401eaa371a`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:42:49.576799+00:00: `bts_t100_domestic_segment` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/t100_2024_07.zip`; 1363367 bytes; `sha256:a60af83cf617c7653a69051c515df5cad8c38e1128fb433594a8e7be9abd8dc6`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:42:53.919025+00:00: `bts_form41_p52` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/p52_2024_03.zip`; 42730 bytes; `sha256:2dcddc0b35af91e522334967567be880cfb04cf65455eb8dec7941b5aaebbf62`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:47:12.263215+00:00: `faa_opsnet_airport_operations` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/faa/OPSNET_operations_ORD_2024-07.html`; 18952 bytes; `sha256:e54325270f982dffe3e48a7852be1deb240c4e1e68518e03d8ca6191a7e748f1`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.696222+00:00: `bts_t100_domestic_segment` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/t100_2023_01/T_T100D_SEGMENT_ALL_CARRIER.csv`; 9643694 bytes; `sha256:9bd54e6b7c4f1e3049667c252a4631ed568073185577511cd8ddf1260df83395`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.705647+00:00: `bts_t100_domestic_segment` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/t100_2024_07/T_T100D_SEGMENT_ALL_CARRIER.csv`; 10589547 bytes; `sha256:232a0803efb7a3524de5d8fd0e2ba62a5ca2c5b1c5e4c3cacab1d847a5393843`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.706993+00:00: `bts_form41_p52` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/p52_2023_01/T_F41SCHEDULE_P52.csv`; 177462 bytes; `sha256:730abf55412c3d5ab67cf211b79cf384b10cd78a5ecc52ae602de0aad642ed42`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.708237+00:00: `bts_form41_p52` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/p52_2024_03/T_F41SCHEDULE_P52.csv`; 174389 bytes; `sha256:3382feefccd32adb05c2bd0e6a0c1e012d0f03bd6b507bc8690711ba91860281`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.710714+00:00: `noaa_ghcn_hourly` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/noaa/GHCNh_USW00094846_2023.parquet`; 1188782 bytes; `sha256:6f7f40dd5eb88588c5219f659a41f5ac1181551761aea2c97aab7ed1c0534ddd`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.713396+00:00: `noaa_ghcn_hourly` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/noaa/GHCNh_USW00094846_2024.parquet`; 1243216 bytes; `sha256:16312c595a0c78e042b479f72d8673d0eccd70bb74f6e3bcdd119235439743da`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.714775+00:00: `faa_opsnet_airport_operations` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/faa/OPSNET_operations_ORD_2023-01.html`; 18944 bytes; `sha256:928cd01c4001b29cebd023bec9b7e22e403f3d20ee9e681e959c79561a0eba26`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-20T01:50:48.715682+00:00: `faa_opsnet_airport_operations` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/faa/OPSNET_operations_ORD_2024-07.html`; 18952 bytes; `sha256:e54325270f982dffe3e48a7852be1deb240c4e1e68518e03d8ca6191a7e748f1`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

## Current priority outcomes and engineering review

The original checklist and research notes above remain intact. Its earlier “download started”, missing-file and no-acquisition descriptions are historical. The [execution and review record](acquisition_execution.md) is the current technical handoff:

| Priority | Current outcome |
| --- | --- |
| July BTS | Completed file reused from Downloads and validated: 634613 rows, 110 columns, all 31 dates; original path/bytes retained |
| OPSNET equipment delays | Blocked: public Delays view redirects to FAA portal, including after normal public-session initialization. No equipment rows acquired; exact manual steps provided in the execution record |
| OPSNET airport operations | ORD public standard reports acquired and checked for both months, 31 facility-day rows / 11 displayed columns each; not authenticated bulk downloads |
| Historical advisories | Both date queries return populated indexes; original saved advisory 027 not redownloaded; no notice-to-incident classification |
| NOAA hourly | Official ORD GHCNh station USW00094846 annual 2023/2024 files acquired; target-month subsets and technical profiles saved; variable/QC/time semantics remain unverified |
| T-100 / Form 41 | Both target months / corresponding quarters acquired, with original archives, CSVs, metadata and period/schema checks |

The prior proxy/methodology discussion is preserved student-facing context, not analysis performed or endorsed by this coding assistant. No proxy validation, financial estimation, causal inference or modeling was done. The ORD pilot is an engineering access scope, not a student-approved research sample. See [current source schema metadata](acquired_schemas.json), [quality results](data_quality.md) and [AI history](ai_usage_log.md). Raw data and technical logs remain excluded from Git; no commit or push was made.

- Acquisition evidence 2026-12-21T13:59:28.339493+00:00: `bts_ontime_2022_11` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2022_11/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2022_11.zip`; 27124951 bytes; `sha256:3a4343f5a2e59d000a9e69bda1888fbc0be6ab18d48076d20b44fb15b1895499`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T13:59:42.884557+00:00: `bts_ontime_2022_11` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2022_11/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2022_11.csv`; 247107799 bytes; `sha256:b5ebc71fa64e16022823856d1bda24cb4f3e31ce88e3f6dfbe11bf4905211ae0`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:06:19.409327+00:00: `bts_ontime_2022_12` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2022_12/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2022_12.zip`; 27855593 bytes; `sha256:93ef0f6ede001547b748ca3b20cabc26d7360d728fa73c32242a385a80688bd1`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:06:34.601233+00:00: `bts_ontime_2022_12` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2022_12/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2022_12.csv`; 251230458 bytes; `sha256:60c4f98005cfcf1704e11690e1d60be8eb3e849bfc6cbe2831c7cd797b939e9b`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:07:26.497498+00:00: `bts_ontime_2023_02` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2023_02/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_2.zip`; 24730977 bytes; `sha256:bfa6eb7bebb53f10603110aa11bdebf00a89f51d870b331f6565181bb943ddbf`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:07:38.694341+00:00: `bts_ontime_2023_02` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2023_02/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_2.csv`; 226716225 bytes; `sha256:48ead52dc88e7e0226a510221c7b1671d311b766db2888c42fa73eda4f5ea022`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:08:01.746293+00:00: `bts_ontime_2023_03` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2023_03/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_3.zip`; 28954576 bytes; `sha256:1a61dce7c50e5c4f074ebff69a833840f4c6be4e71d4a4707be540ace9e6d58b`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:08:17.685623+00:00: `bts_ontime_2023_03` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2023_03/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_3.csv`; 262501619 bytes; `sha256:d35d8ad820ac77f18799cf3d00944fa8114bded549a4a85db7c40b0777e441bd`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:09:19.946050+00:00: `bts_ontime_2024_05` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_05/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_5.zip`; 31139902 bytes; `sha256:03e4ae26c2d1247de02d0b9a4d87160f8021718abf475a1421de9c45b7d68b04`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:09:36.575957+00:00: `bts_ontime_2024_05` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_05/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_5.csv`; 276385363 bytes; `sha256:c3d4c4287efba23bb9332aa5b2b803d59e5fda2a3983623584970f130055c277`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:11:06.728308+00:00: `bts_ontime_2024_06` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_06/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_6.zip`; 31226761 bytes; `sha256:4f329439fd6892aaf89b32908191b2a007e70f775e2551181a22e704ef28a0ab`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:11:23.064293+00:00: `bts_ontime_2024_06` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_06/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_6.csv`; 276835835 bytes; `sha256:a96a696f4e1972a9f239ae6bf665a0af4169d6447ccdc452430c9cbf6ac406d7`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:12:32.115396+00:00: `bts_ontime_2024_08` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_08/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_8.zip`; 30854511 bytes; `sha256:58d651379af90cc44635657e95fe098567ff954046aec21d6d2cd18424a317f9`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:12:49.764416+00:00: `bts_ontime_2024_08` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_08/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_8.csv`; 279954110 bytes; `sha256:a154c46b18d8dad0be6bbc30d9d01c840de697650b909e563475fc3a8d622d44`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:14:17.085559+00:00: `bts_ontime_2024_09` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_09/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_9.zip`; 28433978 bytes; `sha256:c0df7503b0050ca46099dab1edfffa33464a0a1031ad712c542af6a4ecece24c`; status `downloaded`. Reused existing file: False. Per-file metadata is retained in the registry.

- Acquisition evidence 2026-12-21T14:14:32.020213+00:00: `bts_ontime_2024_09` — `/Users/gayrathamraev/Documents/Aviation Risk Research/data/raw/bts/ontime_2024_09/extracted/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_9.csv`; 262990818 bytes; `sha256:2777b29a7d63ca0664006f647068f40cc0dda2b7c8a44b4415aa9ce44109da07`; status `quality_checked`. Reused existing file: False. Per-file metadata is retained in the registry.
