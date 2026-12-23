# Product and Workflow Specification

## Objective
Identify source-backed developments that may materially affect companies on the investor's watchlists, surfacing only those with a credible qualitative case for at least 10% upside or downside over 3–6 months.

## Pipeline
1. **Objective analysis:** source-only event extraction; no ticker/watchlist prompt.
2. **Contextual extraction:** positive and negative entity-neutral economic implications.
3. **Event deduplication:** lightweight comparison against previous implications. This starter does not yet maintain a formal event-cluster graph.
4. **Company mapping:** map only after neutral implications exist; require actual exposure evidence.
5. **Threshold gate:** `qualifies`, `does_not_qualify`, or `indeterminate`; no price target or numerical probability.
6. **Report:** materiality, transmission, magnitude rationale, expectations, counterarguments, confirmation and invalidation.
7. **Monitoring:** user records status changes and notes.

## Alert policy
Only `qualifies` appears in Opportunities. Other assessments remain in Research Log. This package has no outbound email or push notification service.

## Data entities
Company, Source, Event, Implication, Catalyst and CatalystUpdate.

## Before wider deployment
Add authentication/tenant isolation, CSRF protection, strict Pydantic validation of model output, formal event-cluster persistence, cross-source evidence aggregation, PDF parsing, official-source adapters, retries/task queue, processing audit trail, backups and security review.
