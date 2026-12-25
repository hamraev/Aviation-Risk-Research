<!-- markdownlint-disable-file -->
# Incident evidence and baseline setup

- Reused the ten BTS months and documented targeted acquisition triggers in the [guide](../../../docs/eda_user_guide.md).
- Added two primary-source review leads to the [guide](../../../docs/eda_user_guide.md). Preserved the blank [evidence worksheet](../../../docs/incident_evidence_template.md). No student incident decisions recorded.
- Extended the [aviation runner](../../../scripts/eda/aviation.py) to accept a separate configuration and estimate a pooled same-weekday baseline from explicitly reviewed dates, with reference counts preserved.
- Verification: 86 tests passed, one optional local-pilot check skipped; the CLI help confirmed the configuration option. The baseline was exercised on invented data, not a real event.

### Confirmed Delta pilot

- Used student-confirmed June 21–July 18 reference dates and July 19–31 observation dates, with the filing as evidence of the reported outage start.
- Verified the DL mapping to DOT 19790 and complete coverage: 28 reference carrier-days and 13 observation carrier-days. Ran the primary rule and the two individual sensitivity variants; each confirmed the same recovery start. Kept inputs under ignored data/manual and outputs under ignored reports/eda. The recovery-only mode leaves dashboards unchanged.
- Validation: `python -m pytest -q` returned 86 passed and one optional skip. No causal attribution or fitted model.
