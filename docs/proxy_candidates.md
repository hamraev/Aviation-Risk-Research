# Proxy candidates — measurement questions, not validated predictors

20 December 2026. Working education/source documentation. **No proxy has been empirically validated or selected for this project.** Sources, current local coverage, exact field definitions and reporting lags are inherited from the linked source cards in [feature inventory](feature_inventory.md#shared-source-cards-urls-coverage-retrieval-and-local-availability). No new data or proxy values were produced.

## Evidence labels and validation gate

- **Direct measurement:** directly records the defined observable, not necessarily the desired latent construct. Monthly transported passengers directly measure a source aggregate, not booked passengers on a cancelled flight.
- **Externally supported proxy:** credible external empirical evidence supports a substitution in a comparable population/time/measurement setting. **No candidate here is assigned this label.** A plausible mechanism, source availability or vendor marketing is not enough.
- **Plausible but unvalidated proxy:** a testable rationale exists, but measurement correspondence and practical usefulness have not been established.
- **Weak proxy:** available measurements are materially removed from the construct, with large scope/timing/meaning gaps.
- **Unsupported assumption:** no adequate measurement/validation evidence establishes the substitution. Keep the construct unknown rather than turn an assumption into a numeric column.

For every candidate students must separately verify: target construct; source/field/units; same-time reference measurement; population and entity linkage; missingness; temporal availability; expected failure cases; confounders; out-of-sample agreement/calibration; and whether evidence applies to the intended use. A correlation—even if later measured—does not establish causality or interchangeability. Do not claim a proxy is highly correlated without the relevant empirical evidence.

## P1 — Reserve aircraft availability

- **Unavailable construct / observable candidate:** serviceable aircraft immediately usable as reserves versus distinct historical operating `Tail_Number` or reported activity (`AirTime`, `ActualElapsedTime`, status/date/carrier; S1). S2 aircraft-type aggregates do not identify reserve tails.
- **Untested rationale:** observed operating scale might describe the size of an operation; that does not establish spare capacity.
- **Failure, confounding and error:** aircraft can be unavailable, at another airport, internationally deployed or incompatible with a route. Missing tails, swaps, maintenance, fleet mix and seasonal schedules create measurement error. Busy observed tails can coexist with few reserves.
- **Timing / required validation:** historical window AND publication must precede cutoff. Validation would require authorized, contemporaneous serviceability/location/reserve records, not just total fleet counts; not present here.
- **Evidence / student decision:** **Weak proxy** for reserves; direct only for the narrowly defined count of observed tails. Do not infer reserves by subtracting observed tails from an unverified fleet total. Keep reserve availability unknown unless independent evidence supports it.

## P2 — Crew availability

- **Unavailable construct / replacement:** qualified, rested, located and assignable crews at the relevant time. **No defensible public replacement verified.** P-5.2 `PILOT_FLY_OPS`/other personnel expense fields (S7) are accounting amounts, not crew availability.
- **Rationale and why it fails:** spending/headcount could describe organizational scale, but neither locates on-call crews or supplies qualifications/duty limits. Pay scales, contracts, outsourcing, seniority and schedules confound any attempted substitution.
- **Timing / validation:** contemporaneous authorized crew-roster, reserve, qualification and duty-status records would be needed. Retrospective expense publication is too coarse and late for a real-time availability claim.
- **Evidence / student decision:** treating expense or size as usable crews is an **Unsupported assumption**. Document the missing construct; do not invent staffing counts or classify days as crew-shortage incidents.

## P3 — Operational flexibility

- **Construct / candidate:** capacity to adapt a disrupted operation versus historical frequency, spacing or observed rotation gaps (`FlightDate`, `Origin`, `Dest`, CRS times, `Tail_Number`; S1; monthly departures S2).
- **Untested rationale:** these describe schedule structure that might constrain or permit alternatives; they do not directly measure resources that can be reassigned.
- **Failure, confounding and error:** passenger demand, slot/runway limits, crew rules, international legs, swaps, incomplete rotations and airport clocks affect the same measures. A large gap may mean maintenance, not flexibility; frequent service may already be full.
- **Timing / validation:** use only genuine prior schedules/history released by cutoff. Actual post-event tail assignments can leak operational changes. Validation needs independent usable-resource/feasible-rescheduling evidence, not a circular comparison to the same recovery target.
- **Evidence / student decision:** **Plausible but unvalidated proxy** for a precisely narrowed flexibility construct; full flexibility remains unmeasured. Students must state scope, target and counterexamples before using any replacement.

## P4 — Passenger rebooking capacity

- **Construct / candidate:** seats on actually bookable acceptable itineraries versus S2 `SEATS`, `PASSENGERS`, service class, route and month, or source-derived historical frequency/load measures.
- **Untested rationale:** capacity and service breadth provide context for options, not live inventory.
- **Failure, confounding and error:** monthly transported passengers differ from booked passengers; connection timing, partner agreements, fare/restriction rules, other demand and simultaneous outages can remove apparent alternatives. Subtracting monthly aggregates does not produce free seats at a particular time.
- **Timing / validation:** a month-end released aggregate cannot be treated as incident-time information. Actual validation needs time-stamped bookable seat/itinerary or authorized booking records at the relevant cutoff; not available locally.
- **Evidence / student decision:** **Weak proxy** for live rebooking capacity. These fields are direct aggregate capacity/traffic observations only. Do not label them displaced-passenger counts or confirmed rebooking opportunities.

## P5 — Network vulnerability / geographic reach

- **Construct / candidate:** susceptibility to disruption versus past airport/route concentration, geographic footprint or route connectivity descriptors (S1/S2 route, airport, carrier and schedule fields).
- **Untested rationale:** concentration describes structural reliance; a structural descriptor is not demonstrated vulnerability to a particular technology failure.
- **Failure, confounding and error:** business model, geography, market demand, network scale, airport capacity and the unobserved technology architecture differ. More airports with cancellations does not prove those airports were affected by the same cause. A direct route does not establish a feasible connection.
- **Timing / validation:** freeze a pre-cutoff scope and release vintage; selecting “affected” airports using future cancellations can leak the target and impose attribution. Validation would need independent exposure/system-dependency and student-verified incident evidence.
- **Evidence / student decision:** **Plausible but unvalidated proxy** for a narrowly specified network construct, not an incident classifier or causal explanation. Students choose any index/weighting; none is specified here.

## P6 — Recovery preparedness

- **Construct / candidate:** tested preparedness before the event versus public contingency-plan or upgrade statements (S5 source text, publication/implementation dates). No structured readiness scale exists locally.
- **Untested rationale:** an implemented procedure could indicate some preparation, but a press release only measures what was disclosed.
- **Failure, confounding and error:** publicity, firm size, regulation, disclosure practices, mixed implementation status and undisclosed failures can dominate the apparent signal. Counting announcements does not measure training or successful drills.
- **Timing / validation:** post-event plans cannot be pre-event predictors. Validation requires dated implementation/testing/audit evidence relevant to the actual operation. Independent readiness evidence is not present here.
- **Evidence / student decision:** interpreting announcements as quantitative preparedness is an **Unsupported assumption** without further evidence. A documented statement can be retained as narrative context; do not fabricate readiness scores.

## P7 — Technology redundancy / alternative scheduling capability

- **Construct / candidate:** genuinely usable, independent fallback capability versus explicit source statements about backups/activation and scheduling tools (S5). Airline size, IT expense and product purchases are not direct replacements.
- **Untested rationale:** a reported fallback may exist; its capacity, independence and availability at the critical time may still be unknown.
- **Failure, confounding and error:** shared dependencies, dormant/untested systems, version differences, insufficient surge capacity and partial activation break the equivalence. “Not mentioned” is not “none.” An activation attempt is not successful restoration.
- **Timing / validation:** source availability, implementation time and actual activation time must be kept separately. Authorized technical/audit/activation records would be required; not collected here.
- **Evidence / student decision:** numerical redundancy inferred from expense, fleet or narrative counts is an **Unsupported assumption**. Explicit source statements are direct measurements of a *reported statement*, not validated capability or mitigation effectiveness.

## P8 — Operational resilience / previous recovery experience

- **Construct / candidate:** ability to sustain/recover service versus source-defined historical reliability, variability or student-verified earlier recovery records (S1 outcome fields and S5 narrative evidence).
- **Untested rationale:** prior performance can describe history; it does not isolate preparedness or future response to another system failure.
- **Failure, confounding and error:** incident severity, weather, schedules, business model, common providers, reporting changes and which incidents were public can differ. Using the outcome itself to label “resilience” then predict that outcome is circular.
- **Timing / validation:** only earlier events/information may enter history. Consistent endpoint definitions, independent event grouping and genuinely future evaluation data would be needed; no such empirical validation was performed.
- **Evidence / student decision:** **Plausible but unvalidated proxy**, conditional on a defined construct and comparable records. No annual incident rate or resilience score may be inferred from a convenience sample.

## P9 — Congestion from traffic volume

- **Construct / candidate:** queuing/demand relative to usable capacity versus ORD `total_operations`/dictionary `TOTAL` or S1/S2 flight counts.
- **Untested rationale:** activity describes one component of traffic conditions, not the demand/capacity balance itself.
- **Failure, confounding and error:** a shutdown can reduce operations while queues grow; weather reduces capacity; airports and reporting populations differ. Facility movements are not an airline's scheduled departures.
- **Timing / validation:** same-day realized traffic can overlap the target or become known only later. Independent capacity/queue records and matching time/geographic coverage would be needed; the local ORD daily totals alone cannot validate the construct.
- **Evidence / student decision:** **Weak proxy** for congestion, direct only for its source-defined traffic count. Do not recode low traffic as low disruption.

## Economic benchmark caution

The [A4A block-minute benchmark](https://www.airlines.org/dataset/u-s-passenger-carrier-delay-costs/) and S7 quarterly expenses are contextual source measures, not validated incremental incident-cost functions. Flight phase, fixed versus marginal expense, avoided expense, customer compensation and affected bookings differ. A cost assumption or quote must be labelled hypothetical or source-reported, not an observed loss or insurance payment. No economic proxy, coefficient or monetary total is calculated here.

## Student proxy-review worksheet

`Proxy ID | exact construct | observable/units | original URL/fields | as-of timestamp | predicted direction as a hypothesis | counterexamples | confounders | measurement error | independent validation evidence | agreement/calibration check | missingness rule | evidence label | student decision/date`.

Leave evidence, scores and empirical measures blank until verified. A legitimate result of this worksheet is **“no defensible replacement verified; retain the limitation.”**
