# Local data coverage audit · 20 December 2026

**Verified:** two separate months of flight outcomes, not a continuous history. **Partial:** supporting tables, one station, one facility, a few documents. **Blocked:** equipment-delay retrieval via the tested guest path. **Unconfirmed:** comparable incident coverage, independent episode count, restoration and recovery clocks, actual financial losses and operational capabilities.

## Which evidence controls?

The [README](../README.md) already labels its original absence list historical. The [initial checklist](data_acquisition.md) describes intended work, not receipts. Use [execution](acquisition_execution.md), [quality results](data_quality.md) and **all assets**, not just the last path in the [registry](source_registry.json). January and July have separate registry entries. July is still outside the repository; a clone will not contain either month. Do not move or fetch it again. ORD is a technical pilot, not nationwide coverage. A4A, GAO, OIG and ASRS documentation entries are not local report collections.

Rechecked SHA-256 against 18 registry assets (including four ZIPs and external July) and four derivative receipts. Counts and profiles below reuse the ten saved validation reports; no full validator rerun. Recounted segment/expense code coverage from CSV headers and records and advisory links from HTML. No joins tested. Relative paths start at the repository root. Source links are retrieval routes; S1 ZIPs are corresponding directory entries, not proof of original download provenance. Notice 027's route comes from the saved index. S2/S7 require form state and S4 requires POST.

| Source | Local period or document date | Rows × fields or document units | Bytes | Exact path |
|---|---|---:|---:|---|
| [S1](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1.zip) | 2023-01-01…31 | 538837 × 110 | 243337180 | `data/raw/bts/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2023_1/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2023_1.csv` |
| [S1](https://www.transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_7.zip) | 2024-07-01…31 | 634613 × 110 | 287485513 | `/Users/gayrathamraev/Downloads/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2024_7/On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_2024_7.csv` |
| [S2](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE) | 2023-01 | 34771 × 45 | 9643694 | `data/raw/bts/t100_2023_01/T_T100D_SEGMENT_ALL_CARRIER.csv` |
| [S2](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE) | 2024-07 | 38251 × 45 | 10589547 | `data/raw/bts/t100_2024_07/T_T100D_SEGMENT_ALL_CARRIER.csv` |
| [S7](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&gnoyr_VQ=FMK) | 2023 Q1 | 582 × 63 | 177462 | `data/raw/bts/p52_2023_01/T_F41SCHEDULE_P52.csv` |
| [S7](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&gnoyr_VQ=FMK) | 2024 Q3 | 594 × 63 | 174389 | `data/raw/bts/p52_2024_03/T_F41SCHEDULE_P52.csv` |
| [S3](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/2023/parquet/GHCNh_USW00094846_2023.parquet) | 2023-01-01…12-31 | 12912 × 329 | 1188782 | `data/raw/noaa/GHCNh_USW00094846_2023.parquet` |
| [S3](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/2024/parquet/GHCNh_USW00094846_2024.parquet) | 2024-01-01…12-31 | 13851 × 329 | 1243216 | `data/raw/noaa/GHCNh_USW00094846_2024.parquet` |
| [S4](https://www.aspm.faa.gov/opsnet/sys/opsnet-server-x.asp) | 2023-01-01…31 | 31 × 11 | 18944 | `data/raw/faa/OPSNET_operations_ORD_2023-01.html` |
| [S4](https://www.aspm.faa.gov/opsnet/sys/opsnet-server-x.asp) | 2024-07-01…31 | 31 × 11 | 18952 | `data/raw/faa/OPSNET_operations_ORD_2024-07.html` |
| [S5](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=01112023&advn=27) | 2023-01-11 | 1 notice | 9418 | `data/raw/faa/FAA_ATCSCC_2023-01-11_027.html` |
| [S5](https://www.fly.faa.gov/adv/adv_list?date=2023-01-11&whichAdvisories=ATCSCC&advisoryCategory=All&airflow=true&ctop=true&gStop=true&gDelay=true&route=true&other=true) | 2023-01-11 | 91 links | 33966 | `data/raw/faa/advisory_indexes/ATCSCC_2023-01-11_index.html` |
| [S5](https://www.fly.faa.gov/adv/adv_list?date=2024-07-19&whichAdvisories=ATCSCC&advisoryCategory=All&airflow=true&ctop=true&gStop=true&gDelay=true&route=true&other=true) | 2024-07-19 | 163 links | 53963 | `data/raw/faa/advisory_indexes/ATCSCC_2024-07-19_index.html` |
| [S5](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm) | 2024-08-08 | 1 filing | 29788 | `data/raw/sec/SEC_Delta_8K_2024-08-08.html` |

### Other files, not additional observations

- S2/S7: `data/raw/bts/` + each of `t100_2023_01`, `t100_2024_07`, `p52_2023_01`, `p52_2024_03` + each suffix `.zip`, `/Documentation.csv`, `/Term.csv`. ZIPs contain the corresponding table above plus metadata. January S1 has `readme.html` beside its CSV.
- S3: `data/interim/noaa/GHCNh_USW00094846_2023-01.parquet` (1,352 × 329) and `data/interim/noaa/GHCNh_USW00094846_2024-07.parquet` (1,118 × 329). Same station, all fields, 744 distinct source-clock hours each; not one record per hour.
- S4: `data/interim/faa/OPSNET_operations_ORD_2023-01.parquet` and `data/interim/faa/OPSNET_operations_ORD_2024-07.parquet` (each 31 × 11). Display strings, not the guest-hidden bulk export. Derivatives inherit parent sources, populations and release constraints.

## Fields, population and timing

Exact columns: [flight dictionary](data_dictionary.md), [per-file schema snapshots](acquired_schemas.json), and the saved reports under `logs/validation/` listed in [execution](acquisition_execution.md). Period pairs below follow table order. Distinct codes are not necessarily distinct companies or identical rosters. [Historical access and publication evidence](historical_acquisition_plan.md) is separate from retrieval dates.

| Source | Unit, geography and airline coverage | Available fields and technical boundary | Public timing |
|---|---|---|---|
| S1 | Reported US domestic flight leg; 15 reporting codes each; distinct origins/destinations 339/339 and 342/342 | Date, reporting DOT ID, tail, flight number, airports, scheduled/actual local clocks, delays, cancellation, diversion, distance. 109 named + trailing blank. All 31 dates and 21 required fields each; no malformed or exact duplicate rows reported. No technology-specific cause or booking field. | Retrospective monthly; not advance schedules |
| S2 | US/territory domestic nonstop segment by carrier, aircraft and class; US and foreign reporters. 146/144 UNIQUE_CARRIER codes; 839/958 origins, 855/949 destinations | PASSENGERS, SEATS, scheduled/performed departures, aircraft time, geography. Period, shape, missingness, duplicates and selected ranges checked; no individual passengers or daily inventory. | Monthly, lagged |
| S7 | Reporting entity, region and aircraft grouping per quarter; 41/42 UNIQUE_CARRIER codes; REGION A/D/I/L/P, also S in Q3 pilot. Not airport-specific | TOT_AIR_OP_EXPENSES, fuel, maintenance, hours, personnel and identifiers. Shape, period, nulls and duplicates checked; not incident or crew logs. Directory 03 means quarter 3. | Quarterly, lagged |
| S3 | Station report, Chicago O’Hare only; no airline | STATION, DATE, weather elements and element-specific measurement, quality, source and report codes. Station/date, missingness and duplicates profiled. Annual snow_depth nulls 12,775/12,912 and 13,656/13,851; wind_gust nulls 10,577 and 11,281. Verify units, sentinels and QC before use. | Daily updates, vintage unknown |
| S4 | ORD facility-day across users; no named airline | source_date, facility, itinerant_air_carrier, itinerant_air_taxi, itinerant_general_aviation, itinerant_military, itinerant_total, local_civil, local_military, local_total, total_operations. Dates, facility, duplicates and numeric syntax checked. | Final next month on 20th per FAA |
| S5 FAA | All-category ATCSCC day indexes, varying facilities/carriers; single DCC notice titled UAL mainline and subcarrier ground stop | Number, control element, date, brief title, send time; notice text and effective time. Counted links containing advn=, not events. HTML only, no incident validation. | Issue/send time, not onset |
| S5 SEC | One Delta issuer filing; corporate, no systematic airport scope | Form, registrant, dates, item narrative and company estimates. Saved HTML only; no financial reconciliation. | Filing dissemination, not event time |

## Reading the [55-row matrix](feature_availability_matrix.csv)

IDs and names follow the [inventory](feature_inventory.md). Each row gives one input route, not every alternative. Read raw fields together with join keys. S6 is the [OPM calendar](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/), not acquired. Category applies to the stated construct at pilot scope: verified means field/schema, derivable means inputs only, public means a source example not locally collected, partial means missing scope or components, restricted refers to direct internal records (not a confirmed refusal), unconfirmed means no adequate series established. A1–A3 are computable window summaries only **after** students supply an anchor and scope. C7/E5 are aliases. [P references](proxy_candidates.md) identify cautions, not validation; P2 has no verified direct candidate.

Flight key candidates: FlightDate, reporting DOT ID, Flight_Number_Reporting_Airline, Origin, Dest and CRSDepTime. Test uniqueness, code changes and operating versus marketing identities before linking. Do not attach a whole monthly segment count to each leg. Keep station report multiplicity, source clocks, daylight saving, overnight arrivals, release dates and revisions. [Validation checklist](model_validation_checklist.md) and [outcome notes](modeling_options.md) distinguish completed flights, truncated follow-up and future information. No fitted results or incident labels.
