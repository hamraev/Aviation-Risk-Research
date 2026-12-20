# AI coding assistant instructions

## Research integrity

- Preserve existing research notes. Retain historical observations and label corrections or later updates rather than silently replacing evidence.
- Keep project overview and current feasibility in README.md; source inventory, availability, financial disclosures and limitations in docs/data_inventory.md.
- Keep collection steps in docs/collection_guide.md, variable definitions in docs/data_dictionary.md, and validation results in docs/data_quality.md.
- Log substantive AI assistance in docs/ai_usage_log.md, distinguishing performed work from proposed work and recording verification limits.
- Separate observed flight outcomes, incident attribution, company estimates, legal claims, assumptions and modeled results.
- Do not treat advisories as independent incidents or broad BTS delay categories as technology-outage labels.
- Never invent downloads, missingness statistics, successful joins or validation results. Cite local source material or authoritative references for factual definitions.

## Data and implementation

- Keep raw source contents unchanged under data/raw/{bts,faa,noaa,sec}/. Store derived intermediate and analysis-ready data separately in data/interim/ and data/processed/.
- Use data/manual/ for documented, manually curated records; record provenance and uncertainty for each incident.
- Keep CSV data out of commits. Do not delete local datasets to satisfy this rule.
- Put collection scripts in scripts/download/, checks in scripts/validation/, and shared helpers in scripts/utilities/.
- Add dependencies to requirements.txt only when required by implemented code. Do not claim placeholders are working pipelines.
- Run checks appropriate to each change and document commands, outcomes and remaining gaps. No analysis pipeline or test suite exists yet.
- Do not overwrite raw files or publish remote changes without user authorization.

## MTFC academic-integrity boundary

- This repository supports student work for the 2026–2027 Modeling the Future Challenge. AI work is limited to authorized programming, debugging, data-source discovery, technical documentation and educational support.
- Do not conduct original competition research, select models or conclusions, determine causality, classify historical incidents, write submission text, create submission visuals or synthesize external research for submission.
- Students independently verify sources and data, choose methodology, interpret findings and author submissions. AI-produced technical checks do not substitute for student verification.
- Do not commit, push, untrack files, migrate raw data or redownload existing valid files automatically. Identify references and propose a migration plan before any future move.
- Use Python 3.11+ in an isolated environment. Prefer disk-backed DuckDB for large CSV audits. Preserve raw fields; Parquet is optional derived storage, never a replacement for raw evidence.
- Keep technical reports under ignored logs/. A completed quality check is not a claim that data is fit for a research purpose.

### Setup status correction — 19 December 2026

The earlier statement above that no test suite exists describes the initial scaffold. A technical validator and synthetic-data tests have now been implemented; see README.md and docs/data_quality.md for current results. No statistical analysis pipeline has been implemented.
