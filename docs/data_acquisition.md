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
