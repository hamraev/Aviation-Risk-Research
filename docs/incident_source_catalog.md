# Incident source catalog · 20 December 2026

Discovery guide, **not** an incident list. Numbers identify sources only. Verified means a source, document or local receipt was found, not that a statement is true or a field exists for every case. No continuously complete 2015–2026 airline IT register was verified.

## Where to look

| ID | Public source and access | Date evidence, identifiers and limits |
|---|---|---|
| 1 | [ATCSCC form](https://www.fly.faa.gov/adv/advAdvisoryForm) → date, ATCSCC, All → [HTML index](https://www.fly.faa.gov/adv/adv_list?date=2024-07-19&whichAdvisories=ATCSCC&advisoryCategory=All&airflow=true&ctop=true&gStop=true&gDelay=true&route=true&other=true) → follow actual notice href | [2015 archive example](https://www.fly.faa.gov/adv/adv_otherdis?adv_date=05282015&advn=92&facId=DCC&title=ATCSCC%26nbsp%3BADVZY%26nbsp%3B092%26nbsp%3BDCC%26nbsp%3B05%2F28%2F15%26nbsp%3BROUTE+RQD+%2FFL%3CBR%3ENAME%3A+DFW_SEEVR_1_PARTIAL_MODIFIED%3CBR%3ECONSTRAINED+AREA%3A+ZFW%3CBR%3EVALID%3A+ETD+282000+TO+282300&titleDate=05%2F28%2F15) plus two [local days](data_coverage_audit.md). Number, issuing facility, title, send/effective clocks, updates. Follow linked types, not one guessed detail URL. No guarantee every day or airline outage appears. |
| 2 | [FAA newsroom statement](https://www.faa.gov/newsroom/faa-notam-statement) and [FAA testimony](https://www.faa.gov/testimony/written-statement-billy-nolen-acting-administrator-federal-aviation-administration), public HTML | 2023 examples. Preserve update labels, stated zone, agency/system, milestones and speaker. FAA system status is not carrier recovery. |
| 3 | [EDGAR full text](https://www.sec.gov/edgar/search/) → issuer, dates, forms 8-K/10-Q/10-K and exhibits. [2016 quarterly filing](https://www.sec.gov/Archives/edgar/data/27904/000002790416000029/dal930201610q.htm), [2024 current report](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm) | Search since 2001 through filings disseminated so far. CIK, accession, form, filing/report dates, item, amendments, narrative, amounts and units. [Submissions API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces): `https://data.sec.gov/submissions/CIK##########.json` (10 digits, follow historical file references); metadata, not a text replacement. Public, observe SEC fair access. |
| 4 | [Southwest action plan](https://investors.southwest.com/news-events/press-releases/detail/172/southwest-airlines-plans-to-boost-operational-resiliency-to-enhance-support-for-employees-and-customers) and [Delta customer update](https://news.delta.com/update-delta-customers-ceo-ed-bastian-july-24) | March 2023 issuer release verified; July 2024 Delta update indexed but direct web fetch failed here. HTML; publication time, speaker, action status and scope. Archive retention varies; compare EDGAR exhibits. No proof a plan was implemented. |
| 5 | [GAO-19-514](https://www.gao.gov/products/gao-19-514) · [report PDF](https://www.gao.gov/assets/gao-19-514.pdf) | June 2019 publication; selected airline review 2015–17. Use methodology, tables, citations and page numbers to locate originals. Not a subsequent annual feed or complete population. |
| 6 | [GAO-25-108162](https://files.gao.gov/reports/GAO-25-108162/index.html) · [DOT OIG FY2024 challenges, PDF p.13](https://www.oig.dot.gov/sites/default/files/Top%20Management%20Challenges%20for%20DOT%20FY%202024%20Final%20Report%20%2811.1.23%29_signed_508.pdf#page=13) · [OIG ZA2024019](https://www.oig.dot.gov/library-item/46181) | 2025 FAA modernization testimony, 2023 challenges document and 2024 contracting audit respectively. Report ID, issue date, system/program references, recommendations and status. Last is procurement context, not an outage database. Report dates do not bound occurrence dates. |
| 7 | [NASA ASRS description](https://asrs.arc.nasa.gov/overview/database.html) → [search and export](https://asrs.arc.nasa.gov/search/database.html) | [Online since the 1988 record year, refreshed monthly](https://asrs.arc.nasa.gov/search/dbol/aboutdata.html). Query individual years and terms; HTML, CSV, XLS or Word. Accession, date precision, locale, aircraft, synopsis and de-identified narrative where available. Voluntary, not independently verified by NASA; exact day, operator and newest coverage may be unavailable. |
| 8 | [DOT consumer report archive](https://www.transportation.gov/airconsumer/air-travel-consumer-report-archive) and [current reports](https://www.transportation.gov/individuals/aviation-consumer-protection/air-travel-consumer-reports) | Monthly report links/PDFs; check actual data month per table, airline, airport and definitions for each year. BTS outcomes may reappear here. Not independent incident confirmation. |

## Metadata potential, not coded observations

**P** = possible explicit statement; **M** = related metadata only (not the requested measurement); **—** = not a dependable source for this item. No P guarantees a populated field. Money means incident-specific issuer disclosure, not agency program spending. Recovery means operational status, not a calculated endpoint.

| Source | Incident date | Start | Restoration | Airline | Airports | Technology | Operational consequences | Money | Recovery | Mitigation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 Notices | M | M | M | P | P | P | P | — | M | P |
| 2 FAA statements | P | P | P | P | P | P | P | — | P | P |
| 3 Filings | P | P | P | P | P | P | P | P | P | P |
| 4 Issuer releases | P | P | P | P | P | P | P | P | P | P |
| 5 GAO airline review | P | M | M | P | P | P | P | M | P | P |
| 6 FAA oversight | P | M | M | M | P | P | P | — | M | P |
| 7 Safety narratives | M | M | M | — | P | P | P | — | P | P |
| 8 DOT tables | M | — | — | P | P | — | M | — | — | — |

## Independent review protocol

Search source text for reservation or check-in, crew scheduling, data center, software provider, telecommunications, outage, restoration and recovery as **retrieval terms only**. Keep query, period, URL, document ID/version, exact locator, publication timestamp and retrieval date, named entity, stated time/zone/precision and uncertainty. Preserve contradictory accounts. Distinguish announcement, technical restoration, lifted traffic action, resumed operations and later recovery. Never convert missing times to midnight or silence to no disruption.

Students decide whether records refer to the same occurrence, how to handle updates, jointly affected operators, syndicated releases, source conflicts and right-truncated follow-up. Keep attributed statements, measured flight outcomes, estimated effects, claims, payments and announced versus completed actions separate. No verified public source here establishes comprehensive mitigation costs, customer rebooking, crew availability or actual fallback readiness.
