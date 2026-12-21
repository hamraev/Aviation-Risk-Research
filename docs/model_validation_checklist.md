# Validation questions for students — no model evaluated

20 December 2026. Educational review checklist. Blank boxes mean **not established**, not failed. No dataset-derived correlation, p-value, prediction, score, importance or performance metric was calculated. Existing parsing tests and checksums do not validate research targets or predictors.

## 1. Define the task before choosing features

- [ ] Students identify descriptive analysis, prediction or intervention evaluation; these require different evidence.
- [ ] Name the observation unit, calendar/timezone, target origin/endpoint and compatible exposure.
- [ ] Specify a prediction/information cutoff and horizon before looking at later outcomes.
- [ ] Record whether each outcome is directly reported, derived from a student-defined baseline/path or incompletely observed.
- [ ] Explain why each proposed additional model/feature is needed rather than another view of the same information.
- [ ] Keep the final research question, variables, equations, thresholds and conclusions student-authored.

## 2. Source meaning and measurement

- [ ] Check original columns/units and definitions in [source metadata](data_dictionary.md), not only a processed filename.
- [ ] Distinguish operating carrier, marketing brand, regional affiliate and financial parent across time.
- [ ] Check incomplete domestic/global coverage, aircraft/service-class aggregates and the 2018 reporting-scope change.
- [ ] Treat cancellations, departures, diversions and arrivals as different statuses; define “completion” explicitly.
- [ ] Keep technical restoration, ground-stop end, network recovery and passenger-backlog resolution separate.
- [ ] Distinguish duplicate physical rows from repeated notices, shared failures and logically duplicated flights.
- [ ] Never classify an airline technology incident from CarrierDelay, NASDelay or a cancellation spike alone.
- [ ] Preserve uncertainty, source provenance and contradictory statements; no news item does not mean no event.

## 3. Availability at prediction time and target leakage

- [ ] Check both measurement timestamp and **when that source was actually published/available**.
- [ ] Freeze historical windows and revisions as of cutoff; do not use future monthly totals as current information.
- [ ] Check “initial” rate/delay windows against the target window: a portion of the target may create circularity.
- [ ] Do not use eventual disruption/recovery duration, final affected-airport totals or final losses as earlier predictors.
- [ ] Keep post-event mitigation announcements and recovery actions out of pre-event feature claims.
- [ ] Check that a retrospective Tail_Number/CRS record really supports the claimed contemporaneous schedule/rotation.
- [ ] Fit any imputation, scaling, feature selection and tuning only on the training information in each evaluation split.
- [ ] Do not use the final outcome to define a “resilience”, “preparedness” or incident-category predictor for the same records.

## 4. Missingness, exposures and proxy validity

- [ ] Profile missingness by source/status/time and distinguish structural blanks, unknowns, sentinels and parsing errors.
- [ ] Do not fill missing delays/weather with zero; missing gusts, precipitation and cancellation-code blanks need source rules.
- [ ] Verify denominators are positive/meaningful and compatible across time and entities; zero exposure makes a proportion undefined.
- [ ] Do not substitute transported passengers for cancelled-flight bookings, seat capacity for free seats, or expenses for staff availability.
- [ ] Apply [the proxy-review worksheet](proxy_candidates.md); identify independent reference measurements and failure cases.
- [ ] Treat proxy rationale as untested unless comparable external empirical evidence exists. Correlation is not causation.
- [ ] Keep hypothetical cost, frequency and mitigation-effect assumptions separate from observed measurements and company estimates.

## 5. Independence, sample size and structural changes

- [ ] Count independent documented events separately from flight, day, airport, notice or airline-event rows.
- [ ] Keep observations from a common disruption together when evaluating generalization to new disruptions.
- [ ] Consider serial dependence, repeated airlines, common providers and the same event affecting several airlines.
- [ ] Do not split near-identical/common-event records randomly across training and test sets.
- [ ] Assess selection, survivorship and reporting bias; public costly events may not represent all episodes.
- [ ] Review changing reporting populations, mergers, seasonality and exceptional pandemic-period operations.
- [ ] Prefer a manageable, understandable set of justified candidates; do not use many parameters just because there are many flight rows.
- [ ] Check multicollinearity/redundancy: C7/E5 aliases, weekday/weekend and overlapping scale/concentration measures. An unstable coefficient is not proof of no importance.

## 6. Validation designs to understand — not a selected design

| Concept | Question it addresses | Limitation / required student verification |
| --- | --- | --- |
| Temporal holdout | Does performance extend to later information than training? | Respect release dates and structural change; a later period sharing the same incident is not necessarily a new independent test |
| Grouped cross-validation | Does withholding a whole relevant group expose overfitting? | Group identity must match the intended generalization; shared provider events may cross airline labels |
| Leave-one-event-out | Can a trained procedure generalize to another independent documented episode? | Requires enough defensibly independent, comparably defined events; very small event counts yield unstable estimates |
| Simple benchmark comparison | Is complexity adding useful predictive information? | Choose/tune benchmarks using training information only, not a final held-out result |
| Sensitivity analysis | Do conclusions depend on plausible definition/data assumptions? | Vary assumptions transparently, not until a desired answer appears; it does not establish causality |
| Residual diagnostics | What structure remains unexplained? | Examine time/entity patterns, bounds, unequal variation and influential cases; a normal-looking plot is not universal validation |

See the author-maintained [forecast evaluation and time-series validation chapter](https://otexts.com/fpp3/toolbox.html). These are educational options; none has been chosen or run for the competition project.

## 7. Metrics to interpret, not numbers to invent

Let `e` be prediction minus observation in an **unrelated practice dataset**. MAE averages absolute errors; RMSE is the square root of the average squared error. Both carry the response's units, and RMSE places more weight on large errors. A result in percentage points is not an error in cancellation counts or days.

| Metric/check | Meaning | Caveat |
| --- | --- | --- |
| MAE | Typical absolute prediction discrepancy | Choice of unit, weighting and population matters |
| RMSE | Error measure more influenced by large deviations | Large-event domination may or may not match the stated purpose |
| R-squared | Variation accounted for relative to its defined reference in a regression setting | Not causal, not accuracy in natural units; may be negative out of sample; GLM pseudo-R-squared is not automatically comparable to OLS R-squared |
| Calibration | Agreement between stated predictions/probabilities and observed outcomes | Needs enough independent evaluation data and appropriate bins/uncertainty; sharp predictions can be miscalibrated |
| Residuals | Observation minus fitted/predicted mean, under the declared convention | For counts, rates and time-dependent data, appropriate residual types and dependence matter |
| Duration validation | Agreement respecting event/censoring information and time scale | Ordinary MAE/RMSE against censored lower bounds is generally invalid; do not pretend censoring times are exact recovery times |
| Interval/tail checks | Coverage and tail behavior at the relevant level | Few independent events provide little evidence about rare extremes |

No metric is reported for this repository because no competition model was fitted. A high in-sample R-squared, low training error or one favorable split does not certify validity.

## 8. Baselines, recovery and financial consistency

- [ ] Define “normal” without using later target data; preserve uncertainty and negative deviations if the signed measure permits them.
- [ ] State recovery criteria, persistence/recrossing rules, time origin, observation resolution and follow-up; do not substitute last observed date for recovery.
- [ ] Separate right censoring, interval censoring and an unknown event start; inspect informative censoring/ascertainment.
- [ ] Check whether cumulative quantities and durations derived from one path are consistent with independently fitted summaries.
- [ ] For financial context, reconcile lost revenue, incremental expense, avoided cost, compensation and claims; avoid counting a transfer twice.
- [ ] Never infer annual failure frequency from selected public events or call conditional severity an annual expected loss.
- [ ] Keep observed outcomes, issuer estimates, legal demands, payments and hypothetical scenarios separately labelled.

## 9. Student review record

`Question/target | source scope | cutoff/horizon | independent-event count and limitations | candidate/assumption | validation design rationale | benchmark | metrics/units | censoring/missingness | leakage checks | sensitivity questions | reviewer/date | unresolved limitation`.

Leave model results and decisions blank. Technical documentation and learning examples do not replace student verification, model choice or student-authored submissions.
