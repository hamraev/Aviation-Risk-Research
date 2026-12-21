# Modeling concepts — unrelated practice, not a competition specification

20 December 2026. Educational working notes. **None of the families below is recommended, fitted or selected for the project.** The students supplied the candidate outcomes; they independently choose their definitions, variables and methodology. No coefficients, aviation feature values, performance results or final competition equations were generated.

## 1. The three outcomes are related, but not interchangeable

In the project vocabulary, daily cancellation rate describes a day's share, cumulative excess cancellations describes an accumulated *count relative to a baseline*, and recovery duration describes *time until an explicitly defined endpoint*. This is a conceptual distinction, not a claim that a defensible baseline or recovery endpoint is already available.

**Unrelated hypothetical library exercise:** let `n_t` be books due on day `t`, `c_t` the number returned late and `b_t` a hypothetical expected late count under a stated normal baseline. For this exercise only:

- A daily share is `c_t / n_t` when `n_t > 0`; a zero denominator is undefined, not a zero rate.
- A signed cumulative deviation is the sum of `c_t − b_t` across the specified days. Negative days can offset positive days. Summing positive parts defines a different measure; do not switch silently.
- Time to a separately defined service-restoration endpoint is a duration, not a fraction or count.

If 20 books are due and 4 late on one day, the hypothetical share is 0.20. If the next day has 10 due and none late, a **purely assumed practice baseline** of 10% gives expected counts of 2 and 1 and signed deviations of 2 and −1: total signed deviation 1 book. These invented numbers are not airline observations, estimates or a proposed project baseline.

### Are three separate regressions necessary?

**Not logically necessary.** Given a complete outcome path, compatible exposures, an independently supplied baseline and an explicit endpoint rule, some aggregate/duration measures can be derived. They need not each receive an unrelated regression. Conversely, a model for a daily mean alone does not automatically provide a distribution for a cumulative count or a recovery time.

A duration obtained by applying a rule to the *expected path* need not equal the expected duration obtained from *random paths*. Temporal dependence, baseline uncertainty, endpoint ambiguity and censoring matter. Separate models can also give mutually inconsistent answers. These are educational trade-offs; neither “one model” nor “three models” is selected here.

## 2. Notation and interpretation

Below `Y` is a generic library/practice response, `x` a vector of predictors known at the declared cutoff, `β` coefficients, `ε` unexplained variation, `μ` a conditional mean, and `T` a positive repair duration. Predictors are not necessarily independent of one another. A statistical coefficient is a conditional association under a model, not proof of an intervention's causal effect.

### Family 1: proportions and rates

| Concept | Generic teaching notation / purpose | Assumptions and required data | Interpretation, advantages and limits |
| --- | --- | --- | --- |
| Multiple linear regression | $Y=\beta_0+x^\top\beta+\varepsilon$; explain variation in a numeric response | Meaningful unit and target; correctly specified conditional mean; dependence/heteroskedasticity addressed. Classical inference needs additional conditions | A coefficient describes a conditional mean change per predictor unit. Simple/interpretable, but rate predictions can leave [0,1]. Normal errors are not required just to define OLS; inference/interval assumptions still matter |
| Logistic regression | $p(x)=1/(1+e^{-(\beta_0+x^\top\beta)})$; binary-event probability | Binary labels, known cutoff, appropriate conditional mean; sparse outcomes/separation and dependent observations require care | Coefficients are on log-odds scale, not percentage-point changes. Bounded probabilities; not automatically a valid likelihood for an arbitrary continuous percentage |
| Binomial regression | $C\mid n,x\sim\mathrm{Binomial}(n,p(x))$; successes out of known trials | Integer successes/trials; valid exposure denominator. Simple binomial variation assumes common conditional trial probability and conditional independence, or needs a justified alternative for extra variation | Separates count/exposure from probability; small and large denominators have different information. Correlation/heterogeneity can cause overdispersion; a “rate” without its denominator loses information |
| Fractional response regression | $E(Y\mid x)=p(x)$ for $0\leq Y\leq1$; conditional mean of a fraction | Meaningful fractional response, mean specification and appropriate variance/dependence treatment; not an invented binomial sample size | Allows fractional observations including endpoints in suitable formulations. Does not give a true count likelihood merely because a logit link is used; robustness and sample size still matter |
| Panel data concepts | Repeated units over dates, potentially unit/time effects | Unit/date identifiers, sufficient within-unit information, reporting comparability and dependence-aware evaluation | Can separate persistent unit differences conceptually; fixed/random effects introduce assumptions and complexity. More rows from one unit/event are not more independent events |
| Time-dependent predictors | $x(t)$ describes what is known at each forecast/update time | Time-stamped observations AND source-release vintages; explicit update protocol | Supports a changing information set. A future measurement, whole-period average or eventual duration cannot be backdated into an earlier forecast |

**Practice:** distinguish “is this book late?” from “how many of today's `n` books are late?” and “what fraction of a collection is unavailable?”. The similar-looking percentages do not force identical sampling assumptions.

**Actuarial relevance:** exposure and probability must be separated before interpreting rates. None of these families supplies an incident-frequency estimate from selected public events.

**Family-specific checks to learn:** inspect rate bounds and calibration, denominators, extra-binomial variation, residual/time/entity patterns and independence of the evaluation units. For linear predictions, investigate boundary violations instead of silently clipping them. None of these checks was run against a competition model.

### Family 2: counts and cumulative impact

| Concept | Generic teaching notation / purpose | Assumptions and data | Advantages, disadvantages and validation |
| --- | --- | --- | --- |
| Baseline/observed-versus-expected | Practice deviations `c_t − b_t`, accumulated over a stated window | Counterfactual baseline definition, compatible denominators and complete observation window; baseline built without using future target information | Makes the comparison transparent. Baseline choice and negative deviations change meaning; deviation is not automatically attributable harm |
| Poisson regression | $C\mid x\sim\mathrm{Poisson}(\mu)$; often $\log\mu=\beta_0+x^\top\beta$ | Nonnegative counts; simple conditional variance equals conditional mean. Different exposures need a justified exposure/offset treatment | Positive expected counts and interpretable multiplicative relationships; cannot assume the mean–variance restriction or observation independence is adequate |
| Negative binomial regression | A common NB2 form has $\operatorname{Var}(C\mid x)=\mu+\alpha\mu^2$, $\alpha>0$ | Counts plus sufficient data to assess extra variation and chosen parameterization | Can represent overdispersion, but does not automatically fix serial dependence, missing events, causal confounding or incorrect denominators |
| Aggregating dependent counts | Total variance includes covariance terms, not just separate variances | Joint/temporal relationships, not only daily marginal predictions | A realistic cumulative uncertainty statement needs dependence and baseline uncertainty; naive independent daily draws can distort it |

**Practice:** compare library days with different numbers of books due. A day with more late books can still have a smaller late share. A sum of signed deviations can be negative and is not an ordinary nonnegative Poisson count. Do not fit a count family to such a sum without considering its support and meaning.

Poisson/negative-binomial counts are not upper-bounded by a known number of trials. Late books among a fixed `n` have an upper bound, so a count family is not automatically appropriate merely because the response is an integer. An unrelated teaching example for an unbounded count is the number of new library help-desk requests during open hours. Students should examine exposure, dispersion, excess zeros, dependence and predictive calibration before considering any count family; no such assessment is supplied for the aviation data.

**Actuarial relevance:** the number of affected items and severity conditional on an episode are not the same as the frequency of the episodes themselves. Do not double-count daily and cumulative representations of the same consequences.

### Family 3: duration and time to an endpoint

| Concept | Generic teaching notation / purpose | Assumptions/data and interpretation | Advantages, limits and checks |
| --- | --- | --- | --- |
| Time-to-event / survival | $S(t)=P(T>t)$ for a library-equipment repair duration | Explicit origin, endpoint, time units and follow-up. Survival means the defined endpoint has not yet occurred, not that the service is functioning | Handles incomplete follow-up when correctly encoded. A “normal operation” statement and physical repair endpoint are different constructs |
| Accelerated failure time | $\log T=\beta_0+x^\top\beta+\sigma\varepsilon$ | Positive times, specified error/distribution and censoring treatment | Coefficients scale time in the stated parameterization, not necessarily a hazard ratio. Check software parameterization; no distribution is chosen here |
| Weibull teaching family | $S(t)=\exp[-(t/a)^k]$, $a,k>0$ | Defined positive duration; shape/scale and censoring assumptions | Flexible monotone hazard shapes; not a universal recovery law and cannot represent every duration pattern. Small samples may not distinguish alternatives |
| Exponential teaching family | $S(t)=e^{-\lambda t}$, $\lambda>0$ | Constant conditional event hazard; memoryless duration model | Simple special case of Weibull with shape 1. “Simple” does not justify constant hazard; an exponentially decaying backlog curve is a different modeling object |
| Censoring | Right: endpoint not yet observed; interval: endpoint occurs between observations; left: endpoint already occurred before its observation bound | Preserve event/censoring indicator and bounds. Unknown start is a separate origin/ascertainment problem; not automatically ordinary right censoring | Do not record the last observation day as the recovery day. Daily observations may only bound a continuous duration |

**Practice:** a library scanner is still being repaired at closing. “More than four hours” is not an exact four-hour repair. If restoration is only checked twice, the endpoint may be interval-censored. Evaluate whether follow-up loss depends on severity; “non-informative censoring” is an assumption, not guaranteed by software.

**Actuarial relevance:** duration can affect severity and exposure, but a duration distribution alone supplies neither annual incident frequency nor a financial-loss model.

**Family-specific checks to learn:** verify censoring/origin coding, distribution/parameterization sensitivity and interval predictions using methods compatible with censored observations. Assess whether the endpoint can recur and whether daily follow-up only bounds its time. No ordinary error metric should treat an incomplete repair as an exact endpoint.

## 3. What to validate before considering any family

Use [the validation checklist](model_validation_checklist.md). Students must define the question, unit, prediction cutoff, baseline and endpoint; verify relevant independent observations; account for denominators, missingness, source lag, grouping and structural changes; and explain uncertainty. MAE/RMSE, calibration, residuals and survival-aware checks answer different questions. No model is preferred based on an in-sample R-squared or because it appeared in a prior winning project.

## 4. Student decision worksheet — deliberately blank

| Decision | Student definition / evidence |
| --- | --- |
| Descriptive, prediction or intervention question? | — |
| Observation unit and intended information cutoff? | — |
| Target numerator/denominator or duration origin/endpoint? | — |
| Baseline and compatible calendar/reporting scope? | — |
| Direct target versus derived summary; why another model would add information? | — |
| Independent events and available evaluation data? | — |
| Selected family, assumptions, alternatives and why understandable? | — |

No answer to this worksheet is supplied by the assistant.

## Educational references

- [statsmodels GLM family documentation](https://www.statsmodels.org/stable/glm.html): reference definitions, not a recommendation to install or use the package.
- [Stata fractional-response manual](https://www.stata.com/manuals/rfracreg.pdf): fractional conditional-mean formulations; no Stata dependency needed.
- [R survival regression documentation](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/survreg.html): AFT and parameterization reference, not an implementation request.
- [NIST exponential](https://www.itl.nist.gov/div898/handbook/apr/section1/apr161.htm) and [Weibull](https://www.itl.nist.gov/div898/handbook/apr/section1/apr162.htm): general lifetime-distribution formulas, not evidence that airline recovery follows either distribution.
