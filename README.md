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