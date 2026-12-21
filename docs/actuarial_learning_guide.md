# Actuarial learning guide — practice before project decisions

20 December 2026. Educational working notes, not an actuarial opinion, competition model or submission. **All numeric examples below are unrelated, explicitly hypothetical practice examples.** No annual airline frequency, monetary loss, mitigation effectiveness, insurance coverage, model performance or scenario result was estimated.

## 1. Exposure, frequency and severity answer different questions

| Concept | Meaning | Unrelated library example / caution |
| --- | --- | --- |
| Exposure | The units/time at risk, defined consistently | Book-years stored, not automatically books damaged or visitors |
| Event frequency | How often defined events occur over the relevant exposure/time | Water-leak episodes per year; do not estimate it from a collection of memorable news reports |
| Conditional severity | Consequence given an event occurred, under the stated scope | Damage cost given a leak; severe publicized leaks need not represent all leaks |
| Aggregate severity/loss | Total consequences across the counted events in a period | Annual total damage; common causes can affect several shelves at once |
| Expected loss | Probability-weighted average under explicit assumptions | A long-run modeled mean, not the guaranteed outcome or the worst case |
| Variability / extreme loss probability | Spread and chance of crossing a specified high threshold | Same mean does not imply equal tail risk; thresholds and units must be stated |
| Risk reduction | Change in underlying frequency/severity/exposure if an action actually changes them | Would require evidence or an explicitly hypothetical scenario |
| Risk transfer | Contractual allocation of specified loss payments | Does not by itself stop leaks or eliminate economic harm |
| Residual risk | What remains after the stated prevention/transfer terms | Uncovered property, interruption, deductibles, exclusions or uncertainty |

For a generic annual total `S = X_1 + ... + X_N`, a familiar teaching identity is $E[S]=E[N]E[X]$ **under appropriate assumptions**, such as identically distributed severities with a common finite mean independent of event count. More generally expected severity can depend on event count, shared conditions or event type. Do not import this identity as a fitted project specification.

### Why conditional incident loss is not annual expected loss

A student may know consequences of selected events without knowing the number of *all* events, quiet exposure periods, detection probability or a stable population. That can describe selected conditional observations; it does not identify annual frequency or annual expected loss. More flights from those same events do not fix missing independent events or selection bias. Duration, cancellation intensity and financial severity also need not be independent.

## 2. Keep economic quantities and perspectives separate

| Quantity | What it represents | Double-counting warning |
| --- | --- | --- |
| Airline financial loss | Stated change in an airline's financial position under a defined basis | Not automatically lost revenue, social welfare loss or a legal claim |
| Lost revenue | Revenue not earned/refunded under the source's definition | Lost revenue is not necessarily lost profit; some related expenses may be avoided |
| Incremental operating expense | Additional expense because of an episode | Fixed quarterly expenses are not automatically incremental costs |
| Avoided expense | Expense not incurred relative to a specified comparison | Do not add it to extra costs; verify whether a source net amount already includes it |
| Customer compensation | Airline-paid cash/benefits under stated terms | Airline payment and passenger receipt are the same transfer from different perspectives; do not add both as new social losses |
| Passenger economic loss | Defined time, expenses or other impacts borne by passengers | A reimbursement can offset out-of-pocket expense; affected bookings and values of time require separate evidence |
| Insurance payment | Actual covered contractual transfer, or a clearly hypothetical policy payment | An indemnity can reduce the insured's retained loss without erasing the underlying damage; premiums and restrictions matter |
| Legal claim | Amount demanded/alleged under a claim | Not proof of incurred cost, settlement, insurance payment or collected recovery |

Before any future calculation students should state perspective, currency/cost year, gross/net basis, reporting entity, geographic scope, estimate versus realized amount, accounting period and transfer treatment. Reconciliations may differ; do not force every source into one total. See [source limitations](data_inventory.md) and [proxy cautions](proxy_candidates.md#economic-benchmark-caution). No financial totals are computed here.

## 3. Uncertainty is not just randomness in a computer

- **Process uncertainty:** genuine variation among future outcomes conditional on assumptions/parameters.
- **Parameter uncertainty:** limited evidence about probabilities, coefficients or distribution parameters; not solved by repeating the same fitted simulation.
- **Residual uncertainty:** variation left after the stated predictors/model; it may already be the modeled process variation, so do not add the same noise twice.
- **Measurement/definition uncertainty:** uncertain timestamps, missing values, source errors and alternative endpoint definitions.
- **Structural uncertainty:** different plausible assumptions about the data-generating process, dependence or omitted factors.

An unknown value is not automatically uniformly distributed, zero, independent or equal to an industry average. A scenario with stipulated values is not an empirical forecast.

## 4. Monte Carlo simulation — educational use, not a requirement

Monte Carlo repeatedly samples from an explicitly specified probability model and summarizes its outputs. It propagates assumed uncertainty; it does not discover that those assumptions are true.

**Unrelated hypothetical game:** suppose a fair die determines whether a library game token breaks: only face 1 produces breakage. An independent stipulated fair coin then selects an invented replacement cost of 10 or 20 play-money units. This *constructed exercise* has a break probability of 1/6 and mean replacement cost 15, so its mean loss is 2.5 play-money units. These are assumed practice rules, not estimated real-world frequencies or costs. No simulations were run.

A practice procedure would draw the die and coin, record zero or the stipulated cost according to those rules, repeat, and compare the simulated mean with the exact practice mean. If fairness or independence were uncertain, those assumptions would require evidence or separate sensitivity questions—not automatic adoption for a real problem.

| Concept | What students should understand before using simulation |
| --- | --- |
| Distribution selection | Match support, measurement process, tails, censoring and evidence; not just the software menu or a convenient curve |
| Parameter uncertainty | Consider evidence-supported parameter variation separately from repeated process draws; do not invent an uncertainty distribution simply because a parameter is unknown |
| Correlated variables | A shared hypothetical “busy session” trigger could affect both breakage and cost. Drawing them independently would erase that stated dependence; no empirical correlation coefficient is implied |
| Serial dependence | Repeated days may share resources, backlog or conditions. Independent daily draws can misstate cumulative and duration uncertainty |
| Scenario analysis | Conditional “what if these assumptions held?”; a scenario need not have an empirically estimated probability |
| Convergence | More draws can stabilize Monte Carlo estimates conditional on the model. For independent finite-variance draws, mean-estimation error commonly shrinks on a square-root-of-draws scale; dependent or heavy-tailed settings need care |
| Sensitivity analysis | Vary documented uncertain inputs/definitions coherently; identify assumptions driving outputs, not settings that produce a desired answer |
| Expected loss | A mean under the specified distribution, not the most likely realized loss |
| Percentile / Value at Risk | A loss quantile: the threshold for the stated cumulative probability, horizon, population and perspective. It is not the worst possible loss or an expected loss |
| Tail Value at Risk / expected shortfall | Average loss in the worst stated tail fraction; for discrete losses, handle ties/probability at the quantile so the correct fraction is averaged. It is not always the same as averaging only values strictly above the quantile |

A million draws from unsupported assumptions remain unsupported. Few independent historical events cannot establish a reliable extreme tail merely because the simulation output looks smooth. No Monte Carlo use is required because another team used it; a simpler transparent exercise or no simulation may better match available evidence and student understanding. Final decisions remain with students.

## 5. Mitigation education — three categories, no project recommendation

The [MTFC resource-library mitigation guide](https://www.mtfchallenge.org/wp-content/uploads/2024/07/1-Risk-Mitigation-Strategies-RL-1-pager.pdf) discusses behavior change, modifying outcomes and insurance. This is an educational reference, not verification of current competition AI/submission rules or proof that any proposed action is effective.

| Category | Unrelated hypothetical library illustration | Evidence question |
| --- | --- | --- |
| Behavior change | A practice policy keeping drinks away from stored books | Does the behavior actually change exposure/frequency, and what burden or recurring cost does it create? |
| Modifying outcomes | A hypothetical protective storage design intended to limit damage | Does it function under the relevant conditions and reduce severity? Intent alone is not measured benefit |
| Insurance | A hypothetical policy transferring specified book-damage payments | Which triggers, exclusions, deductibles, limits and waiting periods actually apply? |

### Costs, avoided loss and timing

Expected avoided loss means the difference between comparable stated scenarios, **conditional on** assumptions about effectiveness and exposure. It is not an observed benefit merely because an intervention was announced. Keep initial implementation cost, recurring maintenance/operating cost, adoption lag, time to positive impact and possible adverse effects separate.

For a **generic educational investment only**, net present value discounts future net benefits and subtracts initial cost:

$$\mathrm{NPV}=-C_0+\sum_{t=1}^{H}\frac{B_t-C_t}{(1+r)^t}.$$

Here `C_0` is initial cost, `B_t` comparable benefits, `C_t` recurring costs, `r` a justified discount rate and `H` the evaluation horizon. None is supplied for the aviation project. A chosen discount rate/horizon is not an empirical finding. ROI definitions vary; students must state numerator, denominator, horizon, discounting and uncertainty rather than compare incompatible percentages.

**Unrelated hypothetical arithmetic:** a storage purchase costs 20 play-money units, with stipulated annual benefit 12 and annual maintenance 2. If those constant amounts held, simple *undiscounted* payback would be two years. That statement ignores discounting, uncertainty, timing within years and whether benefits persist. It is not evidence of any airline mitigation's cost or effect. Break-even and NPV can disagree when their timing assumptions differ.

### Hypothetical insurance terms

For a toy contract **assumed to cover the specified event**, suppose covered loss is 100 play-money units, deductible 20 and maximum payment 50. Under these stipulated terms the payment is 50 and the insured retains 50 before premiums/other costs. This teaches a deductible and payout cap; no actual policy or coverage is claimed.

Real coverage can depend on the precise event definition, exclusions, attachment/aggregation terms, waiting period and claim documentation. A waiting period is not necessarily a money deductible; downtime before a trigger may not be covered. Insurance generally transfers a defined payment risk rather than guaranteeing system recovery. Common-cause losses can affect many insureds simultaneously. Do not invent aviation insurance terms, premiums, paid claims or availability.

## 6. Student learning and decision record

Before writing any submission, students should be able to explain in their own words:

1. Why an exposure denominator, an independent event count and conditional severity differ.
2. Which target is observed versus baseline/endpoint-derived, and what information existed at prediction time.
3. Why source validation is not proxy validity or statistical model validation.
4. Why many observations/simulation draws cannot replace independent events or justify rare-event probabilities.
5. Which financial quantities are expenses, revenue changes, avoided costs, compensation, legal demands and transfers.
6. Which intervention assumptions are supported, hypothetical or unknown, including time to benefit and residual risk.

Record `concept | student's explanation | unrelated worked exercise | source checked | uncertainty / counterexample | student's unresolved decision | reviewer/date`. Leave project estimates and final equations blank. The assistant has not selected a model, incident set, cost function or mitigation strategy.

Further reference: [MTFC resources](https://www.mtfchallenge.org/resources/) and the [Actuarial Standards Board's ASOP No. 56 adoption notice](https://www.actuarialstandardsboard.org/asb-adopts-asop-no-56/) provide educational context about modeling purposes/limitations; they are not a certification of this student project's suitability or compliance. The superficially similar ASB `/asops/modeling/` page is an archived 2013 exposure draft, not the adopted standard, so it is not used as current guidance here.
