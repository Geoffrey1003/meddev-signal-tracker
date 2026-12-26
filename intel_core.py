"""Core deterministic logic for Ortho & Robotics FDA Signal Tracker.

Pure Python 3.11+ standard-library module enforcing INV-01 through INV-05.
"""

from __future__ import annotations

import csv
import os
import re
import shutil
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

AUDIT_CSV_COLUMNS: tuple[str, ...] = (
    "official_id",
    "id_type",
    "tab_lane",
    "product_codes",
    "title",
    "applicant_or_sponsor",
    "event_date",
    "recall_class",
    "maude_cluster",
    "predicate_hint",
    "url",
    "summary",
    "first_seen_at",
    "last_seen_at",
)

PRIMARY_STRONG_KEYWORDS: tuple[str, ...] = (
    "cranioplasty",
    "craniofacial",
    "cranial implant",
    "pedicle screw",
    "interbody",
    "lumbar fusion",
    "cervical fusion",
    "thoracolumbosacral",
    "bone fixation",
    "bone plate",
    "orthopedic",
    "orthopedics",
    "orthopaedic",
    "orthopaedics",
    "spine",
    "spinal",
    "arthroplasty",
    "joint replacement",
    "surgical robot",
    "robotic surgery",
    "robotic-assisted",
    "robot-assisted",
    "stereotaxic",
    "surgical navigation",
    "peek implant",
    "patient-specific implant",
    "3d printed implant",
    "mako",
    "mazor",
    "excelsius",
    "velys",
)

SECONDARY_SIGNAL_KEYWORDS: tuple[str, ...] = (
    "fda",
    "510(k)",
    "pma",
    "de novo",
    "breakthrough",
    "clearance",
    "cleared",
    "approval",
    "approved",
    "acquire",
    "acquisition",
    "merger",
    "financing",
    "raises",
    "million",
    "billion",
    "ipo",
)

DEFAULT_MAUDE_RULES: list[dict[str, Any]] = [
    {
        "cluster_key": "mechanical_material",
        "label": "Mechanical / Material Failure",
        "keywords": [
            "fracture",
            "broke",
            "broken",
            "crack",
            "bent",
            "shear",
            "snap",
            "fatigue",
            "delaminat",
            "wear",
            "deform",
            "stripped",
            "corrosion",
            "detach",
            "separation",
            "separated",
            "disassociat",
            "unthread",
            "jammed",
            "stuck",
        ],
    },
    {
        "cluster_key": "software_navigation",
        "label": "Software / Navigation & Robotics Drift",
        "keywords": [
            "software",
            "navigation",
            "drift",
            "registration",
            "calibrat",
            "tracking",
            "inaccura",
            "offset",
            "crash",
            "freeze",
            "robotic arm",
            "trajectory",
            "firmware",
            "stereotaxic",
        ],
    },
    {
        "cluster_key": "packaging_sterility",
        "label": "Packaging / Sterility & Labeling",
        "keywords": [
            "steril",
            "packaging",
            "pouch",
            "seal breach",
            "expired",
            "mislabeled",
            "labeling",
            "contaminat",
            "foreign matter",
            "debris",
            "wrong size",
        ],
    },
    {
        "cluster_key": "loosening_migration",
        "label": "Loosening / Migration & Subsidence",
        "keywords": [
            "loosen",
            "migrat",
            "subsid",
            "backout",
            "back-out",
            "dislocat",
            "pullout",
            "pull-out",
            "expulsion",
            "pseudarthrosis",
            "non-union",
            "nonunion",
            "displac",
        ],
    },
    {
        "cluster_key": "electrical_thermal",
        "label": "Electrical / Thermal & Power",
        "keywords": [
            "electric",
            "thermal",
            "overheat",
            "burn",
            "short circuit",
            "battery",
            "power loss",
            "shock",
            "spark",
            "smoke",
            "fire",
            "voltage",
        ],
    },
    {
        "cluster_key": "use_error_procedural",
        "label": "Use Error / Procedural & Compatibility",
        "keywords": [
            "use error",
            "user error",
            "off-label",
            "improper",
            "incorrectly",
            "wrong torque",
            "over-tighten",
            "incompatible",
            "compatibility",
            "procedural",
            "misalign",
            "mishandl",
        ],
    },
    {
        "cluster_key": "unspecified_review",
        "label": "Unspecified / Review Required",
        "keywords": [],
    },
]

_FDA_SOURCE_PREFIXES = ("openfda_", "fda_")
_FDA_ID_TYPES = {
    "510k",
    "k_number",
    "fda_510k",
    "maude",
    "mdr_report_key",
    "fda_event",
    "recall",
    "recall_number",
    "fda_recall",
}
_MAUDE_ID_TYPES = {"maude", "mdr_report_key", "fda_event"}
_RECALL_ID_TYPES = {"recall", "recall_number", "fda_recall"}


def sanitize_encoding_text(val: Any) -> str:
    """Scrub upstream FDA encoding replacement artifacts (e.g. broken ¿ and U+FFFD)."""
    if not isinstance(val, str) or not val:
        return "" if val is None else str(val)
    # Restore ASCII apostrophe when broken between letters (e.g., "doesn¿t" -> "doesn't").
    cleaned = re.sub(r"(?<=[A-Za-z])[\u00bf\ufffd](?=[A-Za-z])", "'", val)
    # Remove remaining stray replacement chars (broken Windows-1252 ™/® markers).
    cleaned = cleaned.replace("\u00bf", "").replace("\ufffd", "")
    # Collapse horizontal spaces without destroying intentional newlines.
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
    return cleaned


def _normalize_product_codes(rec: dict[str, Any]) -> list[str]:
    raw = rec.get("product_codes")
    if raw is None and rec.get("product_code") is not None:
        raw = rec.get("product_code")
    if isinstance(raw, str):
        parts = re.split(r"[,;\s]+", raw.strip())
    elif isinstance(raw, (list, tuple, set)):
        parts = [str(x).strip() for x in raw if x is not None]
    else:
        parts = []
    seen: set[str] = set()
    out: list[str] = []
    for part in parts:
        code = part.upper()
        if code and code not in seen:
            seen.add(code)
            out.append(code)
    return out


def _normalize_recall_class(val: Any) -> str:
    if not isinstance(val, str):
        return ""
    s = val.strip().lower()
    if s in {"class i", "class 1", "i", "1"}:
        return "Class I"
    if s in {"class ii", "class 2", "ii", "2"}:
        return "Class II"
    if s in {"class iii", "class 3", "iii", "3"}:
        return "Class III"
    return val.strip()


def _is_recall_record(rec: dict[str, Any]) -> bool:
    src = str(rec.get("source") or rec.get("source_id") or "").strip().lower()
    id_type = str(rec.get("id_type") or "").strip().lower()
    return (
        src == "openfda_recall"
        or id_type in _RECALL_ID_TYPES
        or bool(_normalize_recall_class(rec.get("recall_class")))
    )


def _is_maude_record(rec: dict[str, Any]) -> bool:
    src = str(rec.get("source") or rec.get("source_id") or "").strip().lower()
    id_type = str(rec.get("id_type") or "").strip().lower()
    oid = str(rec.get("official_id") or "").strip().upper()
    return src == "openfda_event" or id_type in _MAUDE_ID_TYPES or oid.startswith("MDR-")


def _contains_keyword(text: str, keyword: str) -> bool:
    kw = keyword.strip().lower()
    if not kw:
        return False
    return re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", text) is not None


def _extract_searchable_text(rec: dict[str, Any]) -> str:
    fields = (
        rec.get("title"),
        rec.get("summary"),
        rec.get("narrative"),
        rec.get("mdr_text"),
        rec.get("reason_for_recall"),
        rec.get("device_name"),
        rec.get("description"),
    )
    return " ".join(str(f).strip() for f in fields if isinstance(f, str) and f.strip()).lower()


def _get_maude_rules(cfg: dict[str, Any] | None) -> list[dict[str, Any]]:
    rules = (cfg or {}).get("maude_cluster_rules")
    if isinstance(rules, list) and rules:
        return rules
    return DEFAULT_MAUDE_RULES


def classify_maude_narrative(text: str, cfg: dict[str, Any] | None) -> str:
    """Classify a single MAUDE narrative into one of the configured cluster keys."""
    cleaned = (text or "").strip()
    if len(cleaned) < 15:
        return "unspecified_review"

    lowered = cleaned.lower()
    rules = _get_maude_rules(cfg)
    best_key = "unspecified_review"
    best_hits = 0

    for rule in rules:
        key = str(rule.get("cluster_key") or "").strip()
        if not key or key == "unspecified_review":
            continue
        keywords = rule.get("keywords") or []
        hits = sum(1 for kw in keywords if isinstance(kw, str) and kw.strip() and kw.strip().lower() in lowered)
        if hits > best_hits:
            best_hits = hits
            best_key = key

    return best_key


def validate_record_invariant(rec: Any) -> bool:
    """INV-01: Require non-empty official_id and http(s) url."""
    if not isinstance(rec, dict):
        return False
    oid = rec.get("official_id")
    url = rec.get("url")
    if not isinstance(oid, str) or not oid.strip():
        return False
    if oid.strip().lower() in {"none", "null"}:
        return False
    if not isinstance(url, str):
        return False
    url_clean = url.strip()
    if not (url_clean.startswith("http://") or url_clean.startswith("https://")):
        return False
    return len(url_clean) > 8


def route_and_filter_item(item: dict[str, Any], cfg: dict[str, Any]) -> dict[str, Any] | None:
    """INV-02: Filter noise and assign tab_lane ('primary' or 'secondary')."""
    if not isinstance(item, dict):
        return None

    cfg = cfg or {}
    valid_codes = {str(k).upper() for k in (cfg.get("product_codes") or {}).keys()}
    item_codes = _normalize_product_codes(item)
    matched_codes = [c for c in item_codes if c in valid_codes]

    src = str(item.get("source") or item.get("source_id") or "").strip().lower()
    id_type = str(item.get("id_type") or "").strip().lower()
    is_official_fda = src.startswith(_FDA_SOURCE_PREFIXES) or id_type in _FDA_ID_TYPES
    is_fda_7code = bool(matched_codes) and is_official_fda

    text = _extract_searchable_text(item)

    recall_class = _normalize_recall_class(item.get("recall_class"))
    is_recall = _is_recall_record(item)

    # Step 1: Negative keyword guard (never drop official 7-code FDA or Class I recall items).
    if not is_fda_7code and not (is_recall and recall_class == "Class I"):
        neg_keywords = cfg.get("negative_keywords") or []
        for neg in neg_keywords:
            if isinstance(neg, str) and _contains_keyword(text, neg):
                return None

    # Step 2: Low-risk unrelated recalls (not 7-code and not Class I) are dropped.
    if is_recall and not matched_codes and recall_class != "Class I":
        return None

    # Step 3: Lane routing.
    tab_lane: str | None = None
    if matched_codes:
        tab_lane = "primary"
    elif any(_contains_keyword(text, kw) for kw in PRIMARY_STRONG_KEYWORDS):
        tab_lane = "primary"
    elif is_recall and recall_class == "Class I":
        tab_lane = "secondary"
    elif any(_contains_keyword(text, kw) for kw in SECONDARY_SIGNAL_KEYWORDS):
        tab_lane = "secondary"
    else:
        return None

    routed = dict(item)
    for text_field in ("title", "summary", "narrative", "mdr_text", "applicant_or_sponsor", "reason_for_recall"):
        if isinstance(routed.get(text_field), str):
            routed[text_field] = sanitize_encoding_text(routed[text_field])
    routed["tab_lane"] = tab_lane
    routed["product_codes"] = item_codes
    if recall_class:
        routed["recall_class"] = recall_class

    if _is_maude_record(routed) and not str(routed.get("maude_cluster") or "").strip():
        narrative = str(
            routed.get("narrative")
            or routed.get("mdr_text")
            or routed.get("summary")
            or ""
        )
        routed["maude_cluster"] = classify_maude_narrative(narrative, cfg)

    return routed


def _parse_iso_date(val: Any) -> datetime | None:
    if not isinstance(val, str) or not val.strip():
        return None
    s = val.strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"):
        try:
            return datetime.strptime(s[:10], fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def cluster_maude_events(
    items: list[dict[str, Any]],
    cfg: dict[str, Any],
    window_days: int = 90,
) -> dict[str, Any]:
    """Deduplicate MAUDE reports by official_id and aggregate into failure clusters."""
    rules = _get_maude_rules(cfg)
    label_map: dict[str, str] = {}
    ordered_keys: list[str] = []
    for rule in rules:
        key = str(rule.get("cluster_key") or "").strip()
        if key and key not in label_map:
            label_map[key] = str(rule.get("label") or key)
            ordered_keys.append(key)
    if "unspecified_review" not in label_map:
        label_map["unspecified_review"] = "Unspecified / Review Required"
        ordered_keys.append("unspecified_review")

    # Deduplicate MAUDE records by official_id.
    deduped: dict[str, dict[str, Any]] = {}
    for rec in items or []:
        if not isinstance(rec, dict) or not _is_maude_record(rec):
            continue
        oid = str(rec.get("official_id") or "").strip()
        if not oid:
            continue
        if oid not in deduped:
            deduped[oid] = rec

    # Apply window_days anchored to the latest report date present (deterministic offline).
    records = list(deduped.values())
    if window_days and window_days > 0 and records:
        parsed_dates = [d for d in (_parse_iso_date(r.get("event_date")) for r in records) if d is not None]
        if parsed_dates:
            anchor = max(parsed_dates)
            cutoff = anchor - timedelta(days=window_days)
            records = [
                r
                for r in records
                if (dt := _parse_iso_date(r.get("event_date"))) is None or dt >= cutoff
            ]

    by_product_code: dict[str, int] = {}
    buckets: dict[str, dict[str, Any]] = {
        key: {
            "cluster_key": key,
            "label": label_map[key],
            "count": 0,
            "share_pct": 0.0,
            "sample_mdr_keys": [],
            "sample_urls": [],
        }
        for key in ordered_keys
    }

    for rec in records:
        codes = _normalize_product_codes(rec)
        if codes:
            for code in codes:
                by_product_code[code] = by_product_code.get(code, 0) + 1
        else:
            by_product_code["UNSPECIFIED"] = by_product_code.get("UNSPECIFIED", 0) + 1

        narrative = str(
            rec.get("narrative")
            or rec.get("mdr_text")
            or rec.get("summary")
            or ""
        )
        cluster_key = classify_maude_narrative(narrative, cfg)
        if cluster_key not in buckets:
            cluster_key = "unspecified_review"

        bucket = buckets[cluster_key]
        bucket["count"] += 1
        oid = str(rec.get("official_id") or "").strip()
        url = str(rec.get("url") or "").strip()
        if oid and len(bucket["sample_mdr_keys"]) < 5 and oid not in bucket["sample_mdr_keys"]:
            bucket["sample_mdr_keys"].append(oid)
        if url and len(bucket["sample_urls"]) < 5 and url not in bucket["sample_urls"]:
            bucket["sample_urls"].append(url)

    total = len(records)
    cluster_list: list[dict[str, Any]] = []
    for key in ordered_keys:
        bucket = buckets[key]
        bucket["share_pct"] = round((bucket["count"] / total) * 100.0, 1) if total > 0 else 0.0
        cluster_list.append(bucket)

    cluster_list.sort(key=lambda c: (c["cluster_key"] == "unspecified_review", -c["count"], c["cluster_key"]))

    return {
        "window_days": window_days,
        "total_deduped_reports": total,
        "by_product_code": dict(sorted(by_product_code.items(), key=lambda kv: (-kv[1], kv[0]))),
        "clusters": cluster_list,
    }


def merge_history(
    prev_items: list[dict[str, Any]],
    new_items: list[dict[str, Any]],
    run_ts: str,
) -> list[dict[str, Any]]:
    """INV-03: Idempotently merge records by official_id, preserving first_seen_at."""
    merged: dict[str, dict[str, Any]] = {}

    for rec in prev_items or []:
        if not isinstance(rec, dict):
            continue
        oid = str(rec.get("official_id") or "").strip()
        if not oid:
            continue
        copy_rec = dict(rec)
        copy_rec["official_id"] = oid
        if not copy_rec.get("first_seen_at"):
            copy_rec["first_seen_at"] = run_ts
        if not copy_rec.get("last_seen_at"):
            copy_rec["last_seen_at"] = copy_rec["first_seen_at"]
        merged[oid] = copy_rec

    for rec in new_items or []:
        if not isinstance(rec, dict):
            continue
        oid = str(rec.get("official_id") or "").strip()
        if not oid:
            continue
        if oid in merged:
            existing = merged[oid]
            first_seen = existing.get("first_seen_at") or run_ts
            updated = dict(existing)
            for k, v in rec.items():
                if k == "first_seen_at":
                    continue
                if v is not None and v != "" and v != []:
                    updated[k] = v
            updated["official_id"] = oid
            updated["first_seen_at"] = first_seen
            updated["last_seen_at"] = run_ts
            merged[oid] = updated
        else:
            copy_rec = dict(rec)
            copy_rec["official_id"] = oid
            copy_rec["first_seen_at"] = copy_rec.get("first_seen_at") or run_ts
            copy_rec["last_seen_at"] = run_ts
            merged[oid] = copy_rec

    result = list(merged.values())
    result.sort(key=lambda r: (str(r.get("event_date") or ""), str(r.get("official_id") or "")), reverse=True)
    return result


def _sanitize_csv_value(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, (list, tuple, set)):
        parts = [_sanitize_csv_value(x) for x in val]
        return ";".join(p for p in parts if p)
    text = str(val).replace("\r\n", " ").replace("\n", " ").strip()
    if text.lower() in {"none", "null", "nan"}:
        return ""
    return text


def write_audit_csv(path: str | Path, items: list[dict[str, Any]]) -> Path:
    """INV-04: Write UTF-8-SIG audit CSV with fixed columns and zero None/null strings."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(AUDIT_CSV_COLUMNS), extrasaction="ignore")
        writer.writeheader()
        for rec in items or []:
            if not isinstance(rec, dict):
                continue
            row = {col: _sanitize_csv_value(rec.get(col)) for col in AUDIT_CSV_COLUMNS}
            writer.writerow(row)
    return out_path


def write_social_teardown_md(path: str | Path, payload: dict[str, Any]) -> Path:
    """Write English LinkedIn / Reddit / X data teardown Markdown with official ID links."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    payload = payload or {}
    items = payload.get("items") or []
    primary = [r for r in items if isinstance(r, dict) and r.get("tab_lane") == "primary"]
    secondary = [r for r in items if isinstance(r, dict) and r.get("tab_lane") == "secondary"]
    maude = payload.get("maude_clusters") or {}
    clusters = maude.get("clusters") or []
    generated_at = str(payload.get("generated_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    site_title = str((payload.get("cta_config") or {}).get("site_title") or "Ortho & Robotics FDA Signal Tracker")

    top_primary = primary[:4]
    top_clusters = [c for c in clusters if c.get("count", 0) > 0][:3]
    top_secondary = secondary[:2]

    lines: list[str] = [
        f"# {site_title} — Social Teardown Pack",
        "",
        f"Generated: `{generated_at}` | Primary signals: **{len(primary)}** | Cross-category alerts: **{len(secondary)}**",
        "",
        "## 1. LinkedIn Post Draft",
        "",
        "New FDA regulatory & post-market safety signals across orthopedic implants, spine systems, and surgical robotics:",
        "",
    ]

    for rec in top_primary:
        oid = _sanitize_csv_value(rec.get("official_id"))
        title = _sanitize_csv_value(rec.get("title"))
        url = _sanitize_csv_value(rec.get("url"))
        codes = _sanitize_csv_value(rec.get("product_codes"))
        code_badge = f" [{codes}]" if codes else ""
        lines.append(f"- **{oid}**{code_badge}: {title} — [Official Record]({url})")

    if top_clusters:
        lines.append("")
        lines.append(
            f"MAUDE Failure Mode Breakdown ({maude.get('total_deduped_reports', 0)} deduped reports, "
            f"{maude.get('window_days', 90)}d window):"
        )
        for cl in top_clusters:
            lines.append(f"- {cl['label']}: {cl['count']} ({cl['share_pct']}%)")

    lines.extend(
        [
            "",
            "#MedTech #FDA #Orthopedics #SurgicalRobotics #RegulatoryAffairs",
            "",
            "## 2. Reddit Teardown Draft (r/medicaldevices / r/biomedicalengineering)",
            "",
            f"**Title:** FDA 510(k) & MAUDE Signal Teardown — {len(primary)} Ortho/Spine/Robotics Records Analyzed",
            "",
            "Here is a structured snapshot of recent verified Class II product-code signals (GWO, HRS, MAX, ODP, NKB, OLO, HAW):",
            "",
        ]
    )

    for rec in top_primary:
        oid = _sanitize_csv_value(rec.get("official_id"))
        title = _sanitize_csv_value(rec.get("title"))
        url = _sanitize_csv_value(rec.get("url"))
        summary = _sanitize_csv_value(rec.get("summary"))
        lines.append(f"- [{oid}]({url}) — **{title}**: {summary}")

    if top_secondary:
        lines.append("")
        lines.append("**Cross-Category High-Priority Watchlist:**")
        for rec in top_secondary:
            oid = _sanitize_csv_value(rec.get("official_id"))
            title = _sanitize_csv_value(rec.get("title"))
            url = _sanitize_csv_value(rec.get("url"))
            lines.append(f"- [{oid}]({url}) — {title}")

    lines.extend(
        [
            "",
            "## 3. X / Twitter Thread Draft",
            "",
            f"1/ {site_title} update: tracked {len(primary)} ortho/spine/robotics FDA signals and {maude.get('total_deduped_reports', 0)} deduped MAUDE reports.",
            "",
        ]
    )

    tweet_idx = 2
    for rec in top_primary[:3]:
        oid = _sanitize_csv_value(rec.get("official_id"))
        title = _sanitize_csv_value(rec.get("title"))
        url = _sanitize_csv_value(rec.get("url"))
        lines.append(f"{tweet_idx}/ {oid}: {title} {url}")
        lines.append("")
        tweet_idx += 1

    out_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return out_path


def build_dry_run_items(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Return deterministic offline English sample items covering all 7 codes and invariants."""
    _ = cfg  # Kept for consistent signature with live fetchers.
    return [
        # 1. GWO — 510(k) missing predicate_hint
        {
            "official_id": "K260114",
            "id_type": "510k",
            "source": "openfda_510k",
            "product_codes": ["GWO"],
            "title": "Patient-Specific PEEK Cranioplasty Implant System Cleared Under 510(k)",
            "applicant_or_sponsor": "CranialTech Surgical Inc.",
            "event_date": "2026-12-18",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K260114",
            "summary": "3D-printed patient-specific PEEK cranioplasty plate cleared for cranial defect reconstruction; predicate listing omitted in summary extract.",
        },
        # 2. HRS — 510(k) with predicate
        {
            "official_id": "K260205",
            "id_type": "510k",
            "source": "openfda_510k",
            "product_codes": ["HRS"],
            "title": "Anatomic Locking Distal Tibia Bone Fixation Plate System",
            "applicant_or_sponsor": "Apex Trauma Orthopedics LLC",
            "event_date": "2026-12-15",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "K211402",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K260205",
            "summary": "Titanium alloy variable-angle locking bone fixation plate system cleared for distal tibia fracture fixation.",
        },
        # 3. MAX — MAUDE loosening/migration
        {
            "official_id": "MDR-19842101",
            "id_type": "mdr_report_key",
            "source": "openfda_event",
            "product_codes": ["MAX"],
            "title": "Lumbar Interbody Fusion Cage Post-Operative Subsidence and Migration",
            "applicant_or_sponsor": "SpineCore Medical Corp.",
            "event_date": "2026-12-12",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=19842101",
            "narrative": "Six months post-op, imaging revealed lumbar interbody cage subsidence and posterior migration requiring revision surgery.",
            "summary": "Six months post-op, imaging revealed lumbar interbody cage subsidence and posterior migration requiring revision surgery.",
        },
        # 4. ODP — MAUDE packaging/sterility
        {
            "official_id": "MDR-19842145",
            "id_type": "mdr_report_key",
            "source": "openfda_event",
            "product_codes": ["ODP"],
            "title": "Cervical Interbody Spacer Sterile Pouch Seal Breach Observed Before Implantation",
            "applicant_or_sponsor": "CervicalAlign Devices Ltd.",
            "event_date": "2026-12-10",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=19842145",
            "narrative": "Operating room staff identified a sterile barrier packaging pouch seal breach on the cervical interbody cage before patient use.",
            "summary": "Operating room staff identified a sterile barrier packaging pouch seal breach on the cervical interbody cage before patient use.",
        },
        # 5. NKB — MAUDE mechanical/material failure
        {
            "official_id": "MDR-19842209",
            "id_type": "mdr_report_key",
            "source": "openfda_event",
            "product_codes": ["NKB"],
            "title": "Thoracolumbosacral Pedicle Screw Fatigue Fracture at L5 Level",
            "applicant_or_sponsor": "VertebraFix Spine Systems",
            "event_date": "2026-12-08",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=19842209",
            "narrative": "Bilateral pedicle screw breakage and rod fatigue fracture discovered on follow-up CT scan nine months after lumbar instrumentation.",
            "summary": "Bilateral pedicle screw breakage and rod fatigue fracture discovered on follow-up CT scan nine months after lumbar instrumentation.",
        },
        # 6. OLO — MAUDE software/navigation drift
        {
            "official_id": "MDR-19842288",
            "id_type": "mdr_report_key",
            "source": "openfda_event",
            "product_codes": ["OLO"],
            "title": "Orthopedic Robotic Navigation System Optical Registration Drift Intraoperatively",
            "applicant_or_sponsor": "RoboJoint Navigation Inc.",
            "event_date": "2026-12-05",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=19842288",
            "narrative": "During robotic total knee arthroplasty, optical tracking registration drift caused a 3 mm software trajectory offset; surgeon reverted to manual instrumentation.",
            "summary": "During robotic total knee arthroplasty, optical tracking registration drift caused a 3 mm software trajectory offset; surgeon reverted to manual instrumentation.",
        },
        # 7. HAW — MAUDE short narrative (<15 chars -> unspecified_review)
        {
            "official_id": "MDR-19842310",
            "id_type": "mdr_report_key",
            "source": "openfda_event",
            "product_codes": ["HAW"],
            "title": "Cranial Stereotaxic Navigation Frame Report Under Review",
            "applicant_or_sponsor": "NeuroGuide Robotics Corp.",
            "event_date": "2026-12-03",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=19842310",
            "narrative": "Pending info",
            "summary": "Pending info",
        },
        # 8. Cross-category Class I Recall -> secondary lane
        {
            "official_id": "Z-0412-2026",
            "id_type": "recall_number",
            "source": "openfda_recall",
            "product_codes": ["FRN"],
            "title": "Class I Recall: Ambulatory Infusion Pump Battery Overheating Risk",
            "applicant_or_sponsor": "CardioInfuse Medical Inc.",
            "event_date": "2026-12-14",
            "recall_class": "Class I",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm?id=209412",
            "summary": "FDA identified a Class I recall for ambulatory infusion pumps due to battery thermal runaway risk causing therapy interruption.",
        },
        # 9. Low-risk unrelated Recall (Class III, non-7-code) -> filtered by INV-02
        {
            "official_id": "Z-0499-2026",
            "id_type": "recall_number",
            "source": "openfda_recall",
            "product_codes": ["LYY"],
            "title": "Class III Recall: Adhesive Bandage Outer Carton Barcode Misprint",
            "applicant_or_sponsor": "Generic Wound Care Co.",
            "event_date": "2026-12-01",
            "recall_class": "Class III",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm?id=209499",
            "summary": "Outer carton barcode label misprint on non-sterile bandages with minimal clinical impact.",
        },
        # 10. Negative sample 1 -> filtered by INV-02
        {
            "official_id": "PMID-39901001",
            "id_type": "pmid",
            "source": "pubmed",
            "product_codes": [],
            "title": "Transcranial Photobiomodulation Light Therapy for Mild Cognitive Impairment",
            "applicant_or_sponsor": "NeuroOptics Academic Group",
            "event_date": "2026-12-11",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://pubmed.ncbi.nlm.nih.gov/39901001/",
            "summary": "Randomized pilot study evaluating near-infrared light therapy for mild cognitive impairment.",
        },
        # 11. Negative sample 2 -> filtered by INV-02
        {
            "official_id": "PMID-39901002",
            "id_type": "pmid",
            "source": "pubmed",
            "product_codes": [],
            "title": "Circulating miRNA Fluorescence Probe for HER2 Positive Breast Cancer Detection",
            "applicant_or_sponsor": "Oncology Biomarkers Lab",
            "event_date": "2026-12-09",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://pubmed.ncbi.nlm.nih.gov/39901002/",
            "summary": "Ultrasensitive fluorescence probe targeting miRNA signatures in HER2 breast cancer biopsy samples.",
        },
        # 12. Negative sample 3 -> filtered by INV-02
        {
            "official_id": "PMID-39901003",
            "id_type": "pmid",
            "source": "pubmed",
            "product_codes": [],
            "title": "Metal-Organic Frameworks (MOF) Nanocarriers in ccRCC Renal Cell Carcinoma",
            "applicant_or_sponsor": "BioNano Therapeutics Institute",
            "event_date": "2026-12-07",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "https://pubmed.ncbi.nlm.nih.gov/39901003/",
            "summary": "Preclinical synthesis of MOF nanocarriers targeting clear cell renal cell carcinoma (ccRCC).",
        },
        # 13. Dirty sample missing official_id -> rejected by INV-01
        {
            "official_id": "",
            "id_type": "510k",
            "source": "openfda_510k",
            "product_codes": ["GWO"],
            "title": "Corrupted Record Missing Official ID",
            "applicant_or_sponsor": "Unknown",
            "event_date": "2026-12-02",
            "recall_class": "",
            "maude_cluster": "",
            "predicate_hint": "",
            "url": "not-a-valid-url",
            "summary": "Malformed test record intended to trigger INV-01 rejection.",
        },
    ]


def atomic_write_site(target_dir: str | Path, writer_fn: Callable[[Path], Any]) -> Path:
    """INV-05: Write site artifacts into a staging directory, then atomically swap into target_dir."""
    target_path = Path(target_dir).resolve()
    parent_dir = target_path.parent
    parent_dir.mkdir(parents=True, exist_ok=True)

    staging_dir = Path(tempfile.mkdtemp(prefix=f".{target_path.name}_staging_", dir=str(parent_dir)))
    backup_dir: Path | None = None

    try:
        writer_fn(staging_dir)
    except Exception:
        shutil.rmtree(staging_dir, ignore_errors=True)
        raise

    try:
        if target_path.exists():
            backup_dir = Path(tempfile.mkdtemp(prefix=f".{target_path.name}_backup_", dir=str(parent_dir)))
            # Remove the empty temp dir so os.replace can move target_path into backup_dir cleanly.
            backup_dir.rmdir()
            os.replace(target_path, backup_dir)
        os.replace(staging_dir, target_path)
    except Exception:
        if backup_dir is not None and backup_dir.exists() and not target_path.exists():
            os.replace(backup_dir, target_path)
        shutil.rmtree(staging_dir, ignore_errors=True)
        raise
    else:
        if backup_dir is not None and backup_dir.exists():
            shutil.rmtree(backup_dir, ignore_errors=True)

    return target_path
