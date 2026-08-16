# ICT Express Incident Dataset (ICTE-1.0)

ICTE-1.0 is the reproducibility artifact for the manuscript *When LLM Agents Act On-Chain: A Systematic Cross-Layer Security Analysis across Reasoning, Identity, and Execution* (ICTE-D-26-00482).

## Corpus boundary

- Full audit dataset: 740 stable incident rows (`ICTE-0001` through `ICTE-0740`).
- Primary manuscript corpus: 502 confirmed security exploits.
- Primary failure-mode analysis: 472 single-cause confirmed exploits.
- Sensitivity analysis: unordered union of labels across all 502 confirmed exploits.
- Other audit states: 233 pending confirmation, three confirmed non-exploits, and two unsupported rows.

No audit row is deleted when it falls outside the primary manuscript corpus. Pending rows are not treated as either positive exploits or negative examples.

## Repository contents

- `data/ict_express_incidents_v1.0.json` and `.csv`: full 740-row audit dataset.
- `data/ict_express_confirmed_exploits_v1.0.json` and `.csv`: exact 502-row confirmed-exploit subset.
- `data/ICT_Express_Incident_Dataset_v1.0.xlsx`: formula-driven review workbook.
- `documentation/codebook_v1.md`: annotation, eligibility, date, and loss rules.
- `documentation/release_schema_v1.json`: machine-readable release schema.
- `documentation/final_statistics_v1_0.json`: frozen aggregate results.
- `scripts/analyze_confirmed_corpus.py`: aggregate-reproduction script.
- `scripts/validate_public_release.py`: structural and checksum validator.
- `SHA256SUMS`: checksums for the frozen public files.

## Evidence limitations

- Incident labeling was led by one DeFi-domain researcher and was not independently relabeled. No inter-rater agreement is claimed.
- Only 5 of the 502 confirmed records satisfy the comparable-loss policy. Corpus-level loss totals, impact rankings, and frequency-impact composite scores are not supported results.
- Only 25 of the 502 confirmed records have a checked occurrence-date basis. Annual-trend inference is not a supported result.
- Third-party article, database, report, and social-media text is not redistributed. URLs, transaction identifiers, citations, and bounded provenance metadata are retained for auditability.
- Current source-linked URLs are not represented as the exact links used during the original collection unless a contemporaneous author record survives.

## Validation

From the repository root, run:

```bash
python3 scripts/validate_public_release.py
```

The validator checks the 740-row audit sequence, the exact 502-row confirmed subset, CSV/JSON agreement, approved status counts, and all checksums in `SHA256SUMS`.

To reproduce the count-only confirmed-corpus statistics, run:

```bash
python3 scripts/analyze_confirmed_corpus.py
```

The script writes its JSON and Markdown results under `reproduced_results/` without modifying the frozen release files.

## Licenses

Author-created data, codebook, schema, and documentation are licensed under CC BY 4.0; see `LICENSE-DATA.md`. Aggregate-reproduction and validation scripts are licensed under the MIT License; see `LICENSE-CODE`.

## Citation and versioning

Use the frozen GitHub tag and Release `v1.0` and cite the metadata in `CITATION.cff`. The public repository is <https://github.com/siksum/icte-1.0>, and the frozen Release is <https://github.com/siksum/icte-1.0/releases/tag/v1.0>. GitHub does not assign a DOI, so no DOI is claimed for this release. If a DOI-bearing archive is added later, it must preserve the identity and contents of this `v1.0` release.

The later PMA detection benchmark is outside this release. It will be separately versioned and will cite ICTE-1.0 rather than overwrite it.
