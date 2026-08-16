#!/usr/bin/env python3
"""Recompute count-only statistics for the substantively confirmed RC corpus.

This script does not change confirmation or eligibility decisions. It prepares
the frequency-only alternative required if the author selects the confirmed-
exploit subset as the manuscript's primary empirical corpus.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_INPUT = ROOT / "data/ict_express_incidents_v1.0.json"
INTERNAL_INPUT = (
    ROOT
    / "outputs/ict-express-major-revision/release-v1.0/ict_express_incidents_v1.0.json"
)
DEFAULT_INPUT = PUBLIC_INPUT if PUBLIC_INPUT.is_file() else INTERNAL_INPUT
DEFAULT_OUTPUT_DIR = ROOT / ("reproduced_results" if PUBLIC_INPUT.is_file() else "analysis")


CAUSE_TO_MODES = {
    "Business Logic Flaw": ("FM-1",),
    "Price Manipulation": ("FM-1", "FM-4"),
    "Access Control": ("FM-2", "FM-3"),
    "Input Validation": ("FM-2",),
    "Reentrancy": ("FM-4",),
    "Arithmetic Error": ("FM-1",),
    "Misconfiguration": ("FM-2", "FM-3"),
    "Arbitrary External Call": ("FM-3",),
    "Coding Mistake": ("FM-1",),
    "Governance Attack": ("FM-2", "FM-3"),
    "Composability Issue": ("FM-1", "FM-4"),
    "Weak Randomness": ("FM-1",),
}
MODES = ("FM-1", "FM-2", "FM-3", "FM-4")
SIX_PRIORITY_CAUSES = (
    "Business Logic Flaw",
    "Price Manipulation",
    "Access Control",
    "Input Validation",
    "Reentrancy",
    "Arithmetic Error",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
    )
    parser.add_argument(
        "--json-output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR / "confirmed_corpus_statistics_v1.json",
    )
    parser.add_argument(
        "--report-output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR / "confirmed_corpus_statistics_v1.md",
    )
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def modes(row: dict[str, Any]) -> set[str]:
    return {
        mode
        for cause in row["root_cause_labels"]
        for mode in CAUSE_TO_MODES[cause]
    }


def count_table(counter: Counter[str], denominator: int) -> list[dict[str, Any]]:
    return [
        {
            "label": label,
            "count": count,
            "percent": round(100 * count / denominator, 1),
        }
        for label, count in sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    ]


def failure_modes(rows: list[dict[str, Any]]) -> dict[str, Any]:
    counter: Counter[str] = Counter()
    for row in rows:
        counter.update(modes(row))
    return {
        "denominator": len(rows),
        "modes": {
            mode: {
                "count": counter[mode],
                "percent": round(100 * counter[mode] / len(rows), 1),
            }
            for mode in MODES
        },
        "note": "Modes are non-exclusive; percentages need not sum to 100%.",
    }


def main() -> int:
    args = parse_args()
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.report_output.parent.mkdir(parents=True, exist_ok=True)
    rows = json.loads(args.input.read_text(encoding="utf-8"))
    if len(rows) != 740:
        raise SystemExit(f"Expected 740 release-candidate rows, found {len(rows)}")

    unknown = sorted(
        {
            cause
            for row in rows
            for cause in row["root_cause_labels"]
            if cause not in CAUSE_TO_MODES
        }
    )
    if unknown:
        raise SystemExit(f"Unmapped root-cause labels: {unknown}")

    confirmed = [
        row for row in rows if row["confirmation_status"] == "confirmed_security_exploit"
    ]
    single = [row for row in confirmed if len(row["root_cause_labels"]) == 1]
    compound = [row for row in confirmed if len(row["root_cause_labels"]) > 1]
    if len(single) + len(compound) != len(confirmed):
        raise SystemExit("Confirmed record without a root-cause label")

    confirmation_states = Counter(row["confirmation_status"] for row in rows)
    eligibility_states = Counter(row["analysis_eligibility"] for row in rows)
    root_union = Counter(
        cause for row in confirmed for cause in set(row["root_cause_labels"])
    )
    root_single = Counter(row["root_cause_labels"][0] for row in single)
    categories = Counter(row["defi_category"] for row in confirmed)
    chain_memberships = Counter(chain for row in confirmed for chain in set(row["chains"]))
    years = Counter(row["working_occurrence_date"][:4] for row in confirmed)
    date_bases = Counter(row["date_basis"] for row in confirmed)
    cross_chain = sum(len(set(row["chains"])) > 1 for row in confirmed)

    accepted_loss_rows = [row for row in confirmed if row["loss_metric_accepted"]]
    accepted_losses = sorted(row["loss_comparable_usd"] for row in accepted_loss_rows)
    accepted_total = sum(accepted_losses)
    accepted_median = None
    if accepted_losses:
        middle = len(accepted_losses) // 2
        accepted_median = (
            accepted_losses[middle]
            if len(accepted_losses) % 2
            else (accepted_losses[middle - 1] + accepted_losses[middle]) / 2
        )

    primary_fm = failure_modes(single)
    sensitivity_fm = failure_modes(confirmed)

    overlaps = {
        "FM-1_and_FM-4": sum({"FM-1", "FM-4"}.issubset(modes(row)) for row in single),
        "FM-2_and_FM-3": sum({"FM-2", "FM-3"}.issubset(modes(row)) for row in single),
    }
    overlaps["either_pair_union"] = sum(
        {"FM-1", "FM-4"}.issubset(modes(row))
        or {"FM-2", "FM-3"}.issubset(modes(row))
        for row in single
    )

    priority_counts = {cause: root_single[cause] for cause in SIX_PRIORITY_CAUSES}
    maximum = max(priority_counts.values())
    minimum = min(priority_counts.values())
    frequency_only_ranking = [
        {
            "rank": rank,
            "root_cause": cause,
            "count": count,
            "percent_of_single_cause_confirmed": round(100 * count / len(single), 1),
            "min_max_frequency": round((count - minimum) / (maximum - minimum), 3),
        }
        for rank, (cause, count) in enumerate(
            sorted(priority_counts.items(), key=lambda item: (-item[1], item[0])), start=1
        )
    ]

    output = {
        "analysis_id": "AN-CONFIRMED-01",
        "status": "frozen_primary_corpus_count_analysis",
        "purpose": (
            "Frequency-only manuscript values for the AD-10/12/13-approved "
            "confirmed-security-exploit primary corpus."
        ),
        "input": {"path": str(args.input), "sha256": sha256(args.input)},
        "candidate_snapshot": {
            "rows": len(rows),
            "confirmation_states": dict(sorted(confirmation_states.items())),
            "eligibility_states": dict(sorted(eligibility_states.items())),
        },
        "confirmed_corpus": {
            "rows": len(confirmed),
            "single_cause_rows": len(single),
            "compound_cause_rows": len(compound),
            "cross_chain_rows": cross_chain,
            "cross_chain_percent": round(100 * cross_chain / len(confirmed), 1),
            "years": dict(sorted(years.items())),
            "date_basis_counts": dict(sorted(date_bases.items())),
            "root_cause_unordered_union": count_table(root_union, len(confirmed)),
            "root_cause_single_only": count_table(root_single, len(single)),
            "categories": count_table(categories, len(confirmed)),
            "chain_memberships": count_table(chain_memberships, len(confirmed)),
            "primary_failure_modes_single_cause": primary_fm,
            "sensitivity_failure_modes_unordered_union": sensitivity_fm,
            "primary_pair_overlaps": {
                **overlaps,
                "either_pair_union_percent": round(
                    100 * overlaps["either_pair_union"] / len(single), 1
                ),
            },
            "frequency_only_six_cause_ranking": frequency_only_ranking,
            "accepted_comparable_loss": {
                "rows": len(accepted_loss_rows),
                "coverage_percent": round(100 * len(accepted_loss_rows) / len(confirmed), 4),
                "total_usd": accepted_total,
                "median_usd": accepted_median,
                "incident_ids": [row["incident_id"] for row in accepted_loss_rows],
                "warning": "Too sparse for full-corpus loss totals or impact ranking.",
            },
        },
    }

    args.json_output.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    fm_primary = primary_fm["modes"]
    fm_sensitivity = sensitivity_fm["modes"]
    report = [
        "# Confirmed-Corpus Frequency Statistics",
        "",
        "Status: `frozen_primary_corpus_count_analysis`  ",
        "Analysis ID: `AN-CONFIRMED-01`",
        "",
        "This report does not change any row-level confirmation decision. It provides the "
        "count-only manuscript values for the author-approved confirmed-exploit primary corpus.",
        "",
        "## Corpus",
        "",
        f"- Candidate snapshot: {len(rows)} rows.",
        f"- Confirmed security exploits: {len(confirmed)} rows.",
        f"- Single-cause confirmed records: {len(single)}.",
        f"- Compound-cause confirmed records: {len(compound)}.",
        f"- Cross-chain confirmed records: {cross_chain} ({100 * cross_chain / len(confirmed):.1f}%).",
        f"- Date basis: {date_bases['initiating_attack_tx_utc']} initiating-transaction UTC, "
        f"{date_bases['incident_primary_utc']} incident-primary UTC, and "
        f"{date_bases['author_snapshot_unverified']} author-snapshot unverified.",
        "- Because most confirmed rows still have unverified dates, annual trend claims are "
        "not accepted manuscript results.",
        "",
        "## Failure modes",
        "",
        "| Mode | Primary single-cause | Primary % | Unordered-union sensitivity | Sensitivity % |",
        "|---|---:|---:|---:|---:|",
    ]
    for mode in MODES:
        report.append(
            f"| {mode} | {fm_primary[mode]['count']} | {fm_primary[mode]['percent']:.1f} | "
            f"{fm_sensitivity[mode]['count']} | {fm_sensitivity[mode]['percent']:.1f} |"
        )
    report.extend(
        [
            "",
            "Modes are non-exclusive. The primary denominator is the single-cause confirmed "
            "subset; sensitivity uses the unordered union of labels in all confirmed rows.",
            "",
            "## Frequency-only six-cause ranking",
            "",
            "| Rank | Root cause | Count | % of single-cause confirmed | Min-max frequency |",
            "|---:|---|---:|---:|---:|",
        ]
    )
    for item in frequency_only_ranking:
        report.append(
            f"| {item['rank']} | {item['root_cause']} | {item['count']} | "
            f"{item['percent_of_single_cause_confirmed']:.1f} | "
            f"{item['min_max_frequency']:.3f} |"
        )
    report.extend(
        [
            "",
            "## Loss boundary",
            "",
            f"Only {len(accepted_loss_rows)} confirmed rows have accepted comparable loss "
            f"({100 * len(accepted_loss_rows) / len(confirmed):.4f}% coverage). This remains "
            "insufficient for root-cause loss totals, concentration statistics, or an "
            "impact-normalized priority ranking.",
            "",
        ]
    )
    args.report_output.write_text("\n".join(report), encoding="utf-8")
    print(json.dumps({
        "json_output": str(args.json_output),
        "report_output": str(args.report_output),
        "confirmed_rows": len(confirmed),
        "single_cause_rows": len(single),
        "compound_cause_rows": len(compound),
        "accepted_loss_rows": len(accepted_loss_rows),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
