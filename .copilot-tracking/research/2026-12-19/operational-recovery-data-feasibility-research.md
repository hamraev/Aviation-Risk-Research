<!-- markdownlint-disable-file -->
# Task Research: Operational recovery data feasibility

| Field | Value |
| --- | --- |
| Date | 2026-12-19; user environment date, America/Chicago |
| Researcher | OpenAI Codex, rpi-research; no helpers |
| Output mode | research-only; no implementation or methodology handoff |

## Executive Summary

- **Bottom line:** the existing files establish a small technical pilot for flight outcomes and supporting context. They do **not** yet establish an end-to-end 2015–2026 dataset pairing independently documented technology disruption, operational recovery duration and comparable economic consequences.
- **Why this matters:** additional bulk outcomes cannot supply missing narrative timestamps or incident-specific financial definitions. Public source review is the immediate feasibility constraint, not storage or new infrastructure.
- **Status:** technical source-feasibility assessment completed. Individual-record completeness, interpretation and final research feasibility remain for student verification. No incident records, classifications, models, causal results or submission material were created.
- **Confidence:** high for local file/schema existence, prior validation evidence and verified source locations; limited for completeness across all disruptions, exact restoration/recovery endpoints and mitigation-specific costs.
- **Change boundary:** only this new dated research artifact was written. Existing project files, raw sources, source registry and AI log were not modified. No datasets were redownloaded, no bulk data acquired, no implementation/tests run, and no commits/pushes performed.

## What You May Not Know

- A populated advisory archive is not an airline IT-outage register. Replacements and notices can describe one episode, while an airline outage may produce no relevant public notice.
- An outage's technical repair, ending a ground stop, restoring a flight schedule, and resolving passenger/backlog impacts are different timestamps. No uniform operational-recovery-duration field was verified.
- Public financial disclosures sometimes contain company estimates, but those are not interchangeable with airline operating expenses, passenger welfare losses, insurance payments or adjudicated recovery.
- Full-year 2026 operational coverage is not yet established: the current DOT parent page links a December 2026 publication covering October observations. A separate yearly index was stale.

## Findings

### F1 — A technically profiled pilot exists, not a 12-year incident panel

**VERIFIED — evidence-backed finding; Q1, Q4; C1–C4.** Live file/header inspection supports the prior profiles below. Counts are read from existing technical reports, not newly calculated competition results. Technical checks are not evidence of research fitness.

| Local material | Verified available coverage | Prior technical evidence | Important boundary |
| --- | --- | --- | --- |
| BTS reporting-carrier CSVs | January 2023; July 2024 | 538837 / 634613 rows; 110 columns each; all 31 expected dates; prior malformed/duplicate/domain checks passed | July remains in Downloads, outside the repository. Not all flights/airlines or an incident-labelled table |
| T-100 Domestic Segment, All Carriers | Same two months | 34771 / 38251 rows; 45 fields; period/schema checks | Monthly carrier/route/aircraft/service-class aggregates |
| Form 41 P-5.2 | 2023 Q1; 2024 Q3 | 582 / 594 rows; 63 fields; period/schema checks | Quarterly aircraft operating-expense context |
| ORD GHCNh | Annual 2023 and 2024; corresponding target-month subsets | 12912 / 13851 annual rows; 329 native fields; retained QC/source flags | One station only; source-clock hourly presence does not establish variable validity or timezone conversion |
| ORD public airport operations | Both target months | Two 31-row, 11-column standard reports | Facility-day movements, not airline completion or BTS scheduled-departure exposure |
| FAA and SEC documents | Two dated advisory indexes, original advisory 027; one Delta disclosure | Downloaded and inventoried, not semantically validated as an incident corpus | No full archive or financial-loss dataset |

Original-schema evidence: docs/data_dictionary.md and docs/acquired_schemas.json; local BTS readme/Documentation.csv/Term.csv; existing logs/validation reports. CSV headers and NOAA Parquet metadata were inspected live. Checksums/full data scans and prior tests were not rerun in this research-only pass.

### F2 — Public source locations exist, but coverage and granularity differ

**VERIFIED — evidence-backed finding for locations/metadata, not incident completeness; Q2, Q3; W1–W17.** The table is a source-discovery catalogue, not the student's incident dataset. Dates are source coverage/publication metadata; no incident rows or monetary effects were extracted.

| Source location | Available dates/coverage evidence | Access and formats | Local status and limits |
| --- | --- | --- | --- |
| [GAO-19-514 landing page](https://www.gao.gov/products/gao-19-514); [full report](https://www.gao.gov/assets/gao-19-514.pdf) | Published 2019; main review 2015–2017, with a limited supplement through January 2019 | Public HTML index, PDF and accessible text | Not locally acquired. Useful source references; expressly not a comprehensive census or a standardized recovery/cost table. Students must independently review/verify source records |
| [FAA advisory form](https://www.fly.faa.gov/adv/advAdvisoryForm) | Local positive retrieval for 2023-01-11 and 2024-07-19 | Public date/category query; HTML indexes and notices | Two indexes plus one original notice. Complete 2015–2026 retention and coverage of airline-side failures remain UNVERIFIED |
| [BTS reporting-carrier archive](https://www.transtats.bts.gov/PREZIP/) | Directory entries include 2015 and 2026 reporting-carrier months; table series predates 2015 | Public ZIP/CSV, field definitions and readmes | Two months local; no new download. Release lag and changing carrier/reporting scope matter |
| [DOT consumer report archive](https://www.transportation.gov/airconsumer/air-travel-consumer-report-archive); [current parent](https://www.transportation.gov/individuals/aviation-consumer-protection/air-travel-consumer-reports) | Archive lists 2015–2026; current parent links December 2026 report for October data | Public HTML indexes and linked reports/tables | Not local. Monthly/quarterly summaries and complaints are not event-level attribution or a full incident register |
| [SEC EDGAR search](https://www.sec.gov/search-filings); [2016-quarter disclosure example](https://www.sec.gov/Archives/edgar/data/27904/000002790416000029/dal930201610q.htm); [existing 2024 disclosure](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm) | Company/form/date search; verified examples in 2016 and 2024, not every year/incident | Public HTML filings; linked filing/XBRL APIs for applicable structured financials | One 2024 HTML local. Narrative, selective disclosure; parent company and geographic scope may differ from BTS operating carrier |
| [Delta official quarterly results](https://ir.delta.com/news/news-details/2024/Delta-Air-Lines-Announces-September-Quarter-2024-Financial-Results/default.aspx); [Southwest official action-plan release](https://investors.southwest.com/news-events/press-releases/detail/172/southwest-airlines-plans-to-boost-operational-resiliency-to-enhance-support-for-employees-and-customers) | Verified 2024 financial release and 2023 intervention publication | Public HTML, linked financial documents; manual issuer archive search | Not local. Publication time, predicted milestones and observed milestones must be distinguished. Planned aggregate spending is not intervention-specific actual cost |
| [NOAA GHCNh](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) | Station-specific historical periods; local 2023/2024 files only | Public station lists, documentation, year/station PSV or Parquet | ORD files local; other stations/years, source QC/time conventions and migration-affected routes need verification |
| [T-100 fields/export](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE); [P-5.2 table metadata](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&V0s1_b0yB=D&gnoyr_VQ=FMK) | Long-running tables; P-5.2 metadata states quarterly coverage beginning in 1990. Actual local coverage remains the two months / quarters above | Public form exports; original CSV, documentation and terms in ZIPs | Already acquired. Not flight-specific passenger counts or incident-specific incremental expense |
| [Mendeley Airline Schedule Disruption Scenarios](https://data.mendeley.com/datasets/g5d94jsbdh/1) | Public version-1 metadata, published 2021-09-06; DOI 10.17632/g5d94jsbdh.1 | Repository metadata and download UI; file listing/formats not exposed in the inspected text | NOT a verified substitute: U.S. technology-incident dates, recovery/cost labels and historical coverage remain UNVERIFIED. No files downloaded |
| [FlightAware commercial API](https://www.flightaware.com/commercial/aeroapi/); [official historical-access release](https://blog.flightaware.com/new-flightaware-aeroapi-release-more-ways-to-access-historical-data) | Publisher describes historical flight data back to January 2011 | Paid-tier API/usage-based queries; licensing and endpoint terms apply | No subscription, key or data acquired. Exact student-scope coverage/cost UNVERIFIED; flight-status data still do not establish technology causation or customer bookings |

Category discovery: GAO and issuer source families provide leads relating to reservation/check-in, crew/flight planning, data-centre/power, third-party software and telecommunications systems. Their presence in a document does not establish a complete set of events in any category. No records were classified into those categories here. No public academic repository was verified as a complete U.S. 2015–2026 technology-disruption/recovery/cost corpus in this bounded search; this is not a claim that none can exist.

### F3 — Availability matrix for the 14 requested variable groups

**VERIFIED fields; UNVERIFIED construct equivalence — partially supported claim; Q3; C2–C4, W2, W5–W17.** Observed raw fields, source-authored statements/estimates, derived proxies and hypothetical scenario assumptions are different evidence types. Alternatives below are locations to investigate, not evidence that the desired data are available in usable form.

| Requested information | Original source and available fields | Historical coverage | Granularity | Accessibility | Existing local availability | Limitation / evidence type | Potential alternative |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Incident date/time | FAA notice timestamps; issuer statements/filing report and publication dates | Individual documents across requested period; complete corpus unverified | Notice or statement | Public documents, manual review | Selected FAA/SEC documents only | Notice/publication time is not necessarily incident start; timezone may be unstated. Source-authored timestamp, not automatically a uniform measurement | Issuer operational announcements; authorized operator incident logs |
| 2. Affected airline | Issuer identity/CIK; BTS Reporting_Airline and DOT_ID_Reporting_Airline; stated control element in notices | Document-specific; BTS reporting populations change | Company, operating carrier or notice | Public | Carrier fields in both months; selected documents | Marketing brand, operator, regional affiliate and financial parent can differ. Affected airline still needs an authoritative attribution statement | Historical BTS carrier lookups; issuer subsidiary disclosures |
| 3. Technology disruption duration | Explicit start/restoration statements if supplied | Incident-specific, no consistent series verified | Service/system timeline | Often manual and incomplete; proprietary logs may be restricted | No standardized duration field verified | Ground-stop duration is not IT repair time. Derivation from separate statements requires student review | Official airline/vendor post-incident statements; authorized logs |
| 4. Operational recovery duration | Explicit issuer recovery milestone; BTS outcome fields provide subsequent operational observations | Existing flight months only; narrative coverage selective | Network/airline timeline versus individual flights | Public statements and BTS; endpoint definition not standardized | Flight outcomes available; no verified recovery-duration label | Restoration, schedule normalization and passenger recovery differ. A student-derived construct/proxy unless directly and clearly reported | Dated operational announcements; licensed historical schedule/status data |
| 5. Scheduled flights | BTS FlightDate, reporting carrier, flight number, Origin/Dest and CRS times; T-100 DEPARTURES_SCHEDULED | Public historical releases; local Jan 2023/Jul 2024 | Reported flight / monthly segment | Public CSV/ZIP | Yes | Reported domestic schedules are not all global airline flights; reporting and codeshare scope vary | Licensed schedule history; issuer schedule summaries |
| 6. Completed flights | BTS Cancelled, Diverted, DivReachedDest and actual times; T-100 DEPARTURES_PERFORMED | Same local months | Flight outcome / monthly segment | Public | Yes, relevant fields; no derived classification created | Not-cancelled, departed, arrived and completed-to-original-destination are not identical. Students must define the target | Actual-status records; issuer completion statements |
| 7. Cancelled flights | BTS Cancelled and CancellationCode | Cause reporting predates 2015; local two months | Reported flight | Public | Yes | Codes are broad and not technology labels; no causal recoding justified | DOT summaries; licensed cancellation records |
| 8. Departure/arrival delays | DepDelay, ArrDelay, CRS/actual times; structural nulls documented for some outcomes | Public historical releases; local two months | Flight; minutes/local clock fields | Public | Yes | Signed/clipped delays differ; cancellations/diversions can leave structural blanks. Broad categories do not isolate IT | DOT operational summaries; licensed gate/block-time history |
| 9. Passenger exposure | T-100 PASSENGERS and SEATS; occasional issuer affected-customer statements | Local two months; disclosures selective | Monthly carrier/route/aircraft/class or document | Public aggregates; actual bookings typically not public | Monthly context yes; cancelled-flight passenger bookings no | Transported passengers are observations; assigning them to a cancelled flight is an UNVALIDATED proxy. Seats are capacity, not booked passengers | Specific official affected-passenger counts if documented; restricted airline booking/manifest data |
| 10. Weather | GHCNh STATION, DATE, measurements and QC/source flags | Station-dependent; local annual 2023/2024 only | Station observation, potentially sub-hourly | Public, migration warnings | ORD only; no network-wide weather coverage | Station association, quality/sentinel interpretation and clock alignment not verified for all flights. WeatherDelay is not a complete weather measure | Other official NOAA station products or METAR archives, subject to availability/QC review |
| 11. Operating expenses | P-5.2 expense categories, AIRLINE_ID, aircraft, YEAR/QUARTER; issuer financial statements | P-5.2 quarterly table since 1990; local Q1 2023/Q3 2024 | Carrier/aircraft/quarter; issuer period | Public CSV and filings | Yes, quarterly context | Observed accounting totals are not incremental outage expense; currency, units, entity and inclusions must be checked | Official 10-Q/10-K expense notes; annual cost benchmarks as contextual proxies only |
| 12. Incident-specific financial disclosures | Explicit issuer narrative estimates/claims, revenue effects and expense descriptions if disclosed | Verified source examples in 2016/2024; no complete yearly series | Issuer/event statement or financial period | Public when disclosed; selective | One 2024 source document, not semantically validated as a comparable cost record | Estimate, realized cost, gross/net expense, legal demand and recovery payment differ; scope can include international operations | Later issuer filings with reconciliations; official settlement/payment documentation if available |
| 13. Recovery interventions | Issuer action plans and operational announcements; dates and planned/completed descriptions if stated | Selective document-level coverage | Action/project or organization | Public narrative, manual interpretation | No structured intervention table | Announced intent does not prove implementation, timing or effectiveness; no intervention labels constructed | Official implementation updates or operator-approved records |
| 14. Mitigation implementation costs | Project-specific actual cost if expressly disclosed; otherwise aggregate IT budgets/capex | Selective; a consistent incident-linked field not verified | Project or financial period | Some public aggregates; project detail may be proprietary | No verified intervention-specific cost | Aggregate budget is neither actual project spend nor incremental mitigation cost. Hypothetical scenario costs must stay labelled assumptions | Explicit public project contract/disclosure; authorized detailed records. Quotes/planning scenarios are not observations |

No proxy-to-target correlation was estimated or verified. No hypothetical parameter values, formulas or monetary results are supplied.

### F4 — Access restrictions and source availability must be separated

**BLOCKED — evidence-backed finding for the tested route; Q1, Q2, Q4; C3, W15.** A read-only request to the OPSNET Delays URL again returned HTTP 200 at the general FAA portal, not equipment-delay rows. Non-public report access is account-controlled. This does not prove that public or authorized aggregate reports are globally unavailable, nor permission for underlying NTML/individual-flight logs. Local public ORD operations reports remain available.

**UNVERIFIED/BLOCKED IN THIS CLIENT — Q2, Q5; W18.** A candidate Delta daily-update production URL returned 404; a search-indexed development-domain version was not retrieved. Another indexed News Hub article was not readable through the web reader. Neither is counted as a verified recovery timeline. The verified EDGAR and official IR locators are alternatives, but their existence does not fill exact endpoint gaps. Historical link rot and source-version preservation matter.

### F5 — Existing simple tools are adequate; linkage and source semantics are the missing capabilities

**VERIFIED architecture; UNVERIFIED research linkage — evidence-backed finding; Q4; C5.** Existing download/provenance helpers, bounded-memory DuckDB, original raw files and optional Parquet are sufficient for a technical pilot. No new framework, database service, dashboard, distributed pipeline or ML system is justified by the current metadata gap.

No existing capability was verified for student-approved incident/source relationships, exact system/restoration versus operational timestamps, historical financial-parent/operating-carrier crosswalks, complete station/timezone alignment or per-incident financial comparability. These are future evidence requirements, not an instruction to implement or let AI populate them now. July's external absolute path is also a portability gap.

Potentially deferrable activities, without deleting existing files:

- Pursuing FAA equipment-delay bulk access as a prerequisite for an airline-side recovery pilot; it is a different reporting population.
- Nationwide/all-airport weather and operations acquisition before student scope and source availability are established.
- Full 2015–2026 flight-table collection, mirrored academic copies of BTS, or a commercial flight API before a specific missing field is demonstrated.
- Expanding T-100/P-5.2/A4A collection as though it directly supplied daily passenger losses or incremental disruption cost.
- Broad ASRS, FAA procurement and mitigation-program collection without a student-verified link to airline operational recovery. FAA procurement costs do not automatically represent airline mitigation costs.

### F6 — Measurement and completeness risks can defeat apparently plentiful data

**VERIFIED limitations / UNVERIFIED applicability — evidence-backed finding; Q5; C2–C5, W1, W6, W8–W12, W15–W17.**

| Risk | Technical feasibility implication; no research finding calculated |
| --- | --- |
| Multiple advisories / duplicate observations | Preserve notice IDs, versions and source locators. Zero exact CSV duplicates does not establish unique incidents or valid logical join keys |
| Missing or selectively public incidents | A source-led collection can miss smaller, regional, third-party or undisclosed episodes. Completeness and independent sample size remain unverified |
| FAA versus airline systems | National-airspace and airline-owned/provider systems must not be treated as equivalent just because both affect flights |
| Restoration versus recovery | Distinct endpoints and source meanings are needed; ending a ground stop is not proof of network/passenger recovery |
| Weather | Extreme-weather codes do not cover every weather pathway; airport weather is not a full measure of route/network conditions |
| Airline size and schedules | Raw counts differ with operating scale, schedule, route mix and season; cross-carrier comparability is not established by a common schema |
| Timezones | BTS local HHMM, document publication timestamps, daylight saving, overnight arrivals and source weather clocks require explicit interpretation; no conversions inferred here |
| Reporting changes | The 2018 threshold/airport/codeshare change means 2015–2026 is not automatically one stable reporting universe |
| Financial disclosure gaps | Company estimates can be selective, revised, contested or geographically broader than domestic flight data; absent disclosure does not mean zero impact |
| Common providers and limited independent events | Many affected flights, airlines or notices can arise from a shared episode. Large row counts do not demonstrate an adequate independent incident sample |

## Recommendation and Alternatives

Decision state: technical source discovery is complete for this brief, but end-to-end construct/data pairing remains unverified. No final question, incident set, methodology or model is selected.

| Technical option | Benefit | Cost/risk | Evidence | Disposition |
| --- | --- | --- | --- | --- |
| Review a small student-selected set of primary source records against the 14 availability groups before more bulk collection | Tests the actual narrative/financial bottleneck using existing data | Student time; gaps may remain | C2–C5, W1–W17 | Evidence-clearing next activity, not a chosen research design |
| Download the whole 2015–2026 period now | More outcome rows | Does not create missing timelines/cost fields; storage/review overhead | C2–C4 | Deferred under explicit no-bulk-download boundary |
| Buy commercial history | Possible additional status/schedule fields | Paid access and licensing; does not establish IT attribution/bookings | W14 | Deferred pending a demonstrated BTS field gap |
| Require complete incident-specific costs and exact recovery durations for every historical case | Directly targets requested constructs | Uniform public availability not verified | W1, W8–W10, W17–W18 | Student decision only after actual source review |

What could change readiness: student-verified primary records with clearly distinguishable timestamps, entity/geographic scope and financial definitions. More generic flight rows alone do not resolve that question.

### Storage and acquisition-effort estimates

- **VERIFIED current footprint:** 269582113 bytes under project data plus 287485513 registered external July bytes: 557067626 bytes, about **0.56 GB decimal**. Includes retained archives/derivatives; excludes environment and runtime logs.
- **Planning estimate, not a quoted dataset size:** a whole-period monthly CSV collection could require **tens of GB uncompressed**; a rough 30–60 GB working allowance plus compressed archives/scratch is plausible from the two existing month sizes, but historical sizes and selected columns vary. No such collection is recommended or performed here.
- **Planning estimate:** an existing-file/schema/linkage feasibility check is roughly 1–2 student technical hours; primary-source review may take roughly 30–90 minutes per candidate when records are accessible. Incomplete or restricted records can take materially longer; access approval has no verified turnaround. These are effort allowances, not measured acquisition benchmarks.
- Incremental source-location research needs little storage. Source review/definitions, not disk capacity, dominate the immediate feasibility gate.

## Scope and Questions

Goal/audience: support the student's technical feasibility decision for the narrowed operational-recovery theme, not author a competition report.

In scope: the nine named repository files, existing local schemas/reports, public source locations for 2015–2026, variable metadata, access restrictions, technical architecture and storage/effort estimates.

Out of scope: original incident dataset construction/classification, original research conclusions, causal analysis, models/equations, submission text/visuals, bulk downloads, new implementation and modifications to existing files.

| ID | Question | Status |
| --- | --- | --- |
| Q1 | What exists and was technically profiled? | Answered; F1/F4 |
| Q2 | Which source locations and historical periods are verified? | Answered with explicit unverified coverage and access gaps; F2/F4 |
| Q3 | Where can each of 14 variable groups be obtained, and what is not directly measured? | Answered as availability/measurement matrix; F3 |
| Q4 | What can be deferred and which technical capabilities remain missing? | Answered; F5 and effort estimates |
| Q5 | What counter-evidence prevents overstating feasibility? | Answered; F6; no claims of universal source absence |

## Decisions and Feedback

| Group | Item | Status/owner | Reason and effect |
| --- | --- | --- | --- |
| D1 | Keep the user's narrowed theme without selecting a final question/model | Confirmed; user | Scope control, not a research decision made by AI |
| D2 | No bulk acquisition, implementation, existing-file changes, commit or push | Confirmed; user | All such actions excluded |
| D3 | Write only this new dated research evidence file | Invoked skill workflow | Does not alter existing project notes/registry/AI log |
| D4 | Define what counts as operational recovery and which primary records suffice | Deferred; students | Necessary before a methodology commitment; no answer needed to finish the availability assessment |

No decision walkthrough or approval request is necessary: the user requested a bounded research-only return, not selection among research designs. No user question was used to shift responsibility for routine source checks.

## Risks and Open Questions

| Priority | Remaining item | Smallest evidence-clearing activity | Owner |
| --- | --- | --- | --- |
| High | No verified 2015–2026 independent incident corpus | Student review of actual primary records and source inclusion limitations | Students |
| High | Exact technical/operational endpoints and comparable economics not established | Check whether student-selected sources explicitly state distinct milestones and definitions | Students |
| High | Entity, timezone, reporting and geographic mismatch | Review relevant identifiers, source clocks and scope before any join | Student technical review |
| Medium | OPSNET equipment rows inaccessible through tested route | Authorized manual access only if specifically needed; do not bypass controls | Authorized user |
| Medium | Airline news link rot and publication versus event dates | Preserve valid source locators/version dates; use verified official alternatives | Students |
| Medium | Passenger, cost and intervention proxies | Verify target meaning; keep assumptions and source statements separate | Students |

## Planning Readiness and Next Step

| Field | Record |
| --- | --- |
| Research disposition | executed; assessment completed with explicit evidence gaps |
| Decision participation | user-owned, standalone research |
| Planning Readiness | Not applicable: explicit research-only output; end-to-end empirical feasibility remains conditional |
| Research depth/helpers | One complete balanced Wider → Deeper → Contrarian cycle; no helpers |
| Blockers | Tested OPSNET delay route; selected historical News Hub URL; exact endpoints/cost/incident completeness unverified |
| Output/planning support | research-only; no planning or implementation handoff |
| Continuation owner | User/students |
| Required gates | Student source/construct verification remains open; no model or incident classification gate resolved by AI |
| Next action | Review the source availability matrix before authorizing any additional acquisition or implementation |
| Primary evidence file | .copilot-tracking/research/2026-12-19/operational-recovery-data-feasibility-research.md |

## Research Record

### Method and Boundaries

Balanced posture, skill default; source feasibility and counter-evidence within the user's narrowed brief. Date comes from the current user environment. Root resolved before writing: repository-root .copilot-tracking/research/2026-12-19/. Prior tracking folder was absent under direct inspection; C/W/Q/D IDs therefore start at 1. Existing notes were treated as historical claims where later acquisition records superseded them.

All nine named files were read; full JSON/Markdown was also loaded for metadata inspection. Existing CSV headers, native Parquet schema and file presence/sizes were inspected without aggregating operational outcomes. Prior profile statistics were read from saved reports; no competition calculations, hypothesis tests or code tests were run. Small public HTML/PDF reads and two small HTTP access checks were made; no research dataset or page was saved locally.

### Extensions and Participation

| Candidate | Selected/skipped | Scoped authority |
| --- | --- | --- |
| AGENTS.md and current user request | Selected | Student integrity; current request prohibits changes to existing files, overriding routine log-update instructions |
| rpi-research, reference/template | Selected | Research-only artifact, evidence states and completed three-wave cycle |
| copilot-tracking conventions/location rules | Selected | Only new repository-root dated research artifact is writable |
| Spreadsheets read-only audit guidance | Reused | Metadata/schema reading only, no workbook edits/exports |
| pages:write-page | Skipped | Invoked RPI repository evidence format and no submission/report creation |
| pdf:pdf | Not activated | Only web text/source metadata read; no local PDF creation/edit/render task |
| Optional helpers | Not used | Bounded source checks performed here; no delegated evidence assumed |

Direction controls: narrowed operational-recovery theme and 2015–2026 discovery period retained. No intake question needed because the user supplied scope and stop conditions. No widening into model design, incident curation, mitigation-effect evaluation or original financial analysis occurred.

### Research Cycle Log

#### Cycle 1

**Wave 1 — Wider.** Inspected repository/source families and metadata. Local evidence supports a two-month pilot, not historical incident completeness (C1–C4). GAO, DOT, SEC and an academic repository offered source locations, with different purposes and observation units (W1–W4). Reflection: prioritize endpoint definitions, coverage and measurement granularity rather than more downloads.

**Wave 2 — Deeper.** Verified ZIP-directory dates, advisory form, NOAA product formats, specific issuer disclosure locations, reporting-scope changes and commercial access metadata (W5–W14). Mapped all 14 requested variable groups. Reflection: direct flight fields exist, but requested incident recovery/cost constructs lack uniform public fields; monthly/quarterly context cannot silently substitute.

**Wave 3 — Contrarian.** Checked official delay-category definitions, OPSNET report scope, historical-report completeness caveats, company spending scope and accessible versus stale airline URLs (W1, W10, W12, W15–W18). Rechecked the FAA route without authentication and verified a candidate airline URL returned 404. Academic benchmark metadata did not establish U.S. technology-event applicability. Reflection: evidence weakens broad IT-label/proxy assumptions, not the utility of existing outcome records for a student-defined pilot.

**Synthesis/dispositions.** Accept local technical availability and verified source locators; reject equivalence of generic delay codes with technology labels, monthly transported passengers with cancelled-flight bookings, and aggregate IT budgets with measured project-specific cost. Defer additional bulk collection, subscriptions, event curation and all methodology choices. Another full cycle is not required to answer this availability brief: the remaining gaps require specific student-owned source review/definitions or authorized access, and are disclosed rather than guessed.

### Evidence Log

External retrieval date for every W row: **2026-12-19**. Official pages/metadata were preferred; search snippets alone were not treated as a successfully retrieved historical timeline. No helpers ran.

| ID | Source/location | Claim supported and verification limit |
| --- | --- | --- |
| C1 | AGENTS.md `Research integrity`; README.md `Current acquisition status`; docs/research_questions.md `Research questions` | Scope, student ownership and initial/current status distinctions |
| C2 | docs/source_registry.json `assets`; logs/validation/bts-2023-01-initial/report.json; logs/validation/bts-2024-07-acquisition/report.json | Actual flight-file paths, stored technical counts and coverage; live headers checked |
| C3 | docs/data_dictionary.md `Newly acquired table schemas`; docs/acquired_schemas.json; docs/data_quality.md `Acquisition validation update`; docs/acquisition_execution.md `Completed acquisitions` | Local contextual tables and schemas, validation scope and blocked access; raw CSV/Parquet metadata inspected |
| C4 | data/ file-size inspection; registered external July file stat | Current storage footprint only, not flight/recovery analysis |
| C5 | scripts/download/ `downloaders`; scripts/validation/ `profiles`; scripts/utilities/acquisition_registry.py `record_asset`; docs/data_inventory.md and docs/data_acquisition.md | Existing technical architecture, source limits and missing verified linkage capabilities |
| W1 | [GAO-19-514](https://www.gao.gov/products/gao-19-514); [report](https://www.gao.gov/assets/gao-19-514.pdf) | Publication, scope and source-completeness/availability caveats; no incident rows/frequency/effect findings extracted |
| W2 | [EDGAR search](https://www.sec.gov/search-filings) | Public issuer/form/date search and linked filing interfaces; no uniform incident register |
| W3 | [2026 ATCR yearly index](https://www.transportation.gov/resources/individuals/aviation-consumer-protection/air-travel-consumer-reports-2026) | An inspected yearly index was stale; current parent checked separately |
| W4 | [Mendeley dataset metadata](https://data.mendeley.com/datasets/g5d94jsbdh/1) | Version/date/description/license metadata verified; U.S. technology-event applicability and actual file formats unverified |
| W5 | [BTS PREZIP directory](https://www.transtats.bts.gov/PREZIP/) | Reporting-carrier entries for 2015 and 2026, including 2026 October filename; no ZIP downloaded |
| W6 | [FAA advisory form](https://www.fly.faa.gov/adv/advAdvisoryForm) | Date/category interface; complete historical retention unverified |
| W7 | [GHCNh product](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) | Station/year observations, PSV/Parquet routes, migration caveat; some linked metadata not readable by web tool |
| W8 | [2024 Delta source disclosure](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm) | Issuer disclosure and estimate/claim nature, not universally comparable realized losses |
| W9 | [2016-quarter Delta filing](https://www.sec.gov/Archives/edgar/data/27904/000002790416000029/dal930201610q.htm) | Older narrative source location with relevant MD&A; no effect estimates extracted |
| W10 | [Southwest action-plan publication](https://investors.southwest.com/news-events/press-releases/detail/172/southwest-airlines-plans-to-boost-operational-resiliency-to-enhance-support-for-employees-and-customers) | Intervention descriptions and aggregate spending scope, not implementation effectiveness or incident-level cost |
| W11 | [DOT archive](https://www.transportation.gov/airconsumer/air-travel-consumer-report-archive); [current ATCR parent](https://www.transportation.gov/individuals/aviation-consumer-protection/air-travel-consumer-reports) | 2015–2026 archive links; December 2026 publication explicitly covers October data |
| W12 | [BTS 2018 technical directive](https://www.bts.gov/topics/airlines-and-airports/%E2%80%A2-number-27-technical-directive-time-reporting-effective-jan-1-2018) | Historical reporting-population/airport/codeshare changes; not legal advice or a selected normalization method |
| W13 | [T-100 fields](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=GEE); [P-5.2 metadata](https://www.transtats.bts.gov/TableInfo.asp?QO_fu146_anzr=Nv4+Pn44vr4+Sv0n0pvny&V0s1_b0yB=D&gnoyr_VQ=FMK) | Public table metadata; different scopes/granularities, selected local periods only |
| W14 | [FlightAware product](https://www.flightaware.com/commercial/aeroapi/); [official 2025 history release](https://blog.flightaware.com/new-flightaware-aeroapi-release-more-ways-to-access-historical-data) | Publisher historical coverage and paid-tier access claims verified at documentation level; no API entitlement/data/cost tested |
| W15 | [OPSNET delay definitions](https://aspmhelp.faa.gov/index/OPSNET__Delays.html); https://www.aspm.faa.gov/opsnet/sys/Delays.asp | Official reporting scope; actual small HTTP access check redirects to FAA portal, not delay rows |
| W16 | [BTS delay-cause definitions](https://www.bts.gov/topics/airlines-and-airports/understanding-reporting-causes-flight-delays-and-cancellations) | Broad categories and weather outside WeatherDelay; no IT-event attribution from fields |
| W17 | [Delta official quarterly results](https://ir.delta.com/news/news-details/2024/Delta-Air-Lines-Announces-September-Quarter-2024-Financial-Results/default.aspx) | Accessible financial-release source alternative; no monetary findings extracted |
| W18 | https://news.delta.com/update-delta-customers-ceo-ed-bastian-july-24 | Small HTTP request returned 404/Page not found; indexed development copy not retrieved, so historical timeline remains unverified |

#### Contradictions and Conflicts

- Earlier local prose said July/NOAA were absent; later saved acquisition evidence and live file/header checks supersede those historical absence statements. No existing notes were changed.
- The older ATCR 2026 yearly index stopped at August, while the newer parent links December/October data. Record the observed newer release, not a presumed complete calendar year.
- A search-indexed airline article is not proof that its current production URL works: the tested URL was 404. Verified official IR/SEC alternatives do not automatically supply the same timeline detail.
- The historic GAO source's incomplete period does not prove no newer dataset exists; the bounded search simply did not verify a complete newer corpus.
- Previously successful technical profiles do not establish causal attribution, valid recovery definitions, logical join uniqueness or comparable economics. No empirical proxy correlation is claimed.

### Artifact Self-Check

- [x] All eight requested return areas covered; every variable group has source, fields, coverage, granularity, access, local status, limits and alternatives.
- [x] Findings separate VERIFIED, UNVERIFIED and BLOCKED information and do not provide incident classifications, research outcomes or a final methodology.
- [x] Wider, Deeper and Contrarian waves, distinct reflections, evidence IDs, dispositions and stop reason recorded.
- [x] Reader-facing sections precede the method/evidence record; no implementation handoff or framework proposed.
- [x] No bulk downloads, source-file changes, tests/implementation, commit or push. Only this new research artifact was written.
- [x] Review is an artifact self-check plus read-only local metadata inspection; prior acquisition tests/profiles were not rerun.

Remaining limits: source-level applicability and complete independent incident coverage cannot be settled without student-owned primary-record review. Stopping here honors the requested pre-implementation feasibility boundary.
