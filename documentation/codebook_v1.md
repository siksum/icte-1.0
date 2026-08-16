# ICT Express Incident Dataset Codebook v1.0

Codebook ID: `CB-ICTE-01`  
Version: `1.0`  
Date: 2026-08-13  
Applies to: `ICTE-0001`--`ICTE-0740`  
Issues: `ISSUE-04`, `ISSUE-05`  
Status: frozen public `v1.0` release at <https://github.com/siksum/icte-1.0/releases/tag/v1.0>

## Purpose and release boundary

This codebook defines the incident-level data used to reproduce the ICT Express manuscript. The release may contain incident dates and names, source provenance, inclusion decisions, DeFi category, chain, vulnerability/failure-mode labels, typed loss fields, and aggregate-reproduction scripts.

The planned PMA-detection benchmark is a separate artifact. Transaction roles, trace windows, detection features, negative samples, train/test splits, models, and evaluation code are not part of this ICT Express release unless they are directly required to reproduce a manuscript result.

## Annotation unit and stable identity

- One row represents one bounded incident event, not one source mention, transaction, affected contract, or loss estimate.
- `incident_id` is the immutable stable identifier. Source aliases and corrected names do not create a new identifier.
- Adjacent events with the same protocol name remain separate when date, transaction, affected deployment, or mechanism differs.
- Merging or splitting incidents requires a decision-log entry and a new dataset version.

## Raw and working fields

- `*_original` fields preserve the submitted author snapshot and are never silently overwritten.
- `working_*` fields contain normalized or source-adjudicated values used in analysis.
- Every difference between an original and working field requires `decision_note` plus evidence or a recorded normalization rule.
- Blank, unknown, not applicable, excluded, and unresolved values are distinct states; numeric zero is never used for missingness.

## Date rule

Under `AD-11`, `working_occurrence_date` is the UTC calendar date of the earliest confirmed malicious or unauthorized transaction that initiates the exploit sequence. If no initiating transaction is public, an incident-primary stated event time may be used and typed accordingly. Report publication, discovery, disclosure, recovery, laundering, fund-flow, and PoC fork-block dates are not interchangeable with occurrence date. Unresolved dates remain `pending`, while the original date is preserved.

## Source and confirmation decisions

Do not collapse provenance into one `sourced` Boolean. Record these decisions independently:

1. `candidate_found`: at least one recorded discovery source contains a plausible event candidate.
2. `security_incident_confirmed`: a supported security mechanism is specifically bound to the event.
3. `analysis_eligible`: the event satisfies the declared corpus boundary.
4. `loss_metric_accepted`: the selected comparable-loss value independently satisfies `AN-LOSS-01`.

Source roles are `official`, `on_chain`, `technical`, `primary_social`, `secondary_database`, and `discovery_only`. Authority and use are recorded separately: a broad database can establish source membership without establishing exploit mechanism, date, eligibility, or comparable loss.

An event is a `confirmed_security_exploit` only when the checked evidence supports both:

- an exploit or compromise mechanism, such as a smart-contract defect, price/oracle manipulation, unauthorized privilege or key use, governance abuse, malicious external call, or another security-boundary violation; and
- event binding through an attack transaction, affected address/contract, block record, official protocol attribution, or equivalently specific technical record.

One incident-specific official post-mortem can satisfy the rule. Otherwise, require an on-chain record plus a named technical source, or two mutually consistent named technical sources. Database presence, a loss announcement, or an unattributed social post alone is only a candidate.

## Primary corpus eligibility

Under approved `AD-10`, the v1.0 primary corpus contains confirmed security exploits. The 740-row audit release preserves confirmed, excluded, unsupported, and pending records, while the manuscript's primary frequency analysis uses only rows satisfying all of the following:

- the annotation unit is a bounded incident event;
- `security_incident_confirmed = true`;
- the event falls within the manuscript's declared DeFi scope and observation period;
- it is not a duplicate of another incident row; and
- required analysis fields for the specific analysis are available.

Exclude from the primary confirmed-exploit corpus, while retaining the raw record and a typed exclusion reason:

- ordinary investment, trading, fund-management, or operational loss without a demonstrated security breach;
- depeg, bank run, TVL decline, or market-capitalization erosion without an exploit;
- abandoned projects, scams, and rug pulls outside the declared security-incident boundary;
- vulnerability disclosure or PoC with no observed exploitation; and
- rows whose incident identity or mechanism remains unsupported.

`analysis_eligible` is analysis-specific. A confirmed incident may be eligible for frequency analysis but unavailable for a loss aggregate. Stream Finance (`ICTE-0732`) is retained in the audit release as a typed `confirmed_non_exploit` operational-loss record and excluded from frequency and comparable-loss analyses. Its raw reported value is preserved; it may enter a future confirmed-exploit corpus only if new incident-specific evidence establishes a security breach.

## Category, chain, and mechanism labels

- `defi_category` is a single functional category from the versioned vocabulary.
- `chains` is a non-empty unordered set of normalized chain names when known. Source order has no meaning.
- `root_cause_labels` is a non-empty unordered set drawn from the controlled vocabulary: `Access Control`, `Arbitrary External Call`, `Arithmetic Error`, `Business Logic Flaw`, `Coding Mistake`, `Composability Issue`, `Governance Attack`, `Input Validation`, `Misconfiguration`, `Price Manipulation`, `Reentrancy`, and `Weak Randomness`.
- No first label is a primary cause. A primary-cause field must not be derived from list order.
- Under `AD-08`, the primary failure-mode analysis uses eligible single-label records. The sensitivity analysis uses the unordered union of labels for all eligible records; modes are non-exclusive.
- A label correction requires evidence, a rationale, and a decision-log entry. The current labels were produced by one DeFi-domain lead annotator and were not independently relabeled.

## Loss fields and comparability

The immutable author value is `loss_raw_reported_usd`. A value enters `loss_comparable_usd` only when `loss_metric_accepted = true` and its source, metric type, scope, and any recovery treatment are recorded.

Priority under `AD-09` and `AN-LOSS-01`:

1. source-supported direct net loss borne by the protocol or users (`direct_net_loss_usd`);
2. if unavailable, source-supported attacker net profit (`attacker_profit_usd`), visibly typed;
3. native-token loss only when unit, price source, UTC valuation time, and conversion rule are recorded;
4. market-capitalization, depeg, TVL, and other broader economic effects only in separate typed fields; and
5. typed missingness when metric identity, scope, recovery, or conversion cannot be reconciled.

Never sum overlapping gross outflows, token-price effects, recovery-adjusted values, and attacker profit for one incident. `funds_lost` from a secondary database is provenance evidence, not automatic acceptance into the comparable field.

Allowed loss decision states are `accepted`, `excluded_noncomparable`, `excluded_recovered`, `pending_scope`, `pending_source`, `pending_valuation`, `not_reported`, and `not_applicable`.

## Reliability and uncertainty

The incident labels are single-annotator judgments led by the first author, who conducted the DeFi-domain analysis. The other authors' DID and AI-agent roles do not constitute independent DeFi relabeling. No inter-rater agreement statistic is reported. Reproducibility is supported through the versioned codebook, field-level provenance, explicit decision states, preserved raw values, and release of aggregate-reproduction scripts. Results must be described as observations in this labeled dataset, not independently validated ground truth.

## Versioning and audit rules

- Dataset versions follow semantic versioning. Any incident merge/split, eligibility change, accepted loss change, or analysis-affecting label change increments at least the minor version before acceptance; release candidates use an `-rcN` suffix.
- Every release records file hashes, codebook version, source snapshot identifiers, row count, unique-ID check, schema-validation result, and aggregate-reproduction output.
- The release must preserve excluded and unresolved rows with typed reasons.
- The public repository is <https://github.com/siksum/icte-1.0>; the frozen release is `v1.0` at <https://github.com/siksum/icte-1.0/releases/tag/v1.0>. Author-created data and documentation use CC BY 4.0, and aggregate-reproduction scripts use MIT. GitHub does not assign a DOI, so no DOI is claimed for this release.

## Required limitations in manuscript and response

- no independent second annotator and no inter-rater agreement;
- source groups have different scopes and were used for different roles;
- source membership is not the same as incident confirmation or loss acceptance;
- compound root-cause labels are unordered and non-exclusive;
- comparable-loss coverage and missingness must be reported with every loss result; and
- the ICT dataset release and the later PMA benchmark are separately versioned artifacts.

## v1.0 analysis boundary

- Audit release: 740 stable rows; no row is deleted because it is excluded, unsupported, or pending.
- Primary confirmed-exploit corpus: 502 rows, of which 472 have one root-cause label and 30 have compound unordered labels.
- Pending confirmation: 233 rows retained for later passage-level mechanism/event adjudication.
- Confirmed non-exploit: three rows retained with typed exclusion reasons.
- Unsupported: two rows retained with typed exclusion reasons.
- Loss results: five accepted comparable values are retained in the artifact, but their coverage is insufficient for full-corpus loss totals or impact rankings under approved `AD-12`.
- Temporal results: 477/502 confirmed rows retain `author_snapshot_unverified` dates, so annual-trend inference is not a v1.0 manuscript result under approved `AD-13`.
