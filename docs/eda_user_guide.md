# Fieldbook · local one-way exploration

A JSON configuration selects the data and variables. The resulting HTML is an offline snapshot: search, filter, expand cards, hover, sort, compare periods, switch themes and download aggregate tables without a server. Change the JSON and rerun to change the population or fields. No features are ranked or selected for you.

## Aviation carrier-days

From the root, run `source .venv/bin/activate`, then `python -m scripts.eda.aviation` and `open reports/eda/aviation_cancellation_rate.html`. Keep all three HTML files together to switch outcomes. Edit [the aviation configuration](../config/aviation_eda.json) to subset months, targets or features. The generator checks cached Parquet hashes against local receipts and rewrites only the named reports and summary CSVs. Coverage is November 2022–March 2023 and May–September 2024, not continuous.

Each row groups DOT reporting carrier ID and flight date. Using the [BTS dictionary](data_dictionary.md), cancellation share divides Cancelled=1 records by all reported scheduled records. Delay means use nonmissing DepDelay or ArrDelay separately, including early flights. One-way means weight days by each outcome's own observation count. Correlations and distribution charts instead give each carrier-day equal weight. A missing delay is not a zero. More cancellations can change which flights contribute delays.

The [candidate inventory](feature_inventory.md) informs the feature cards. B1 uses the same carrier on exactly the preceding calendar day; the first day after a gap has no lag. C1 counts scheduled records (also the cancellation denominator). C3 counts distinct ordered origin/destination airport ID pairs, including scheduled routes with cancellations. D1 uses the largest single origin's share of those records, not a verified hub designation. G1/G2 are weekday and month; carrier is an unordered comparison group. Size and route breadth overlap. Calendar month is confounded with coverage year. The schedule is reconstructed from retrospective files, not a verified forecast-time snapshot.

Directions are conditional hypotheses, not measured effects or a final feature set. No incident attribution is available from these fields alone. Cumulative excess cancellations require a baseline and accumulation window; recovery duration requires verified incident starts, endpoint and censoring rules. Neither is represented by mean delay.

### Additional operational context

The prior week is exactly seven preceding calendar dates for the same carrier. Missing days invalidate the window. Cancellation share pools counts; signed departure delay pools recorded departures. Schedule versus prior week divides scheduled flights by the prior daily mean. Origin count, sum of squared origin shares (concentration) and flights per directed route describe scheduled structure. These are not seats, spare aircraft, staffing or certified capacity.

With `ord_pilot` enabled, January 2023 and July 2024 (when selected) also produce `reports/eda/ord_context.html`. This is a separate ORD-origin daily share, pooled across carriers. The [NOAA GHCNh](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly) annual files for USW00094846 supply maximum reported wind speed and minimum temperature. The pilot provisionally assumes UTC, converts to Chicago dates, retains codes 1 and 5 only and leaves values in source units. Confirm timestamp basis, units, flags and observation completeness before interpreting. FAA ORD total operations use the displayed date as local and include traffic beyond reported BTS flights. Realized operations and daily weather extremes are retrospective, not forecast inputs.

### Incident evidence

Start with the [blank worksheet](incident_evidence_template.md).

+Before linking to BTS, record the carrier's DOT reporting ID and confirm whether the source covers that reporting entity, affiliates, or both. Preserve the original timestamp, time zone and what it actually describes (technology failure, publication, technical restoration, or operational recovery). Record conflicting evidence separately. Choose an inclusive BTS flight-date observation window independently of the cancellation chart, with a reason for the end date. Multiple documents can describe the same event; this worksheet is not a frequency census.

**Primary documents to review first (not classified incident records):**

| Document | Local BTS context | Still to verify |
|---|---|---|
| [Delta August 2024 Form 8-K](https://www.sec.gov/Archives/edgar/data/27904/000168316824005369/delta_8k.htm), also saved locally | May–September 2024 | Confirm entity scope, time-zone and event-window choices. Company cancellation figures and cost estimates are not matched BTS observations or insured losses. |
| [DOT Southwest consent order](https://www.transportation.gov/airconsumer/southwest-order-2023-12-11) | November 2022–March 2023 | Separate the operational breakdown, weather context and technology-related evidence. Do not assume a clean pre-event comparison around the holidays. |

For the baseline, note why reference dates are comparable and which holidays, disruptions or schedule changes could make them unsuitable. Review days using sources other than the target-event chart.

### Optional recovery definitions

The following is a sensitivity exercise, not a selected incident or baseline. Add a `recovery` object to the aviation configuration only after reviewing evidence. Required keys:

- `carrier`: DOT reporting ID as text; `source`: incident reference; `start` and `end`: inclusive ISO dates. Use a consistent carrier scope and document local-date conventions for partial days.
- Supply either `baseline` (map every event-window date to an independently justified fraction, 0–1) or `reference_dates` (list of reviewed pre-event ISO dates). Set `baseline_notes` to document comparability and provenance. With reference dates, the calculator pools cancellations / scheduled flights for the same carrier and weekday, records each reference count, and rejects missing reference days or weekdays. It does not identify unaffected dates or decide whether the sample is large enough.
- `tolerance`: nonnegative absolute fraction up to 1 (0.01 means one percentage point); `consecutive_days`: positive integer. Neither has a default.

Run the same aviation command. Inspect `reports/eda/aviation_recovery.json` only for an explicitly enabled run. Daily signed excess is observed cancellations minus scheduled count times baseline fraction. Sum across the entire window, including negative days; this is not a causal estimate. Recovery requires a breach above baseline plus tolerance followed by the specified run of days at or below that boundary. Duration counts calendar days from supplied start to the first day of the qualifying run, not its later confirmation date. A later relapse does not reset this first endpoint. No breach means not applicable; an unconfirmed return is right-censored. Both have null duration. Missing calendar dates or baseline values stop calculation. This is not a technology restoration timestamp. Compare assumptions independently before choosing a definition.

Keep the default configuration free of incident assumptions. Copy it to `data/manual/recovery_config.json`, add the recovery object described above, and run `python -m scripts.eda.aviation --config data/manual/recovery_config.json`.

### When to acquire more data

The ten BTS months suffice to pilot an evidence-linked carrier-day comparison if they contain the chosen window and reviewable reference dates. They do not establish national incident frequency, serve as a contiguous panel, or supply every potential feature. Acquire only the missing month(s) after a window/reference period is defined. For airport-weather analyses beyond ORD, acquire only the mapped station-years and verify clock/QC and match coverage. Use T-100 for monthly seats or passenger context and Form 41 for aggregated expense context, not flight-level passengers or event losses. For available airport capacity, forecast-time schedule snapshots, staffing or incident-specific costs, more BTS months cannot substitute for the actual source. No need to download the entire feature inventory before piloting the recovery definitions.

## Run the synthetic lab

From the repository root, using Python 3.11+:

```sh
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.eda.synthetic --output reports/eda/portfolio.parquet --rows 24000
python -m scripts.eda --config config/eda_example.json
open reports/eda/synthetic_demo.html
python -m pytest -q tests/test_eda.py
```

On other platforms open the HTML in a browser. The [tutorial](../notebooks/eda_tutorial.ipynb) also checks the denominators independently. The demo includes shared event IDs, missing values and a missing month on purpose. The generator reuses matching synthetic files; use a new path for different settings. The CLI also writes the feature summary CSV, useful if an embedded browser blocks downloads.

## Specify your own input

```sh
cp config/eda_example.json reports/eda/my_config.json
# Edit the copy before running it.
python -m scripts.eda --config reports/eda/my_config.json
```

Paths resolve from the working directory. Set distinct new `output` (.html) and `summary_csv` (.csv) paths under ignored reports/eda; reruns replace those reports. Use one local Parquet or headered CSV as `input`. CSV fields start as text to preserve codes; list numerical features in `numeric`. Use correct field names and remove unrelated example settings, including bins, dates and periods. See the [example](../config/eda_example.json).

| Setting | Meaning |
|---|---|
| target, target_type | Existing numerical column and one of binary (0/1), count (nonnegative integer), proportion (0–1), continuous, signed, duration (nonnegative), rate. |
| observation_unit, features | Explicit unit label and list of candidate columns. No automatic discovery. |
| exposure, numerator | Name a nonnegative exposure column or explicitly use null for unweighted rows. Rates require both columns; omit numerator otherwise. |
| censor | Optional duration column: 0 completed, 1 censored. Unknown flags and censored rows are excluded from completed-duration statistics. No survival estimation. |
| categorical, binary, numeric, excluded | Lists of overrides or exclusions. Binary features have at most two observed labels. Identifier detection is heuristic; explicitly mark numeric codes as categorical or exclude them. |
| bins, quantile_bins | Per numeric field: "quantile" (default), "width" or increasing finite edges, e.g. [0,3,10]. First interval includes both ends; subsequent ones include only the right edge. Overflow groups retain out-of-range values. Default 10 bins (2–100); ties can reduce bins, with individual levels for few distinct values. |
| missing, min_exposure | "separate" (default) or "exclude" for one-way groups; exclusion does not change the portfolio baseline, profile or drift checks. Minimum exposure is a warning, not a filter. |
| max_categories, rare_fraction | Keep the most frequent 40 levels by default (2–100), pooling the remainder for tables and associations. Rare flag defaults to below 1% of records. Original distinct counts precede pooling. |
| group_by, event_id | Optional joint strata (up to 100 combinations) and shared-event key. Stratum comparisons retain the global baseline. Repetition alerts do not correct dependence. |
| date, periods | Optional timestamp and named inclusive ISO date ranges in comparison order. UTC; normalize local times first. Undated rows stay in non-temporal summaries. |
| availability, cutoff, post_outcome | Map feature names to timestamp column names, e.g. {"cost":"known_at"}. Compare against cutoff column or date. List known post-outcome fields. Warnings do not remove rows or prove absence of leakage. |
| correlation_threshold, scatter_sample | Magnitude alert threshold (default 0.9); optional positive display sample size (ordered reservoir, seed 42). No sampling of summary statistics. |

## Read the report

- **Denominators:** records count rows, observed counts usable outcomes, eligible counts usable outcomes with positive weight if applicable. Without exposure, the exposure column represents observed count. With exposure, the reported mean uses sum(weight × outcome) / sum(weight) over complete pairs. Missing is not zero.
- **Rates:** the supplied rate column is checked against components. Recomputed row ratios describe the distribution; group and portfolio rates use summed numerators divided by summed exposure on valid pairs. For example, 2 claims over 1 year plus 0 over 3 years gives 2/4, not (2 + 0)/2. Zero exposure contributes no rate; investigate nonzero amounts at zero exposure. Undefined results are blank or dashed. Source missingness and unavailable derived outcomes can differ.
- **Comparisons:** relativity is group rate divided by overall rate, relative difference is that ratio minus one, absolute-scale difference is group minus overall. Binary contrasts use second displayed nonmissing level versus first. Signed targets omit group ratios. These are empirical descriptions, not adjusted coefficients or causal evidence.
- **Distributions:** sample variance and SD, excess kurtosis, interpolated quantiles, min–max boxplots and ECDF at up to 200 observed endpoints. Scatter marks represent grid cells, not records. Outliers remain. Inspect small groups and structural missingness before interpreting summaries.
- **Associations:** complete pairs, not exposure weighted. Pearson and average-rank Spearman for numeric pairs, Cramér’s V for categories, correlation ratio η for mixed pairs, mutual information in nats on grouped values. Binning and pooling affect these measures. Unweighted feature–target associations are suppressed for rates. Blank cells can indicate incompatible types or no variation. Multiple comparisons can produce chance patterns.
- **Intervals:** only 95% Wilson intervals for unweighted binary trials with `"interval":"wilson"`, `"independent_trials":true` and complete unique event IDs. The user must justify independent trials with common within-group probability; distinct IDs alone do not establish independence.
- **Stability:** month and custom-period frequencies use fixed full-input bins including missing. PSI sums (current share − reference share) × log(current share / reference share), adding 0.5 per cell before normalization. Reference is the first populated period in each series. Changing the displayed comparison does not rebase PSI. Empty months between observed months are gaps, not zeros. No interpolation or rolling estimates.
- **Scale and privacy:** DuckDB uses local temporary storage and a 1 GB database memory setting, not a process limit. Pairwise work grows quadratically with feature count. Prefer Parquet and allow spill space. HTML embeds Plotly and aggregates, not source rows. Category names, rare groups and extremes may still disclose information; review before sharing.
