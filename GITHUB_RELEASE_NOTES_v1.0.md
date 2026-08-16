# ICTE-1.0

First frozen public release of the reproducibility artifact for manuscript ICTE-D-26-00482.

## Included

- 740-row audit dataset with stable identifiers.
- Exact 502-row confirmed-security-exploit subset.
- Formula-driven review workbook.
- Versioned annotation codebook and JSON schema.
- Frozen aggregate statistics and reproduction script.
- Source-provenance and decision fields, typed missingness, licenses, and checksums.

## Analysis boundary

The primary failure-mode analysis uses 472 single-cause confirmed exploits. The sensitivity analysis uses the unordered union of labels across all 502 confirmed exploits. The release does not support corpus-wide loss totals, impact rankings, or annual-trend inference because comparable-loss and checked-date coverage are sparse.

Incident labels are single-annotator observations and were not independently relabeled; no inter-rater agreement is claimed. Third-party source text is not redistributed.
