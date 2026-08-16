#!/usr/bin/env python3
"""Validate the frozen public ICTE-1.0 GitHub release."""

from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def csv_ids(path: Path) -> list[str]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [row["incident_id"] for row in csv.DictReader(stream)]


def main() -> int:
    audit_json = DATA / "ict_express_incidents_v1.0.json"
    audit_csv = DATA / "ict_express_incidents_v1.0.csv"
    primary_json = DATA / "ict_express_confirmed_exploits_v1.0.json"
    primary_csv = DATA / "ict_express_confirmed_exploits_v1.0.csv"

    audit = json.loads(audit_json.read_text(encoding="utf-8"))
    primary = json.loads(primary_json.read_text(encoding="utf-8"))
    errors: list[str] = []

    audit_ids = [row.get("incident_id") for row in audit]
    expected_ids = [f"ICTE-{index:04d}" for index in range(1, 741)]
    primary_ids = [row.get("incident_id") for row in primary]
    expected_primary = [
        row["incident_id"]
        for row in audit
        if row.get("confirmation_status") == "confirmed_security_exploit"
    ]

    if audit_ids != expected_ids or len(set(audit_ids)) != 740:
        errors.append("audit IDs are not the unique ordered ICTE-0001..ICTE-0740 sequence")
    if len(primary) != 502 or primary_ids != expected_primary:
        errors.append("primary JSON is not the exact ordered 502-row confirmed subset")
    if csv_ids(audit_csv) != audit_ids:
        errors.append("audit CSV does not match audit JSON ordering")
    if csv_ids(primary_csv) != primary_ids:
        errors.append("primary CSV does not match primary JSON ordering")

    expected_counts = {
        "confirmed_non_exploit": 3,
        "confirmed_security_exploit": 502,
        "pending_confirmation": 233,
        "unsupported": 2,
    }
    counts = dict(sorted(Counter(row["confirmation_status"] for row in audit).items()))
    if counts != expected_counts:
        errors.append(f"confirmation counts mismatch: {counts}")

    single = sum(len(row.get("root_cause_labels", [])) == 1 for row in primary)
    accepted_losses = sum(bool(row.get("loss_metric_accepted")) for row in primary)
    checked_dates = sum(
        row.get("date_basis") in {"initiating_attack_tx_utc", "incident_primary_utc"}
        for row in primary
    )
    if (single, accepted_losses, checked_dates) != (472, 5, 25):
        errors.append(
            "analysis boundaries do not match 472 single-cause / 5 accepted-loss / 25 checked-date rows"
        )

    checksum_file = ROOT / "SHA256SUMS"
    for line in checksum_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, relative = line.split(maxsplit=1)
        relative = relative.lstrip("*")
        path = ROOT / relative
        if not path.is_file() or sha256(path) != expected:
            errors.append(f"checksum mismatch: {relative}")

    result = {
        "release": "ICTE-1.0",
        "audit_rows": len(audit),
        "primary_rows": len(primary),
        "confirmation_counts": counts,
        "single_cause_primary_rows": single,
        "accepted_comparable_loss_rows": accepted_losses,
        "checked_occurrence_date_rows": checked_dates,
        "errors": errors,
    }
    print(json.dumps(result, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
