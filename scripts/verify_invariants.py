#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify INV-01 through INV-05 on a generated MedDev Intel static site directory.

Pure Python 3.11+ standard-library CLI.
Exit code 0 + prints INVARIANTS_OK when all invariants pass;
Exit code 1 + prints specific failure reasons when any invariant fails.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

UTF8_BOM = b"\xef\xbb\xbf"
FORBIDDEN_CODE_RE = re.compile(r"\bOEO\b")
DEFAULT_FIXTURE_REL = Path("tests") / "fixtures" / "denoising_regression.json"


def _load_json_records(path: Path) -> tuple[Any, list[dict[str, Any]] | None, str | None]:
    if not path.exists():
        return None, None, f"Missing required file: {path}"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return None, None, f"Invalid JSON in {path}: {exc}"

    if isinstance(raw, dict) and isinstance(raw.get("items"), list):
        items = raw["items"]
    elif isinstance(raw, list):
        items = raw
    else:
        return raw, None, f"Expected JSON object with 'items' list or JSON list in {path}"

    return raw, items, None


def _is_valid_record(rec: Any) -> tuple[bool, str]:
    if not isinstance(rec, dict):
        return False, "record is not a JSON object"
    oid = rec.get("official_id")
    if not isinstance(oid, str) or not oid.strip():
        return False, "empty or missing official_id"
    if oid.strip().lower() in {"none", "null"}:
        return False, f"invalid literal official_id={oid!r}"
    url = rec.get("url")
    if not isinstance(url, str):
        return False, f"non-string url for official_id={oid!r}"
    url_clean = url.strip()
    if not (url_clean.startswith("http://") or url_clean.startswith("https://")) or len(url_clean) <= 8:
        return False, f"invalid url={url!r} for official_id={oid!r}"
    return True, ""


def _resolve_fixture_path(fixtures_path: Path | None) -> Path | None:
    if fixtures_path is not None:
        return fixtures_path if fixtures_path.exists() else None
    repo_candidate = Path(__file__).resolve().parent.parent / DEFAULT_FIXTURE_REL
    if repo_candidate.exists():
        return repo_candidate
    cwd_candidate = Path.cwd() / DEFAULT_FIXTURE_REL
    if cwd_candidate.exists():
        return cwd_candidate
    return None


def verify_site(
    site_dir: str | Path,
    prev_history_path: str | Path | None = None,
    fixtures_path: str | Path | None = None,
) -> tuple[bool, list[str]]:
    """Run INV-01 through INV-05 and return (all_passed, log_lines)."""
    site_path = Path(site_dir)
    data_dir = site_path / "data"
    latest_path = data_dir / "latest.json"
    history_path = data_dir / "history.json"
    csv_path = data_dir / "ortho_fda_signals.csv"
    teardown_path = data_dir / "weekly_social_teardown.md"
    index_path = site_path / "index.html"

    logs: list[str] = []
    all_ok = True

    latest_raw, latest_items, latest_err = _load_json_records(latest_path)
    history_raw, history_items, history_err = _load_json_records(history_path)

    # ---- INV-01: Official ID & http(s) URL traceability ----
    inv01_errors: list[str] = []
    if latest_err:
        inv01_errors.append(latest_err)
    else:
        for idx, rec in enumerate(latest_items or []):
            ok, reason = _is_valid_record(rec)
            if not ok:
                inv01_errors.append(f"latest.json[{idx}]: {reason}")
    if history_err:
        inv01_errors.append(history_err)
    else:
        for idx, rec in enumerate(history_items or []):
            ok, reason = _is_valid_record(rec)
            if not ok:
                inv01_errors.append(f"history.json[{idx}]: {reason}")

    if inv01_errors:
        all_ok = False
        logs.append(f"[FAIL] INV-01: {'; '.join(inv01_errors[:5])}")
    else:
        logs.append(
            f"[PASS] INV-01: All {len(latest_items or [])} latest and "
            f"{len(history_items or [])} history records have valid official_id and http(s) url."
        )

    # ---- INV-02: Negative denoising regression samples absent from latest.json ----
    inv02_errors: list[str] = []
    fixture_file = _resolve_fixture_path(Path(fixtures_path) if fixtures_path else None)
    if latest_err:
        inv02_errors.append(latest_err)
    elif fixture_file is not None:
        try:
            fixture_data = json.loads(fixture_file.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            inv02_errors.append(f"Failed to parse fixture {fixture_file}: {exc}")
            fixture_data = {}

        neg_samples = fixture_data.get("negative_samples") or []
        latest_ids = {
            str(r.get("official_id") or "").strip().lower()
            for r in (latest_items or [])
            if isinstance(r, dict)
        }
        latest_blobs = [
            " ".join(
                str(r.get(k) or "")
                for k in ("official_id", "title", "summary")
            ).lower()
            for r in (latest_items or [])
            if isinstance(r, dict)
        ]

        for neg in neg_samples:
            if not isinstance(neg, dict):
                continue
            neg_id = str(neg.get("official_id") or "").strip().lower()
            neg_title = str(neg.get("title") or "").strip().lower()
            neg_keywords = [
                str(k).strip().lower()
                for k in (neg.get("match_keywords") or [])
                if str(k).strip()
            ]
            if neg_id and neg_id in latest_ids:
                inv02_errors.append(f"negative sample official_id {neg.get('official_id')!r} leaked into latest.json")
            for blob in latest_blobs:
                if neg_title and neg_title in blob:
                    inv02_errors.append(f"negative sample title {neg.get('title')!r} leaked into latest.json")
                    break
                matched_kw = next((kw for kw in neg_keywords if kw in blob), None)
                if matched_kw:
                    inv02_errors.append(
                        f"negative sample keyword {matched_kw!r} (from {neg.get('official_id')!r}) leaked into latest.json"
                    )
                    break

    if inv02_errors:
        all_ok = False
        logs.append(f"[FAIL] INV-02: {'; '.join(inv02_errors[:5])}")
    elif fixture_file is None:
        logs.append("[PASS] INV-02: No denoising regression fixture found; skipped negative-sample check.")
    else:
        logs.append(
            f"[PASS] INV-02: Zero negative regression samples from {fixture_file.name} leaked into latest.json."
        )

    # ---- INV-03: No duplicate official_id & monotonic history with immutable first_seen_at ----
    inv03_errors: list[str] = []
    if latest_err:
        inv03_errors.append(latest_err)
    else:
        seen_latest: set[str] = set()
        for rec in latest_items or []:
            oid = str(rec.get("official_id") or "").strip() if isinstance(rec, dict) else ""
            if oid in seen_latest:
                inv03_errors.append(f"duplicate official_id {oid!r} in latest.json")
            seen_latest.add(oid)

    new_history_map: dict[str, dict[str, Any]] = {}
    if history_err:
        inv03_errors.append(history_err)
    else:
        for rec in history_items or []:
            oid = str(rec.get("official_id") or "").strip() if isinstance(rec, dict) else ""
            if oid in new_history_map:
                inv03_errors.append(f"duplicate official_id {oid!r} in history.json")
            elif oid:
                new_history_map[oid] = rec

    if prev_history_path is not None and not history_err:
        _, prev_items, prev_err = _load_json_records(Path(prev_history_path))
        if prev_err:
            inv03_errors.append(prev_err)
        else:
            prev_list = prev_items or []
            new_list = history_items or []
            if len(new_list) < len(prev_list):
                inv03_errors.append(
                    f"history shrank from {len(prev_list)} to {len(new_list)} records"
                )
            for old_rec in prev_list:
                if not isinstance(old_rec, dict):
                    continue
                oid = str(old_rec.get("official_id") or "").strip()
                if not oid:
                    continue
                if oid not in new_history_map:
                    inv03_errors.append(f"previous official_id {oid!r} missing from new history.json")
                    continue
                old_first = str(old_rec.get("first_seen_at") or "").strip()
                new_first = str(new_history_map[oid].get("first_seen_at") or "").strip()
                if old_first and old_first != new_first:
                    inv03_errors.append(
                        f"first_seen_at mutated for {oid!r}: prev={old_first!r} vs new={new_first!r}"
                    )

    if inv03_errors:
        all_ok = False
        logs.append(f"[FAIL] INV-03: {'; '.join(inv03_errors[:5])}")
    else:
        extra = " and prev_history monotonic/first_seen_at preserved" if prev_history_path else ""
        logs.append(
            f"[PASS] INV-03: No duplicate official_id across latest/history{extra}."
        )

    # ---- INV-04: Audit CSV UTF-8-SIG BOM, column alignment, zero None/null ----
    inv04_errors: list[str] = []
    row_count = 0
    if not csv_path.exists():
        inv04_errors.append(f"Missing required file: {csv_path}")
    else:
        raw_bytes = csv_path.read_bytes()
        if not raw_bytes.startswith(UTF8_BOM):
            inv04_errors.append("ortho_fda_signals.csv does not start with UTF-8-SIG BOM (\\xef\\xbb\\xbf)")
        try:
            with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
                reader = csv.DictReader(fh)
                if not reader.fieldnames:
                    inv04_errors.append("ortho_fda_signals.csv has no header row")
                else:
                    expected_len = len(reader.fieldnames)
                    for row_idx, row in enumerate(reader, start=2):
                        row_count += 1
                        if None in row:
                            inv04_errors.append(
                                f"CSV row {row_idx} has extra columns beyond header ({expected_len})"
                            )
                            break
                        if any(v is None for v in row.values()):
                            inv04_errors.append(
                                f"CSV row {row_idx} has fewer columns than header ({expected_len})"
                            )
                            break
                        for col, val in row.items():
                            if str(val).strip().lower() in {"none", "null"}:
                                inv04_errors.append(
                                    f"CSV row {row_idx} col {col!r} contains literal {val!r}"
                                )
                                break
        except Exception as exc:  # noqa: BLE001
            inv04_errors.append(f"Failed parsing ortho_fda_signals.csv: {exc}")

    if inv04_errors:
        all_ok = False
        logs.append(f"[FAIL] INV-04: {'; '.join(inv04_errors[:5])}")
    else:
        logs.append(
            f"[PASS] INV-04: ortho_fda_signals.csv has UTF-8-SIG BOM, consistent columns across {row_count} rows, and zero None/null literals."
        )

    # ---- INV-05: Health != failed, index.html & weekly_social_teardown.md non-empty & no OEO ----
    inv05_errors: list[str] = []
    if latest_err:
        inv05_errors.append(latest_err)
    else:
        health = latest_raw.get("health") if isinstance(latest_raw, dict) else None
        overall_status = str((health or {}).get("overall_status") or "").strip().lower()
        if not overall_status or overall_status == "failed":
            inv05_errors.append(f"latest.json health.overall_status is invalid/failed ({overall_status!r})")

    for label, fpath in (("index.html", index_path), ("data/weekly_social_teardown.md", teardown_path)):
        if not fpath.exists():
            inv05_errors.append(f"Missing required artifact: {label}")
            continue
        content = fpath.read_text(encoding="utf-8", errors="replace")
        if not content.strip():
            inv05_errors.append(f"Artifact is empty: {label}")
        if FORBIDDEN_CODE_RE.search(content):
            inv05_errors.append(f"Forbidden legacy code 'OEO' found in {label}")

    if inv05_errors:
        all_ok = False
        logs.append(f"[FAIL] INV-05: {'; '.join(inv05_errors[:5])}")
    else:
        logs.append(
            "[PASS] INV-05: health.overall_status != 'failed'; index.html and weekly_social_teardown.md are non-empty and free of 'OEO'."
        )

    return all_ok, logs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify INV-01 through INV-05 for Ortho & Robotics FDA Signal Tracker."
    )
    parser.add_argument(
        "--site-dir",
        required=True,
        help="Path to the generated static site directory.",
    )
    parser.add_argument(
        "--prev-history",
        default=None,
        help="Optional path to previous history.json for INV-03 monotonicity verification.",
    )
    args = parser.parse_args(argv)

    ok, logs = verify_site(args.site_dir, prev_history_path=args.prev_history)
    for line in logs:
        print(line)

    if ok:
        print("INVARIANTS_OK")
        return 0

    print("INVARIANTS_FAILED", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
