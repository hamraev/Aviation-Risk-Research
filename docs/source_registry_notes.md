# Source registry notes

The machine-readable [registry](source_registry.json) uses JSON null for unknown URLs, dates, coverage or counts. All 17 requested fields are present for every entry. Dataset-level status describes the evidence attained, not research suitability or complete historical coverage.

- `identified`: a candidate is named; access and documentation need confirmation.
- `documentation_verified`: an official descriptive page/interface was located, not a data download. Manual export permissions and file availability remain untested unless stated.
- `download_started`: historical evidence of a started download; does not prove current browser activity or completion.
- `downloaded`: an actual local file exists; completeness is not implied.
- `schema_verified`: a local schema has been checked against stated field requirements, not all business rules.
- `quality_checked`: technical profiling completed; inspect the findings and limitations. It does not mean all fields are complete or appropriate for a particular research purpose.
- `blocked`: the recorded acquisition/check cannot proceed under the documented conditions.
- `unavailable`: positive evidence of unavailability for the specified scope; not inferred merely because no local file exists.

The January BTS entry links its validation time, size, counts and SHA-256 to the local report. HTML entries are only `downloaded`. Their checksums establish a local snapshot, not authenticity against a newly downloaded remote version. No actual download dates were established; all remain null. Direct `download_url` values remain null unless a specific URL was already supplied in the original notes. No guessed monthly ZIP URLs are used.

## Official discovery evidence — 19 December 2026

Only source discovery and access documentation were consulted. No external research was synthesized for a competition submission, and no new datasets were downloaded.

| Source | Official evidence | What is not established |
| --- | --- | --- |
| BTS on-time | [TranStats](https://www.transtats.bts.gov/) and the supplied local BTS readme | Historical notes do not establish July download completion |
| OPSNET delays/operations | [Portal](https://www.aspm.faa.gov/opsnet/sys/main.asp), [airport report](https://www.aspm.faa.gov/opsnet/sys/Airport.asp), [access notice](https://www.aspm.faa.gov/), [manual](https://aspmhelp.faa.gov/index/OPSNET_Manual.html) | Actual exports and access to nonpublic individual-flight reports were not tested |
| ATCSCC | Saved local advisory and [FAA root](https://www.fly.faa.gov/) | Root currently redirects to a JavaScript NAS status app; historical bulk export route remains unverified |
| T-100 | [Official table descriptions](https://www.transtats.bts.gov/DatabaseInfo.asp?QO_VQ=EED) | Carrier universe, filters and downloadable extract not selected |
| P-5.2 | [Official field page](https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b4vtv0+n0q+Qr56v0n6v10+f748rB&gnoyr_VQ=FMK) | Page heading is inconsistent; confirm table identity and export dimensions before acquisition |
| NOAA GHCNh | [Product page](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) | Station selection, current bulk endpoint and station files not tested |
| SEC | [EDGAR search](https://www.sec.gov/search-filings), plus original filing URL in inventory | No new filings acquired; saved filing is not an industry-wide dataset |
| A4A | [Benchmark page](https://www.airlines.org/dataset/u-s-passenger-carrier-delay-costs/) | No benchmark dataset saved or applied to outcomes |
| GAO | [Official candidate report page](https://files.gao.gov/reports/GAO-25-108162/index.html) | Not downloaded, interpreted or selected as competition evidence |
| DOT OIG | [Official candidate report page](https://www.oig.dot.gov/library-item/46181) | Not downloaded, interpreted or selected as competition evidence |
| NASA ASRS | [Database description](https://asrs.arc.nasa.gov/overview/database.html), [request instructions](https://asrs.arc.nasa.gov/search/requesting.html) | Export access and completeness not tested; students assess suitability |

The original source observations are retained separately in the inventory. Coverage fields stay unknown where a precise start/end or actual extract scope was not established.

## Acquisition asset history update

Current successful acquisitions are now attached under each dataset's `assets` array. Top-level size/count/path fields identify a representative acquired/validated asset, not the sum of all assets; look at each asset's own checksum, reporting-period selection, retrieval date and validation report. Replaying an unchanged source preserves its prior validation evidence and does not invent a new download date. Parent status is not downgraded merely by reusing an already registered containing archive.

Original archives and extracted CSVs are separate assets, not separate research datasets. NOAA row counts at dataset level describe an annual raw file, while target-month subset counts are in its technical report. Earlier failed BTS search-form attempts are preserved as corrected adapter failures, not current source blockers. The actual current acquisition blocker is FAA equipment delays. Nothing is marked unavailable globally from a redirect or a missing local file. Earlier documentation-only and unknown-direct-URL notes describe the initial setup; actual confirmed endpoints and successful local assets now provide acquisition evidence.
