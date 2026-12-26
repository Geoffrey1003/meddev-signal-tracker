"""Static HTML renderer for Ortho & Robotics FDA Signal Tracker.

Design: Concept B — Quartr-inspired Light Editorial ("Surgical Editorial").
Pure Python 3.11+ standard-library module with zero external CDN/font/JS/CSS
dependencies. Exports ``render_html(payload: dict) -> str``.
"""

from __future__ import annotations

import html
import json
from typing import Any

SEVEN_CODE_ORDER = ("OLO", "HAW", "HRS", "NKB", "GWO", "MAX", "ODP")

DEFAULT_PRODUCT_CODES: dict[str, dict[str, str]] = {
    "GWO": {
        "device_name": "Preformed Alterable Cranioplasty Plate",
        "regulation_number": "21 CFR 882.5320",
        "device_class": "Class II",
        "segment": "Craniofacial / PEEK & Ti Implants",
    },
    "HRS": {
        "device_name": "Bone Fixation Plate",
        "regulation_number": "21 CFR 888.3030",
        "device_class": "Class II",
        "segment": "Orthopedic Trauma & Fixation",
    },
    "MAX": {
        "device_name": "Intervertebral Fusion Device with Bone Graft, Lumbar",
        "regulation_number": "21 CFR 888.3080",
        "device_class": "Class II",
        "segment": "Spine Interbody Fusion (Lumbar)",
    },
    "ODP": {
        "device_name": "Intervertebral Fusion Device with Bone Graft, Cervical",
        "regulation_number": "21 CFR 888.3080",
        "device_class": "Class II",
        "segment": "Spine Interbody Fusion (Cervical)",
    },
    "NKB": {
        "device_name": "Thoracolumbosacral Pedicle Screw System",
        "regulation_number": "21 CFR 888.3070",
        "device_class": "Class II",
        "segment": "Spine Pedicle Screw Systems",
    },
    "OLO": {
        "device_name": "Orthopedic Stereotaxic Instrument",
        "regulation_number": "21 CFR 882.4560",
        "device_class": "Class II",
        "segment": "Orthopedic Navigation & Robotics",
    },
    "HAW": {
        "device_name": "Neurological Stereotaxic Instrument",
        "regulation_number": "21 CFR 882.4560",
        "device_class": "Class II",
        "segment": "Cranial / Neuro Navigation & Robotics",
    },
}

TELEMETRY_EVENTS = (
    "tab_switch",
    "filter_apply",
    "csv_export",
    "official_link_click",
    "newsletter_cta_click",
    "custom_inquiry_cta_click",
)

SOURCE_LABEL_MAP: dict[str, str] = {
    "openfda_510k": "openFDA 510(k)",
    "openfda_event": "openFDA MAUDE",
    "openfda_recall": "openFDA Recall",
    "clinicaltrials_v2": "ClinicalTrials.gov",
    "pubmed": "PubMed",
    "medtechdive": "MedTech Dive",
    "orthospinenews": "Ortho Spine News",
}


def _safe_http_url(url: Any) -> str:
    if not isinstance(url, str):
        return ""
    cleaned = url.strip()
    if cleaned.startswith(("https://", "http://")) and len(cleaned) > 8:
        return cleaned
    return ""


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    txt = str(value).replace("\ufffd", "").replace("\u00bf", "")
    txt = " ".join(txt.split()).strip()
    if txt.lower() in {"none", "null"}:
        return ""
    return txt


def _embed_json_safe(data: Any) -> str:
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return (
        raw.replace("</script", "<\\/script")
        .replace("</SCRIPT", "<\\/SCRIPT")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _normalize_codes_meta(raw_meta: Any) -> dict[str, dict[str, str]]:
    merged: dict[str, dict[str, str]] = {
        k: dict(v) for k, v in DEFAULT_PRODUCT_CODES.items()
    }
    if isinstance(raw_meta, dict):
        for code, info in raw_meta.items():
            code_u = str(code).strip().upper()
            if not code_u or code_u not in DEFAULT_PRODUCT_CODES:
                continue
            if isinstance(info, dict):
                merged[code_u] = {
                    "device_name": _clean_text(info.get("device_name"))
                    or DEFAULT_PRODUCT_CODES[code_u]["device_name"],
                    "regulation_number": _clean_text(info.get("regulation_number"))
                    or DEFAULT_PRODUCT_CODES[code_u]["regulation_number"],
                    "device_class": _clean_text(info.get("device_class"))
                    or DEFAULT_PRODUCT_CODES[code_u]["device_class"],
                    "segment": _clean_text(info.get("segment"))
                    or DEFAULT_PRODUCT_CODES[code_u]["segment"],
                }
    elif isinstance(raw_meta, list):
        for entry in raw_meta:
            if not isinstance(entry, dict):
                continue
            code_u = str(entry.get("code") or entry.get("product_code") or "").strip().upper()
            if code_u in DEFAULT_PRODUCT_CODES:
                merged[code_u] = {
                    "device_name": _clean_text(entry.get("device_name"))
                    or DEFAULT_PRODUCT_CODES[code_u]["device_name"],
                    "regulation_number": _clean_text(entry.get("regulation_number"))
                    or DEFAULT_PRODUCT_CODES[code_u]["regulation_number"],
                    "device_class": _clean_text(entry.get("device_class"))
                    or DEFAULT_PRODUCT_CODES[code_u]["device_class"],
                    "segment": _clean_text(entry.get("segment"))
                    or DEFAULT_PRODUCT_CODES[code_u]["segment"],
                }
    return merged


def _item_codes(rec: dict[str, Any]) -> list[str]:
    codes = rec.get("product_codes")
    out: list[str] = []
    if isinstance(codes, list):
        for c in codes:
            cs = _clean_text(c).upper()
            if cs and cs not in out:
                out.append(cs)
    elif isinstance(codes, str):
        for c in codes.replace(";", ",").split(","):
            cs = _clean_text(c).upper()
            if cs and cs not in out:
                out.append(cs)
    return out


def _normalize_health_sources(raw_health: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_health, dict):
        return []
    sources = raw_health.get("sources") or []
    out: list[dict[str, Any]] = []
    for src in sources:
        if not isinstance(src, dict):
            continue
        source_id = _clean_text(src.get("source_id") or src.get("id") or "unknown")
        fetched = src.get("fetched_count")
        if fetched is None or fetched == "":
            fetched = src.get("count", 0)
        accepted = src.get("accepted_count")
        if accepted is None or accepted == "":
            accepted = src.get("count", 0)
        dropped = src.get("dropped_invalid_count", 0)
        window_days = src.get("used_window_days")
        if window_days is None or window_days == "":
            window_days = src.get("used_days", "")
        latency = src.get("latency_ms", "")
        error = _clean_text(src.get("error_message") or src.get("error") or "")
        out.append(
            {
                "source_id": source_id,
                "name": _clean_text(src.get("name")) or source_id,
                "status": _clean_text(src.get("status") or "ok").lower(),
                "fetched_count": int(fetched) if str(fetched).isdigit() else 0,
                "accepted_count": int(accepted) if str(accepted).isdigit() else 0,
                "dropped_invalid_count": int(dropped) if str(dropped).isdigit() else 0,
                "used_window_days": window_days if window_days != "" else "-",
                "latency_ms": f"{latency}" if latency not in ("", None) else "-",
                "error_message": error,
            }
        )
    return out


def _normalize_items(raw_items: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_items, list):
        return []
    out: list[dict[str, Any]] = []
    for rec in raw_items:
        if not isinstance(rec, dict):
            continue
        oid = _clean_text(rec.get("official_id"))
        url = _safe_http_url(rec.get("url"))
        if not oid or not url:
            continue
        codes = _item_codes(rec)
        id_type = _clean_text(rec.get("id_type")).lower()
        source_id = _clean_text(rec.get("source_id") or rec.get("source")).lower()
        recall_class = _clean_text(rec.get("recall_class"))
        out.append(
            {
                "official_id": oid,
                "id_type": id_type,
                "source_id": source_id,
                "source_name": SOURCE_LABEL_MAP.get(source_id) or _clean_text(rec.get("source_name") or source_id),
                "product_codes": codes,
                "title": _clean_text(rec.get("title")) or oid,
                "applicant_or_sponsor": _clean_text(rec.get("applicant_or_sponsor")) or "Unspecified",
                "event_date": _clean_text(rec.get("event_date")) or "",
                "recall_class": recall_class,
                "maude_cluster": _clean_text(rec.get("maude_cluster")),
                "predicate_hint": _clean_text(rec.get("predicate_hint")),
                "url": url,
                "summary": _clean_text(rec.get("summary")),
                "tab_lane": _clean_text(rec.get("tab_lane")).lower() or "primary",
                "grade_code": _clean_text(rec.get("grade_code") or rec.get("grade")),
                "score": rec.get("score", 0),
                "first_seen_at": _clean_text(rec.get("first_seen_at")),
                "last_seen_at": _clean_text(rec.get("last_seen_at")),
            }
        )
    return out


def render_html(payload: dict) -> str:
    """Render standalone static HTML dashboard (Concept B+C Hybrid: Surgical Editorial + Analyst Workbench)."""
    meta = payload.get("meta") if isinstance(payload.get("meta"), dict) else {}
    cta = payload.get("cta_config") if isinstance(payload.get("cta_config"), dict) else {}
    maude = payload.get("maude_clusters") if isinstance(payload.get("maude_clusters"), dict) else {}
    health = payload.get("health") if isinstance(payload.get("health"), dict) else {}

    codes_meta = _normalize_codes_meta(payload.get("product_codes"))
    items = _normalize_items(payload.get("items"))
    health_sources = _normalize_health_sources(health)

    site_title = _clean_text(cta.get("site_title")) or "Ortho & Robotics FDA Signal Tracker"
    author_name = _clean_text(cta.get("author_name")) or "MedDev Signal Lab"
    author_linkedin = _safe_http_url(cta.get("author_linkedin"))
    newsletter_url = _safe_http_url(cta.get("newsletter_url"))
    inquiry_url = _safe_http_url(cta.get("inquiry_url"))

    issue_label = _clean_text(meta.get("issue_label")) or _clean_text(meta.get("run_date")) or "Latest Brief"
    generated_at = _clean_text(meta.get("generated_at")) or ""
    archive_total = meta.get("archive_total") or meta.get("total_items") or len(items)
    try:
        archive_total_int = int(archive_total)
    except (TypeError, ValueError):
        archive_total_int = len(items)

    # Pre-compute exact counts for initial SSR chrome & noscript legibility
    code_counts: dict[str, int] = {c: 0 for c in SEVEN_CODE_ORDER}
    k510_count = 0
    maude_count = 0
    class1_count = 0
    clinical_count = 0
    primary_count = 0
    secondary_count = 0
    for it in items:
        if it["tab_lane"] == "secondary":
            secondary_count += 1
        else:
            primary_count += 1
        for c in it["product_codes"]:
            if c in code_counts:
                code_counts[c] += 1
        if it["id_type"] == "510k":
            k510_count += 1
        elif it["id_type"] == "mdr_report_key":
            maude_count += 1
        if it["recall_class"] == "Class I":
            class1_count += 1
        if it["id_type"] in {"nct", "pmid", "rss"} or it["source_id"] in {
            "clinicaltrials_v2",
            "pubmed",
            "medtechdive",
            "orthospinenews",
        }:
            clinical_count += 1

    ok_sources = sum(1 for s in health_sources if s["status"] == "ok")
    total_sources = len(health_sources)
    health_pill_text = (
        f"{ok_sources}/{total_sources} Sources Healthy"
        if total_sources > 0
        else "Health Pending"
    )
    overall_status = _clean_text(health.get("overall_status") or "healthy").lower()
    dropped_invalid = int(health.get("dropped_invalid_count") or 0)
    dropped_filtered = int(health.get("dropped_filtered_count") or 0)
    maude_window = maude.get("window_days") or 90
    maude_total = maude.get("total_deduped_reports")
    if maude_total is None:
        maude_total = maude_count

    ordered_codes = sorted(
        SEVEN_CODE_ORDER,
        key=lambda c: (-code_counts.get(c, 0), SEVEN_CODE_ORDER.index(c)),
    )

    code_rail_html = "".join(
        f'<button type="button" class="code-item" data-code="{c}" '
        f'title="{html.escape(codes_meta[c]["device_name"])} ({html.escape(codes_meta[c]["regulation_number"])})">'
        f'<span class="code-label">{c}</span>'
        f'<span class="code-count mono">{code_counts[c]:,}</span>'
        f"</button>"
        for c in ordered_codes
    )

    client_payload = {
        "meta": {
            "site_title": site_title,
            "issue_label": issue_label,
            "generated_at": generated_at,
            "archive_total": archive_total_int,
            "dropped_invalid_count": dropped_invalid,
            "dropped_filtered_count": dropped_filtered,
            "overall_status": overall_status,
            "maude_window_days": maude_window,
            "maude_total_deduped": maude_total,
        },
        "cta": {
            "newsletter_url": newsletter_url,
            "inquiry_url": inquiry_url,
            "author_name": author_name,
            "author_linkedin": author_linkedin,
        },
        "product_codes": codes_meta,
        "code_order": list(ordered_codes),
        "maude_clusters": maude.get("clusters") if isinstance(maude.get("clusters"), list) else [],
        "health_sources": health_sources,
        "telemetry_events": list(TELEMETRY_EVENTS),
        "items": items,
    }
    embedded_json = _embed_json_safe(client_payload)

    esc_title = html.escape(site_title)
    esc_issue = html.escape(issue_label)
    esc_generated = html.escape(generated_at or "Live snapshot")
    esc_author = html.escape(author_name)
    author_html = (
        f'<a href="{html.escape(author_linkedin)}" target="_blank" rel="noopener noreferrer">{esc_author}</a>'
        if author_linkedin
        else esc_author
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc_title} · {esc_issue}</title>
  <style>
    :root {{
      --canvas: #FAF9F6;
      --rail: #F4F5F7;
      --surface: #FFFFFF;
      --border: #E6E8EC;
      --border-strong: #CBD2D9;
      --text: #111827;
      --text-2: #4B5563;
      --text-3: #6B7280;
      --teal: #0F5C6E;
      --teal-hover: #0B4958;
      --teal-mist: #EAF4F6;
      --teal-mid: #3E8293;
      --slate-bar: #94A3B8;
      --slate-soft: #CBD5E1;
      --crimson: #B42318;
      --crimson-bg: #FEF3F2;
      --crimson-bd: rgba(180, 35, 24, 0.22);
      --amber: #92400E;
      --amber-bg: #FFFBEB;
      --amber-bd: rgba(146, 64, 14, 0.22);
      --green: #067647;
      --shadow-xs: 0 1px 2px rgba(17, 24, 39, 0.04);
      --shadow-lg: 0 12px 32px rgba(17, 24, 39, 0.12);
      --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "IBM Plex Sans", "Helvetica Neue", Arial, sans-serif;
      --mono: ui-monospace, "SF Mono", "JetBrains Mono", Menlo, Consolas, monospace;
      --radius: 6px;
      --radius-sm: 4px;
    }}

    *, *::before, *::after {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: var(--canvas);
      color: var(--text);
      font-family: var(--sans);
      font-size: 13.5px;
      line-height: 1.48;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }}
    button, input, select {{ font-family: inherit; }}
    a {{ color: var(--teal); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .mono {{ font-family: var(--mono); font-variant-numeric: tabular-nums; }}
    .num {{ font-variant-numeric: tabular-nums; }}
    .hidden {{ display: none !important; }}

    /* App 3-Column Shell */
    .app-shell {{
      display: grid;
      grid-template-columns: 236px minmax(0, 1fr) 364px;
      min-height: 100vh;
      width: 100%;
    }}

    /* Mobile top header (hidden on desktop) */
    .mobile-bar {{
      display: none;
      position: sticky;
      top: 0;
      z-index: 40;
      height: 52px;
      padding: 0 12px;
      background: var(--surface);
      border-bottom: 1px solid var(--border);
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }}
    .mobile-bar-left {{ display: flex; align-items: center; gap: 8px; min-width: 0; }}
    .icon-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 34px;
      height: 34px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      cursor: pointer;
    }}
    .icon-btn:hover {{ background: var(--rail); }}

    /* Left Slim Navigation Rail */
    .rail {{
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
      background: var(--rail);
      border-right: 1px solid var(--border);
      padding: 18px 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 9px;
      padding: 2px 6px 12px;
      border-bottom: 1px solid var(--border);
    }}
    .brand-mark {{
      width: 24px;
      height: 24px;
      color: var(--teal);
      flex: 0 0 auto;
    }}
    .brand-name {{
      font-size: 14.5px;
      font-weight: 700;
      letter-spacing: -0.015em;
      color: var(--text);
      white-space: nowrap;
    }}
    .rail-section-title {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 8px 6px;
      font-size: 10.5px;
      font-weight: 600;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--text-3);
    }}
    .rail-nav {{ display: flex; flex-direction: column; gap: 2px; }}
    .nav-item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      width: 100%;
      padding: 7px 9px;
      border: 0;
      border-radius: var(--radius-sm);
      background: transparent;
      color: var(--text-2);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      text-align: left;
      transition: background 0.12s, color 0.12s;
    }}
    .nav-item:hover {{ background: rgba(15, 92, 110, 0.06); color: var(--text); }}
    .nav-item.active {{
      background: var(--teal-mist);
      color: var(--teal);
      font-weight: 600;
    }}
    .nav-item-left {{ display: flex; align-items: center; gap: 8px; min-width: 0; }}
    .nav-icon {{ width: 15px; height: 15px; flex: 0 0 auto; opacity: 0.85; }}
    .nav-count {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      color: var(--text-3);
      flex: 0 0 auto;
    }}
    .nav-item.active .nav-count {{ color: var(--teal); font-weight: 600; }}
    .nav-item.alert-item .nav-count {{ color: var(--crimson); font-weight: 600; }}

    .codes-list {{ display: flex; flex-direction: column; gap: 2px; }}
    .code-item {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      width: 100%;
      padding: 5px 8px;
      border: 1px solid transparent;
      border-radius: var(--radius-sm);
      background: transparent;
      cursor: pointer;
      transition: background 0.12s, border-color 0.12s;
    }}
    .code-item:hover {{ background: rgba(255, 255, 255, 0.7); border-color: var(--border); }}
    .code-item.active {{
      background: var(--surface);
      border-color: var(--teal);
      box-shadow: var(--shadow-xs);
    }}
    .code-label {{
      font-family: var(--mono);
      font-size: 12px;
      font-weight: 600;
      color: var(--text);
      letter-spacing: 0.02em;
    }}
    .code-item.active .code-label {{ color: var(--teal); }}
    .code-count {{
      font-size: 11.5px;
      padding: 1px 6px;
      border-radius: 3px;
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text-2);
    }}
    .code-item.active .code-count {{
      background: var(--teal-mist);
      border-color: rgba(15, 92, 110, 0.25);
      color: var(--teal);
      font-weight: 600;
    }}

    .rail-footer {{
      margin-top: auto;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 7px;
    }}
    .health-pill {{
      display: flex;
      align-items: center;
      gap: 7px;
      width: 100%;
      padding: 6px 9px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-2);
      font-size: 11.5px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
      text-align: left;
    }}
    .health-pill:hover {{ border-color: var(--border-strong); color: var(--text); }}
    .status-dot {{
      width: 7px;
      height: 7px;
      border-radius: 999px;
      background: var(--green);
      flex: 0 0 auto;
    }}
    .status-dot.warn {{ background: var(--amber); }}
    .status-dot.bad {{ background: var(--crimson); }}

    /* Buttons */
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      height: 32px;
      padding: 0 12px;
      border-radius: var(--radius-sm);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid transparent;
      white-space: nowrap;
      transition: background 0.12s, border-color 0.12s;
    }}
    .btn-primary {{
      background: var(--teal);
      color: #FFFFFF;
    }}
    .btn-primary:hover {{ background: var(--teal-hover); text-decoration: none; }}
    .btn-secondary {{
      background: var(--surface);
      color: var(--text);
      border-color: var(--border);
      box-shadow: var(--shadow-xs);
    }}
    .btn-secondary:hover {{ border-color: var(--border-strong); background: #FAFAFA; text-decoration: none; }}
    .btn-ghost {{
      background: transparent;
      color: var(--text-2);
      border-color: transparent;
      padding: 0 8px;
    }}
    .btn-ghost:hover {{ background: var(--rail); color: var(--text); }}
    .btn-full {{ width: 100%; }}

    /* Center Main Editorial Workspace */
    .main {{
      min-width: 0;
      padding: 22px 26px 40px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}
    .masthead {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .masthead-copy {{ min-width: 0; flex: 1 1 320px; }}
    .masthead h1 {{
      margin: 0;
      font-size: 24px;
      line-height: 1.22;
      font-weight: 650;
      letter-spacing: -0.022em;
      color: var(--text);
    }}
    .masthead p {{
      margin: 5px 0 0;
      font-size: 13px;
      color: var(--text-2);
    }}
    .masthead-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex: 0 0 auto;
    }}
    .search-box {{
      position: relative;
      display: flex;
      align-items: center;
    }}
    .search-box svg {{
      position: absolute;
      left: 9px;
      width: 14px;
      height: 14px;
      color: var(--text-3);
      pointer-events: none;
    }}
    .search-input {{
      width: 210px;
      height: 32px;
      padding: 0 46px 0 30px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--text);
      font-size: 12.5px;
      box-shadow: var(--shadow-xs);
      outline: none;
    }}
    .search-input:focus {{ border-color: var(--teal); box-shadow: 0 0 0 2px rgba(15, 92, 110, 0.12); }}
    .search-kbd {{
      position: absolute;
      right: 7px;
      padding: 1px 5px;
      border-radius: 3px;
      border: 1px solid var(--border);
      background: var(--rail);
      font-family: var(--mono);
      font-size: 10px;
      color: var(--text-3);
      pointer-events: none;
    }}

    /* Unboxed Editorial Metric Strip */
    .metric-strip {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
      padding: 14px 0;
    }}
    .metric-cell {{
      padding: 0 18px;
      border-left: 1px solid var(--border);
      min-width: 0;
    }}
    .metric-cell:first-child {{ padding-left: 2px; border-left: 0; }}
    .metric-value {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 26px;
      line-height: 1.15;
      font-weight: 600;
      letter-spacing: -0.025em;
      color: var(--text);
    }}
    .metric-value.alert {{ color: var(--crimson); }}
    .metric-label {{
      margin-top: 3px;
      font-size: 12px;
      color: var(--text-2);
    }}
    .metric-label.alert {{ color: var(--crimson); font-weight: 500; }}

    /* Section Header */
    .sec-head {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 9px;
    }}
    .sec-eyebrow {{
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--text-2);
    }}
    .sec-meta {{
      font-size: 11.5px;
      color: var(--text-3);
      font-variant-numeric: tabular-nums;
    }}

    /* Spotlight 3-Card Deck */
    .spotlight-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
    }}
    .spot-card {{
      display: flex;
      flex-direction: column;
      gap: 8px;
      padding: 14px 15px;
      border: 1px solid var(--border);
      border-radius: var(--radius);
      background: var(--surface);
      box-shadow: var(--shadow-xs);
      cursor: pointer;
      text-align: left;
      transition: border-color 0.14s, background 0.14s;
      min-width: 0;
    }}
    .spot-card:hover {{ border-color: var(--border-strong); }}
    .spot-card.selected {{
      border-color: var(--teal);
      box-shadow: 0 0 0 1px var(--teal), var(--shadow-xs);
    }}
    .spot-eyebrow {{
      font-family: var(--mono);
      font-size: 11px;
      color: var(--text-3);
      line-height: 1.35;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .spot-card.selected .spot-eyebrow {{ color: var(--teal); font-weight: 500; }}
    .spot-title {{
      font-size: 14px;
      font-weight: 600;
      line-height: 1.35;
      color: var(--text);
      display: -webkit-box;
      -webkit-line-clamp: 3;
      -webkit-box-orient: vertical;
      overflow: hidden;
      min-height: 3.9em;
    }}
    .spot-date {{
      margin-top: auto;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      color: var(--text-3);
    }}

    /* 3-Column Analytical Insight Deck (B+C Hybrid) */
    .lane-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }}
    .lane-tabs {{
      display: inline-flex;
      align-items: center;
      background: var(--rail);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 2px;
      gap: 2px;
      max-width: 100%;
      overflow-x: auto;
    }}
    .lane-tab {{
      border: 0;
      background: transparent;
      color: var(--text-2);
      font-size: 12px;
      font-weight: 500;
      padding: 5px 10px;
      border-radius: 3px;
      cursor: pointer;
      white-space: nowrap;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: background 0.12s, color 0.12s;
    }}
    .lane-tab:hover {{ color: var(--text); }}
    .lane-tab.active {{
      background: var(--surface);
      color: var(--teal);
      font-weight: 600;
      box-shadow: var(--shadow-xs);
    }}
    .lane-tab .lane-cnt {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11px;
      color: var(--text-3);
    }}
    .lane-tab.active .lane-cnt {{ color: var(--teal); }}

    .charts-grid {{
      display: grid;
      grid-template-columns: minmax(0, 1.12fr) minmax(0, 1.02fr) minmax(0, 0.86fr);
      gap: 12px;
    }}
    .applicant-list {{ display: flex; flex-direction: column; gap: 9px; }}
    .applicant-row {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      width: 100%;
      padding: 3px 5px;
      border: 1px solid transparent;
      border-radius: var(--radius-sm);
      background: transparent;
      cursor: pointer;
      text-align: left;
      transition: background 0.12s, border-color 0.12s;
    }}
    .applicant-row:hover {{ background: var(--canvas); border-color: var(--border); }}
    .applicant-row.active {{ background: var(--teal-mist); border-color: rgba(15, 92, 110, 0.3); }}
    .quick-tabs {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      flex-wrap: wrap;
    }}
    .qtab {{
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text-2);
      font-size: 11.5px;
      font-weight: 500;
      padding: 3px 8px;
      border-radius: 3px;
      cursor: pointer;
      white-space: nowrap;
    }}
    .qtab:hover {{ border-color: var(--border-strong); color: var(--text); }}
    .qtab.active {{
      background: var(--teal-mist);
      border-color: rgba(15, 92, 110, 0.35);
      color: var(--teal);
      font-weight: 600;
    }}
    .qtab.alert.active {{
      background: var(--crimson-bg);
      border-color: var(--crimson-bd);
      color: var(--crimson);
    }}
    .th-sort {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      border: 0;
      padding: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      letter-spacing: inherit;
      text-transform: inherit;
      cursor: pointer;
      white-space: nowrap;
    }}
    .th-sort:hover {{ color: var(--teal); }}
    .sort-ind {{ font-size: 9px; opacity: 0.7; }}
    .col-type {{ width: 78px; }}
    .col-code {{ width: 56px; }}
    .col-meta {{ width: 148px; }}
    .cell-meta {{
      font-size: 11.5px;
      color: var(--text-3);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .cell-meta.class1 {{ color: var(--crimson); font-weight: 500; }}
    .code-tag {{
      display: inline-block;
      padding: 1px 5px;
      border-radius: 3px;
      border: 1px solid var(--border);
      background: var(--canvas);
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 600;
      color: var(--text-2);
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow-xs);
      padding: 15px 16px;
      min-width: 0;
    }}
    .card-head {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 12px;
    }}
    .card-title {{
      margin: 0;
      font-size: 14px;
      font-weight: 600;
      letter-spacing: -0.01em;
      color: var(--text);
    }}
    .card-sub {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      color: var(--text-3);
      white-space: nowrap;
    }}

    /* Horizontal MAUDE Cluster Bars */
    .cluster-list {{ display: flex; flex-direction: column; gap: 9px; }}
    .cluster-row {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      width: 100%;
      padding: 3px 5px;
      border: 1px solid transparent;
      border-radius: var(--radius-sm);
      background: transparent;
      cursor: pointer;
      text-align: left;
      transition: background 0.12s, border-color 0.12s;
    }}
    .cluster-row:hover {{ background: var(--canvas); border-color: var(--border); }}
    .cluster-row.active {{ background: var(--teal-mist); border-color: rgba(15, 92, 110, 0.3); }}
    .cluster-meta {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px;
      font-size: 12px;
    }}
    .cluster-name {{
      color: var(--text);
      font-weight: 500;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .cluster-stat {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      color: var(--text-2);
      white-space: nowrap;
      flex: 0 0 auto;
    }}
    .bar-track {{
      width: 100%;
      height: 6px;
      border-radius: 3px;
      background: #F1F5F9;
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      border-radius: 3px;
      background: var(--teal);
      transition: width 0.2s ease;
    }}
    .bar-fill.muted {{ background: var(--slate-bar); }}
    .bar-fill.faint {{ background: var(--slate-soft); }}

    /* Vertical Product Code Bar Chart */
    .vbars {{
      display: grid;
      grid-template-columns: repeat(7, minmax(0, 1fr));
      gap: 8px;
      align-items: end;
      height: 184px;
      padding-top: 22px;
    }}
    .vbar-col {{
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      height: 100%;
      gap: 6px;
      border: 0;
      padding: 0;
      background: transparent;
      cursor: pointer;
    }}
    .vbar-wrap {{
      flex: 1 1 auto;
      width: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      gap: 4px;
      min-height: 0;
    }}
    .vbar-val {{
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11px;
      color: var(--text-2);
    }}
    .vbar-stick {{
      width: 72%;
      max-width: 30px;
      min-height: 3px;
      border-radius: 2px 2px 0 0;
      background: var(--teal-mid);
      transition: background 0.14s, transform 0.14s;
    }}
    .vbar-col.top .vbar-stick {{ background: var(--teal); }}
    .vbar-col.low .vbar-stick {{ background: var(--slate-bar); }}
    .vbar-col:hover .vbar-stick {{ background: var(--teal-hover); }}
    .vbar-col.active .vbar-stick {{ background: var(--teal); outline: 2px solid var(--teal-mist); }}
    .vbar-label {{
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 600;
      color: var(--text-2);
    }}
    .vbar-col.active .vbar-label {{ color: var(--teal); }}

    /* Signal Feed Table Card */
    .feed-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow-xs);
      overflow: hidden;
    }}
    .feed-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 13px 16px;
      border-bottom: 1px solid var(--border);
      flex-wrap: wrap;
    }}
    .feed-head-left {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; min-width: 0; }}
    .feed-title {{ margin: 0; font-size: 14px; font-weight: 600; color: var(--text); }}
    .feed-count {{ font-family: var(--mono); font-size: 11.5px; color: var(--text-3); }}
    .active-chips {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
    .filter-chip {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 2px 7px;
      border-radius: 3px;
      border: 1px solid rgba(15, 92, 110, 0.25);
      background: var(--teal-mist);
      color: var(--teal);
      font-family: var(--mono);
      font-size: 11px;
      cursor: pointer;
    }}
    .filter-chip:hover {{ border-color: var(--teal); }}

    .table-wrap {{ width: 100%; overflow-x: auto; }}
    table.signal-table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    .signal-table thead th {{
      text-align: left;
      padding: 7px 9px;
      font-size: 10px;
      font-weight: 600;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--text-3);
      background: #FAFAFA;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }}
    .signal-table tbody tr {{
      border-bottom: 1px solid var(--border);
      cursor: pointer;
      transition: background 0.1s;
    }}
    .signal-table tbody tr:last-child {{ border-bottom: 0; }}
    .signal-table tbody tr:hover {{ background: #F7FBFC; }}
    .signal-table tbody tr.selected {{ background: var(--teal-mist); }}
    .signal-table td {{
      padding: 8.5px 9px;
      vertical-align: middle;
      font-size: 12px;
      color: var(--text-2);
    }}
    .col-id {{ width: 112px; }}
    .col-app {{ width: 128px; }}
    .col-title {{ width: auto; }}
    .col-date {{ width: 90px; white-space: nowrap; }}
    .col-badge {{ width: 82px; }}

    .id-pill {{
      display: inline-block;
      max-width: 100%;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      padding: 2px 6px;
      border-radius: 3px;
      border: 1px solid var(--border);
      background: var(--rail);
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 11.5px;
      font-weight: 500;
      color: var(--text);
    }}
    .id-pill.class1 {{
      color: var(--crimson);
      background: var(--crimson-bg);
      border-color: var(--crimson-bd);
    }}
    .cell-applicant {{
      font-weight: 600;
      color: var(--text);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .cell-title {{
      color: var(--text-2);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .type-badge {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 3px;
      font-size: 11px;
      font-weight: 600;
      white-space: nowrap;
      border: 1px solid var(--border);
      background: var(--rail);
      color: var(--text-2);
    }}
    .type-badge.k510 {{
      color: var(--teal);
      background: var(--teal-mist);
      border-color: rgba(15, 92, 110, 0.22);
    }}
    .type-badge.class1 {{
      color: var(--crimson);
      background: var(--crimson-bg);
      border-color: var(--crimson-bd);
    }}
    .type-badge.maude {{
      color: var(--amber);
      background: var(--amber-bg);
      border-color: var(--amber-bd);
    }}

    .empty-state {{
      padding: 36px 20px;
      text-align: center;
      color: var(--text-2);
    }}
    .empty-state p {{ margin: 0 0 12px; }}

    .pagination {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 10px 14px;
      border-top: 1px solid var(--border);
      background: #FAFAFA;
      flex-wrap: wrap;
    }}
    .page-meta {{ font-family: var(--mono); font-size: 11.5px; color: var(--text-3); }}
    .page-controls {{ display: flex; align-items: center; gap: 6px; }}
    .page-select {{
      height: 28px;
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--text);
      font-size: 12px;
      padding: 0 6px;
    }}

    /* Footer / Health Telemetry */
    .footer-block {{
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding-top: 4px;
    }}
    details.health-details {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow-xs);
    }}
    details.health-details summary {{
      padding: 10px 14px;
      cursor: pointer;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--text);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      list-style: none;
    }}
    details.health-details summary::-webkit-details-marker {{ display: none; }}
    .health-table-wrap {{ overflow-x: auto; border-top: 1px solid var(--border); }}
    table.health-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 11px;
    }}
    .health-table th, .health-table td {{
      padding: 6px 7px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      white-space: nowrap;
    }}
    .health-table th {{
      font-size: 9.5px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: var(--text-3);
      background: #FAFAFA;
    }}
    .health-table td.health-err-cell {{
      white-space: normal;
      word-break: break-word;
      max-width: 150px;
    }}
    .health-table tbody tr:last-child td {{ border-bottom: 0; }}
    .status-ok {{ color: var(--green); font-weight: 600; }}
    .status-err {{ color: var(--crimson); font-weight: 600; }}

    .disclaimer {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 11.5px;
      color: var(--text-3);
      line-height: 1.5;
      padding: 0 2px;
    }}
    .disclaimer-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }}

    /* Right Reading Drawer (sticky on desktop, slide-over below 1220px) */
    .drawer {{
      position: sticky;
      top: 0;
      height: 100vh;
      background: var(--surface);
      border-left: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }}
    .drawer-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 16px 20px 12px;
      border-bottom: 1px solid var(--border);
    }}
    .drawer-badge {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 8px;
      border-radius: 3px;
      font-family: var(--mono);
      font-size: 11px;
      font-weight: 600;
      color: var(--teal);
      background: var(--teal-mist);
      border: 1px solid rgba(15, 92, 110, 0.2);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: calc(100% - 36px);
    }}
    .drawer-badge.class1 {{
      color: var(--crimson);
      background: var(--crimson-bg);
      border-color: var(--crimson-bd);
    }}
    .drawer-badge.maude {{
      color: var(--amber);
      background: var(--amber-bg);
      border-color: var(--amber-bd);
    }}
    .drawer-close {{
      width: 28px;
      height: 28px;
      border: 1px solid transparent;
      border-radius: var(--radius-sm);
      background: transparent;
      color: var(--text-3);
      font-size: 18px;
      line-height: 1;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex: 0 0 auto;
    }}
    .drawer-close:hover {{ background: var(--rail); color: var(--text); }}
    .drawer-body {{
      flex: 1 1 auto;
      overflow-y: auto;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }}
    .drawer-title {{
      margin: 0;
      font-size: 19px;
      line-height: 1.28;
      font-weight: 650;
      letter-spacing: -0.015em;
      color: var(--text);
      word-break: break-word;
    }}
    .drawer-subdate {{
      margin-top: 6px;
      font-family: var(--mono);
      font-variant-numeric: tabular-nums;
      font-size: 12px;
      color: var(--text-3);
    }}
    .spec-grid {{
      display: flex;
      flex-direction: column;
      border-top: 1px solid var(--border);
      border-bottom: 1px solid var(--border);
    }}
    .spec-row {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      padding: 9px 0;
      border-bottom: 1px solid var(--border);
      font-size: 12.5px;
    }}
    .spec-row:last-child {{ border-bottom: 0; }}
    .spec-k {{ color: var(--text-3); flex: 0 0 auto; }}
    .spec-v {{
      color: var(--text);
      font-weight: 500;
      text-align: right;
      word-break: break-word;
    }}
    .spec-pill {{
      display: inline-block;
      padding: 1px 6px;
      border-radius: 3px;
      border: 1px solid var(--border);
      background: var(--rail);
      font-family: var(--mono);
      font-size: 11px;
    }}
    .summary-label {{
      font-size: 10.5px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--text-2);
      margin-bottom: 6px;
    }}
    .summary-text {{
      margin: 0;
      font-size: 13.5px;
      line-height: 1.62;
      color: var(--text-2);
      word-break: break-word;
    }}
    .drawer-foot {{
      padding: 14px 20px 18px;
      border-top: 1px solid var(--border);
      background: var(--surface);
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .drawer-secondary {{
      text-align: center;
      font-size: 12px;
      color: var(--text-3);
    }}
    .drawer-secondary button {{
      border: 0;
      background: transparent;
      color: var(--teal);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      padding: 0;
      text-decoration: underline;
    }}

    /* Overlays & Modal */
    .backdrop {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(17, 24, 39, 0.28);
      z-index: 45;
    }}
    .backdrop.open {{ display: block; }}

    .modal-wrap {{
      display: none;
      position: fixed;
      inset: 0;
      z-index: 70;
      align-items: center;
      justify-content: center;
      padding: 16px;
      background: rgba(17, 24, 39, 0.34);
    }}
    .modal-wrap.open {{ display: flex; }}
    .modal-card {{
      width: 100%;
      max-width: 440px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      box-shadow: var(--shadow-lg);
      padding: 20px 22px;
    }}
    .modal-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 10px;
    }}
    .modal-head h3 {{ margin: 0; font-size: 16px; font-weight: 650; }}
    .modal-body {{ font-size: 13px; color: var(--text-2); line-height: 1.55; margin: 0 0 16px; }}

    .toast {{
      position: fixed;
      bottom: 20px;
      left: 50%;
      transform: translateX(-50%) translateY(14px);
      background: var(--text);
      color: #FFFFFF;
      padding: 8px 14px;
      border-radius: var(--radius-sm);
      font-size: 12.5px;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.16s, transform 0.16s;
      z-index: 80;
      white-space: nowrap;
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    @media (max-width: 1520px) {{
      #lane-hint {{ display: none; }}
    }}

    @media (max-width: 1360px) {{
      .charts-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .charts-grid .card-applicants {{ grid-column: 1 / -1; }}
      .col-meta {{ display: none; }}
    }}

    /* Responsive: tablet / narrow desktop */
    @media (max-width: 1219px) {{
      .app-shell {{
        grid-template-columns: 224px minmax(0, 1fr);
      }}
      .drawer {{
        position: fixed;
        top: 0;
        right: 0;
        width: min(400px, 92vw);
        height: 100vh;
        z-index: 60;
        box-shadow: var(--shadow-lg);
        transform: translateX(100%);
        transition: transform 0.2s ease;
      }}
      .drawer.open {{ transform: translateX(0); }}
    }}

    /* Responsive: mobile & small tablet */
    @media (max-width: 960px) {{
      .mobile-bar {{ display: flex; }}
      .app-shell {{ grid-template-columns: minmax(0, 1fr); }}
      .rail {{
        position: fixed;
        top: 0;
        left: 0;
        width: min(280px, 84vw);
        height: 100vh;
        z-index: 60;
        box-shadow: var(--shadow-lg);
        transform: translateX(-100%);
        transition: transform 0.2s ease;
      }}
      .rail.open {{ transform: translateX(0); }}
      .main {{ padding: 16px 14px 36px; gap: 16px; }}
      .masthead h1 {{ font-size: 20px; }}
      .masthead-actions {{ width: 100%; flex-wrap: wrap; }}
      .masthead-actions .btn-primary {{ display: none; }}
      .search-box {{ flex: 1 1 180px; }}
      .search-input {{ width: 100%; padding-right: 10px; }}
      .search-kbd {{ display: none; }}
      .metric-strip {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
        row-gap: 14px;
      }}
      .metric-cell {{ padding: 0 12px; }}
      .metric-cell:nth-child(odd) {{ padding-left: 2px; border-left: 0; }}
      .metric-value {{ font-size: 22px; }}
      .spotlight-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .spot-title {{ min-height: 0; }}
      .charts-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .col-type, .col-code, .col-app, .col-meta, .col-badge {{ display: none; }}
      .col-id {{ width: 104px; }}
      .col-date {{ width: 88px; font-size: 11px; }}
      .signal-table td {{ padding: 9px 8px; }}
      .signal-table thead th {{ padding: 7px 8px; }}
    }}
  </style>
</head>
<body>
  <header class="mobile-bar">
    <div class="mobile-bar-left">
      <button type="button" class="icon-btn" id="mobile-menu-btn" aria-label="Open navigation">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 4h12M2 8h12M2 12h12"/></svg>
      </button>
      <span class="brand-name">MedDev Signal</span>
    </div>
    <button type="button" class="btn btn-primary" style="height:30px;padding:0 10px;font-size:12px;" data-action="newsletter">Subscribe</button>
  </header>

  <div class="backdrop" id="backdrop"></div>

  <div class="app-shell">
    <!-- Left Slim Rail -->
    <aside class="rail" id="nav-rail" aria-label="Primary navigation">
      <div class="brand">
        <svg class="brand-mark" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="9"/>
          <path d="M12 5v14M7.5 9.5h9M7.5 14.5h9"/>
          <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none"/>
        </svg>
        <span class="brand-name">MedDev Signal</span>
      </div>

      <div>
        <div class="rail-section-title"><span>Views</span></div>
        <nav class="rail-nav" id="primary-nav">
          <button type="button" class="nav-item active" data-view="overview">
            <span class="nav-item-left">
              <svg class="nav-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="2" y="2" width="5" height="5" rx="1"/><rect x="9" y="2" width="5" height="5" rx="1"/><rect x="2" y="9" width="5" height="5" rx="1"/><rect x="9" y="9" width="5" height="5" rx="1"/></svg>
              <span>Overview</span>
            </span>
            <span class="nav-count" id="nav-cnt-overview">{len(items):,}</span>
          </button>
          <button type="button" class="nav-item" data-view="510k">
            <span class="nav-item-left">
              <svg class="nav-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 1.8l5 2v4.3c0 3.2-2.2 5.4-5 6.3-2.8-.9-5-3.1-5-6.3V3.8l5-2z"/><path d="M5.8 8.2l1.6 1.6 3.1-3.3"/></svg>
              <span>510(k) Clearances</span>
            </span>
            <span class="nav-count" id="nav-cnt-510k">{k510_count:,}</span>
          </button>
          <button type="button" class="nav-item" data-view="maude">
            <span class="nav-item-left">
              <svg class="nav-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M2 12h12M3.5 9.5V7M8 9.5V4M12.5 9.5V6"/></svg>
              <span>MAUDE Safety</span>
            </span>
            <span class="nav-count" id="nav-cnt-maude">{maude_count:,}</span>
          </button>
          <button type="button" class="nav-item alert-item" data-view="class1">
            <span class="nav-item-left">
              <svg class="nav-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M8 2.2l6.2 11.2H1.8L8 2.2z"/><path d="M8 6.5v3.2M8 11.4v.2"/></svg>
              <span>Class I Watch</span>
            </span>
            <span class="nav-count" id="nav-cnt-class1">{class1_count:,}</span>
          </button>
          <button type="button" class="nav-item" data-view="clinical">
            <span class="nav-item-left">
              <svg class="nav-icon" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 2.5h10v11H3z"/><path d="M5.5 6h5M5.5 8.5h5M5.5 11h3"/></svg>
              <span>Clinical &amp; PubMed</span>
            </span>
            <span class="nav-count" id="nav-cnt-clinical">{clinical_count:,}</span>
          </button>
        </nav>
      </div>

      <div>
        <div class="rail-section-title">
          <span>Tracked FDA Codes</span>
          <span>Class II</span>
        </div>
        <div class="codes-list" id="codes-rail">{code_rail_html}</div>
      </div>

      <div class="rail-footer">
        <button type="button" class="health-pill" id="jump-health-btn" title="Jump to pipeline source health">
          <span class="status-dot" id="rail-health-dot"></span>
          <span id="rail-health-label">{html.escape(health_pill_text)}</span>
        </button>
        <button type="button" class="btn btn-secondary btn-full" id="export-csv-btn">
          <svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M8 2v8M4.8 7L8 10.2 11.2 7M2.5 13h11"/></svg>
          <span>Export Audit CSV</span>
        </button>
      </div>
    </aside>

    <!-- Center Editorial Brief -->
    <main class="main">
      <header class="masthead">
        <div class="masthead-copy">
          <h1>Weekly Regulatory Brief · {esc_issue}</h1>
          <p>FDA 510(k), MAUDE &amp; Class I signals across 7 verified orthopedic &amp; surgical robotics codes.</p>
        </div>
        <div class="masthead-actions">
          <label class="search-box" aria-label="Search signals">
            <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="7" cy="7" r="4.8"/><path d="M10.8 10.8L14 14"/></svg>
            <input type="search" id="search-input" class="search-input" placeholder="Search K-number, MDR..." autocomplete="off" />
            <span class="search-kbd">⌘K</span>
          </label>
          <button type="button" class="btn btn-primary" data-action="newsletter">Subscribe Free</button>
        </div>
      </header>

      <div class="lane-bar" aria-label="T-lane switcher">
        <div class="lane-tabs" id="lane-tabs" role="tablist">
          <button type="button" class="lane-tab active" data-lane="all" role="tab">
            <span>All Lanes</span><span class="lane-cnt" id="lane-cnt-all">{len(items):,}</span>
          </button>
          <button type="button" class="lane-tab" data-lane="primary" role="tab">
            <span>Primary: 7 Ortho &amp; Robotics</span><span class="lane-cnt" id="lane-cnt-primary">{primary_count:,}</span>
          </button>
          <button type="button" class="lane-tab" data-lane="secondary" role="tab">
            <span>Secondary: Cross-MedTech &amp; Class I</span><span class="lane-cnt" id="lane-cnt-secondary">{secondary_count:,}</span>
          </button>
        </div>
        <span class="sec-meta mono" id="lane-hint">Showing both primary &amp; secondary lanes</span>
      </div>

      <section class="metric-strip" aria-label="Weekly regulatory metrics">
        <div class="metric-cell">
          <div class="metric-value" id="kpi-510k">{k510_count:,}</div>
          <div class="metric-label">Clearances (180d)</div>
        </div>
        <div class="metric-cell">
          <div class="metric-value" id="kpi-maude">{int(maude_total):,}</div>
          <div class="metric-label">MAUDE Reports ({html.escape(str(maude_window))}d)</div>
        </div>
        <div class="metric-cell">
          <div class="metric-value alert" id="kpi-class1">{class1_count:,}</div>
          <div class="metric-label alert">Class I Recalls</div>
        </div>
        <div class="metric-cell">
          <div class="metric-value" id="kpi-archive">{archive_total_int:,}</div>
          <div class="metric-label">Total Archive</div>
        </div>
      </section>

      <section aria-label="Featured 510(k) spotlight">
        <div class="sec-head">
          <span class="sec-eyebrow">Featured 510(k) Spotlight</span>
          <span class="sec-meta" id="spotlight-updated">Updated {esc_generated[:10] if len(esc_generated) >= 10 else esc_generated}</span>
        </div>
        <div class="spotlight-grid" id="spotlight-grid"></div>
      </section>

      <section class="charts-grid" aria-label="Regulatory signal analytics">
        <div class="card">
          <div class="card-head">
            <h2 class="card-title">MAUDE Failure Modes ({html.escape(str(maude_window))}d)</h2>
            <span class="card-sub" id="maude-n-label">n = {int(maude_total):,}</span>
          </div>
          <div class="cluster-list" id="cluster-chart"></div>
        </div>
        <div class="card">
          <div class="card-head">
            <h2 class="card-title">Signals by Product Code</h2>
            <span class="card-sub">7 Codes</span>
          </div>
          <div class="vbars" id="code-chart"></div>
        </div>
        <div class="card card-applicants">
          <div class="card-head">
            <h2 class="card-title">Top Active Applicants</h2>
            <span class="card-sub" id="applicants-sub">Top 5</span>
          </div>
          <div class="applicant-list" id="applicant-chart"></div>
        </div>
      </section>

      <section class="feed-card" aria-label="Regulatory signal feed">
        <div class="feed-head">
          <div class="feed-head-left">
            <h2 class="feed-title" id="feed-heading">Recent Regulatory Signal Feed</h2>
            <span class="feed-count" id="feed-count">Showing 0 of 0</span>
            <div class="active-chips" id="active-chips"></div>
          </div>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <div class="quick-tabs" id="quick-tabs">
              <button type="button" class="qtab active" data-qview="overview">All</button>
              <button type="button" class="qtab" data-qview="510k">510(k)</button>
              <button type="button" class="qtab" data-qview="maude">MAUDE</button>
              <button type="button" class="qtab alert" data-qview="class1">Class I</button>
            </div>
            <button type="button" class="btn btn-ghost hidden" id="reset-filters-btn" style="height:26px;font-size:12px;">Reset</button>
          </div>
        </div>

        <div class="table-wrap">
          <table class="signal-table">
            <thead>
              <tr>
                <th class="col-id"><button type="button" class="th-sort" data-sort="official_id">Official ID <span class="sort-ind" id="sort-official_id"></span></button></th>
                <th class="col-type">Type</th>
                <th class="col-code">Code</th>
                <th class="col-title">Device / Signal</th>
                <th class="col-app"><button type="button" class="th-sort" data-sort="applicant">Applicant <span class="sort-ind" id="sort-applicant"></span></button></th>
                <th class="col-date"><button type="button" class="th-sort" data-sort="event_date">Date <span class="sort-ind" id="sort-event_date">&#9662;</span></button></th>
                <th class="col-meta">Predicate / Mode</th>
              </tr>
            </thead>
            <tbody id="signal-tbody"></tbody>
          </table>
        </div>
        <div class="empty-state hidden" id="empty-state">
          <p>No signals match the active filters.</p>
          <button type="button" class="btn btn-secondary" id="empty-reset-btn">Clear filters</button>
        </div>

        <div class="pagination">
          <span class="page-meta" id="page-meta">Page 1 of 1</span>
          <div class="page-controls">
            <label for="page-size" style="font-size:11.5px;color:var(--text-3);">Rows</label>
            <select id="page-size" class="page-select">
              <option value="25" selected>25</option>
              <option value="50">50</option>
              <option value="100">100</option>
            </select>
            <button type="button" class="btn btn-secondary" id="prev-page" style="height:28px;padding:0 10px;">Prev</button>
            <button type="button" class="btn btn-secondary" id="next-page" style="height:28px;padding:0 10px;">Next</button>
          </div>
        </div>
      </section>

      <footer class="footer-block" id="health-section">
        <details class="health-details" id="health-details">
          <summary>
            <span>Source Health &amp; Run Telemetry (RunHealthReport)</span>
            <span class="mono" style="font-size:11.5px;color:var(--text-3);" id="health-summary-meta">{html.escape(health_pill_text)} · dropped_invalid={dropped_invalid} · filtered={dropped_filtered}</span>
          </summary>
          <div class="health-table-wrap">
            <table class="health-table">
              <thead>
                <tr>
                  <th>Source</th>
                  <th>Status</th>
                  <th>Fetched</th>
                  <th>Accepted</th>
                  <th>Dropped</th>
                  <th>Window</th>
                  <th>Latency</th>
                  <th>Error</th>
                </tr>
              </thead>
              <tbody id="health-tbody"></tbody>
            </table>
          </div>
        </details>

        <div class="disclaimer">
          <div><strong>Regulatory &amp; Compliance Disclaimer:</strong> Aggregates public data from openFDA (510(k), MAUDE, Recall), ClinicalTrials.gov, PubMed, and industry RSS feeds for research purposes only. Not legal, regulatory, or medical advice. Always verify official records directly via FDA portals.</div>
          <div class="disclaimer-row">
            <span>Maintained by {author_html} · Zero Login Wall · Updated <span class="mono">{esc_generated}</span></span>
            <button type="button" class="btn btn-ghost" style="height:24px;font-size:11.5px;color:var(--teal);" data-action="inquiry">Request Custom Brief ↗</button>
          </div>
        </div>
      </footer>
    </main>

    <!-- Right Slide-Over Reading Drawer (Open by default on >=1220px) -->
    <aside class="drawer" id="detail-drawer" role="dialog" aria-label="Regulatory signal detail" aria-hidden="false">
      <div class="drawer-head">
        <span class="drawer-badge" id="drawer-badge">Select a signal</span>
        <button type="button" class="drawer-close" id="drawer-close" aria-label="Close detail">&times;</button>
      </div>
      <div class="drawer-body" id="drawer-body"></div>
      <div class="drawer-foot" id="drawer-foot"></div>
    </aside>
  </div>

  <!-- Minimal Notice Modal for unconfigured CTAs -->
  <div class="modal-wrap" id="cta-modal" role="dialog" aria-modal="true" aria-hidden="true">
    <div class="modal-card">
      <div class="modal-head">
        <h3 id="modal-title">Subscribe Free</h3>
        <button type="button" class="drawer-close" id="modal-close" aria-label="Close modal">&times;</button>
      </div>
      <p class="modal-body" id="modal-body"></p>
      <div style="display:flex;justify-content:flex-end;gap:8px;">
        <button type="button" class="btn btn-primary" id="modal-ok">Got it</button>
      </div>
    </div>
  </div>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script id="intel-data" type="application/json">{embedded_json}</script>
  <script>
    (function () {{
      "use strict";

      var DATA = JSON.parse(document.getElementById("intel-data").textContent || "{{}}");
      var ITEMS = Array.isArray(DATA.items) ? DATA.items : [];
      var CODES_META = DATA.product_codes || {{}};
      var CODE_ORDER = Array.isArray(DATA.code_order) ? DATA.code_order : ["OLO","HAW","HRS","NKB","GWO","MAX","ODP"];
      var CLUSTERS = Array.isArray(DATA.maude_clusters) ? DATA.maude_clusters : [];
      var HEALTH_SOURCES = Array.isArray(DATA.health_sources) ? DATA.health_sources : [];
      var CTA = DATA.cta || {{}};

      var SOURCE_LABELS = {{
        openfda_510k: "openFDA 510(k)",
        openfda_event: "openFDA MAUDE",
        openfda_recall: "openFDA Recall",
        clinicaltrials_v2: "ClinicalTrials.gov",
        pubmed: "PubMed",
        medtechdive: "MedTech Dive",
        orthospinenews: "Ortho Spine News"
      }};

      var CLUSTER_LABEL_MAP = {{}};
      CLUSTERS.forEach(function (c) {{
        if (c && c.cluster_key) CLUSTER_LABEL_MAP[c.cluster_key] = c.label || c.cluster_key;
      }});

      var CSV_COLS = [
        "official_id","id_type","tab_lane","product_codes","title",
        "applicant_or_sponsor","event_date","recall_class","maude_cluster",
        "predicate_hint","url","summary","first_seen_at","last_seen_at"
      ];

      var state = {{
        lane: "all",
        view: "overview",
        code: "",
        cluster: "",
        applicant: "",
        query: "",
        sortBy: "event_date",
        sortDir: "desc",
        page: 1,
        pageSize: 25,
        selectedId: ""
      }};

      var telemetry = (window.MedDevTelemetry = window.MedDevTelemetry || {{
        events: [],
        emit: function (name, detail) {{
          var entry = {{ event: name, ts: new Date().toISOString(), detail: detail || {{}} }};
          this.events.push(entry);
          try {{
            window.dispatchEvent(new CustomEvent("meddev:" + name, {{ detail: entry }}));
          }} catch (e) {{}}
        }}
      }});

      function cleanDisplay(v) {{
        if (v === null || v === undefined) return "";
        return String(v).replace(/[\\ufffd\\u00bf]/g, "").replace(/\\s+/g, " ").trim();
      }}

      function esc(v) {{
        return cleanDisplay(v)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }}

      function safeUrl(u) {{
        if (typeof u !== "string") return "";
        var s = u.trim();
        return (s.indexOf("https://") === 0 || s.indexOf("http://") === 0) && s.length > 8 ? s : "";
      }}

      function showToast(msg) {{
        var el = document.getElementById("toast");
        if (!el) return;
        el.textContent = msg;
        el.classList.add("show");
        clearTimeout(showToast._t);
        showToast._t = setTimeout(function () {{ el.classList.remove("show"); }}, 2400);
      }}

      function fmtDate(d) {{
        var s = cleanDisplay(d);
        if (!s) return "-";
        return s.slice(0, 10);
      }}

      function badgeInfo(item) {{
        if (item.recall_class === "Class I") return {{ text: "Class I Recall", cls: "class1" }};
        if (item.id_type === "510k") return {{ text: "510(k) Clearance", cls: "k510" }};
        if (item.id_type === "mdr_report_key") return {{ text: "MAUDE Event", cls: "maude" }};
        if (item.id_type === "nct" || item.source_id === "clinicaltrials_v2") return {{ text: "Clinical Trial", cls: "" }};
        if (item.id_type === "pmid" || item.source_id === "pubmed") return {{ text: "PubMed", cls: "" }};
        if (item.id_type === "recall") return {{ text: item.recall_class || "Recall", cls: "maude" }};
        return {{ text: "Industry News", cls: "" }};
      }}

      function isClinicalItem(item) {{
        return (
          item.id_type === "nct" ||
          item.id_type === "pmid" ||
          item.id_type === "rss" ||
          item.source_id === "clinicaltrials_v2" ||
          item.source_id === "pubmed" ||
          item.source_id === "medtechdive" ||
          item.source_id === "orthospinenews"
        );
      }}

      function sourceDisplay(item) {{
        var sid = cleanDisplay(item.source_id || "").toLowerCase();
        return SOURCE_LABELS[sid] || cleanDisplay(item.source_name) || sid || "Official Source";
      }}

      function shortType(item) {{
        if (item.recall_class === "Class I") return {{ text: "Class I", cls: "class1" }};
        if (item.id_type === "510k") return {{ text: "510(k)", cls: "k510" }};
        if (item.id_type === "mdr_report_key") return {{ text: "MAUDE", cls: "maude" }};
        if (item.id_type === "nct" || item.source_id === "clinicaltrials_v2") return {{ text: "Trial", cls: "" }};
        if (item.id_type === "pmid" || item.source_id === "pubmed") return {{ text: "PubMed", cls: "" }};
        if (item.id_type === "recall") return {{ text: item.recall_class || "Recall", cls: "maude" }};
        return {{ text: "News", cls: "" }};
      }}

      function metaSnippet(item) {{
        if (item.recall_class === "Class I") return {{ text: "Class I Safety Alert", cls: "class1" }};
        if (item.id_type === "510k") return {{ text: cleanDisplay(item.predicate_hint) || "See 510(k) Summary PDF", cls: "" }};
        if (item.maude_cluster) return {{ text: CLUSTER_LABEL_MAP[item.maude_cluster] || item.maude_cluster, cls: "" }};
        return {{ text: sourceDisplay(item), cls: "" }};
      }}

      function getLaneItems() {{
        if (state.lane === "all") return ITEMS;
        return ITEMS.filter(function (it) {{ return (it.tab_lane || "primary") === state.lane; }});
      }}

      function getFilteredItems() {{
        var q = state.query.trim().toLowerCase();
        var base = getLaneItems().filter(function (it) {{
          if (state.view === "510k" && it.id_type !== "510k") return false;
          if (state.view === "maude" && it.id_type !== "mdr_report_key") return false;
          if (state.view === "class1" && it.recall_class !== "Class I") return false;
          if (state.view === "clinical" && !isClinicalItem(it)) return false;

          if (state.code) {{
            var codes = Array.isArray(it.product_codes) ? it.product_codes : [];
            if (codes.indexOf(state.code) === -1) return false;
          }}
          if (state.cluster) {{
            if (it.id_type !== "mdr_report_key" || it.maude_cluster !== state.cluster) return false;
          }}
          if (state.applicant) {{
            if (cleanDisplay(it.applicant_or_sponsor) !== state.applicant) return false;
          }}
          if (q) {{
            var hay = [
              it.official_id, it.title, it.applicant_or_sponsor,
              (it.product_codes || []).join(" "), it.maude_cluster,
              it.recall_class, it.summary, it.predicate_hint
            ].join(" ").toLowerCase();
            if (hay.indexOf(q) === -1) return false;
          }}
          return true;
        }});

        var dir = state.sortDir === "asc" ? 1 : -1;
        var key = state.sortBy;
        base.sort(function (a, b) {{
          var va = "", vb = "";
          if (key === "official_id") {{
            va = cleanDisplay(a.official_id);
            vb = cleanDisplay(b.official_id);
          }} else if (key === "applicant") {{
            va = cleanDisplay(a.applicant_or_sponsor);
            vb = cleanDisplay(b.applicant_or_sponsor);
          }} else {{
            va = cleanDisplay(a.event_date);
            vb = cleanDisplay(b.event_date);
          }}
          var cmp = va.localeCompare(vb);
          if (cmp !== 0) return cmp * dir;
          return ((b.score || 0) - (a.score || 0));
        }});
        return base;
      }}

      function getSpotlights() {{
        var ks = ITEMS.filter(function (it) {{ return it.id_type === "510k"; }});
        ks.sort(function (a, b) {{
          return (b.event_date || "").localeCompare(a.event_date || "") || (b.score || 0) - (a.score || 0);
        }});
        return ks.slice(0, 3);
      }}

      function renderSpotlight() {{
        var grid = document.getElementById("spotlight-grid");
        if (!grid) return;
        var spots = getSpotlights();
        if (!spots.length) {{
          grid.innerHTML = '<div class="card" style="grid-column:1/-1;color:var(--text-3);">No 510(k) spotlight clearances in this snapshot.</div>';
          return;
        }}
        grid.innerHTML = spots.map(function (it) {{
          var code = (it.product_codes && it.product_codes[0]) || "FDA";
          var sel = state.selectedId === it.official_id ? " selected" : "";
          return (
            '<button type="button" class="spot-card' + sel + '" data-select-id="' + esc(it.official_id) + '">' +
              '<div class="spot-eyebrow">' + esc(it.official_id) + ' &middot; ' + esc(code) + ' &middot; ' + esc(it.applicant_or_sponsor) + '</div>' +
              '<div class="spot-title">' + esc(it.title) + '</div>' +
              '<div class="spot-date">' + esc(fmtDate(it.event_date)) + '</div>' +
            '</button>'
          );
        }}).join("");
      }}

      function renderClusterChart() {{
        var el = document.getElementById("cluster-chart");
        if (!el) return;
        if (!CLUSTERS.length) {{
          el.innerHTML = '<div style="font-size:12.5px;color:var(--text-3);">No MAUDE cluster breakdown available.</div>';
          return;
        }}
        el.innerHTML = CLUSTERS.map(function (c, idx) {{
          var key = c.cluster_key || "";
          var pct = Number(c.share_pct || 0);
          var widthPct = pct <= 0 ? 0 : Math.max(pct, 1.2);
          var barCls = key === "unspecified_review" ? "faint" : (idx === 0 ? "" : (idx === 1 ? "" : "muted"));
          var active = state.cluster === key ? " active" : "";
          var label = cleanDisplay(c.label || key);
          return (
            '<button type="button" class="cluster-row' + active + '" data-cluster="' + esc(key) + '" title="Filter MAUDE reports: ' + esc(label) + '">' +
              '<div class="cluster-meta">' +
                '<span class="cluster-name">' + esc(label) + '</span>' +
                '<span class="cluster-stat">' + Number(c.count || 0).toLocaleString() + ' (' + pct.toFixed(1) + '%)</span>' +
              '</div>' +
              '<div class="bar-track"><div class="bar-fill ' + barCls + '" style="width:' + Math.min(widthPct, 100).toFixed(1) + '%;"></div></div>' +
            '</button>'
          );
        }}).join("");
      }}

      function renderCodeChart() {{
        var el = document.getElementById("code-chart");
        if (!el) return;
        var counts = {{}};
        CODE_ORDER.forEach(function (c) {{ counts[c] = 0; }});
        getLaneItems().forEach(function (it) {{
          (it.product_codes || []).forEach(function (c) {{
            if (counts.hasOwnProperty(c)) counts[c] += 1;
          }});
        }});
        var maxVal = 1;
        CODE_ORDER.forEach(function (c) {{ if (counts[c] > maxVal) maxVal = counts[c]; }});
        el.innerHTML = CODE_ORDER.map(function (c, i) {{
          var v = counts[c] || 0;
          var hPct = Math.round((v / maxVal) * 100);
          if (v > 0 && hPct < 4) hPct = 4;
          var cls = "vbar-col";
          if (i === 0) cls += " top";
          else if (i >= 4) cls += " low";
          if (state.code === c) cls += " active";
          var meta = CODES_META[c] || {{}};
          return (
            '<button type="button" class="' + cls + '" data-code="' + esc(c) + '" title="' + esc(c + " — " + (meta.device_name || "")) + '">' +
              '<div class="vbar-wrap">' +
                '<span class="vbar-val">' + v.toLocaleString() + '</span>' +
                '<div class="vbar-stick" style="height:' + hPct + '%;"></div>' +
              '</div>' +
              '<span class="vbar-label">' + esc(c) + '</span>' +
            '</button>'
          );
        }}).join("");
      }}

      function renderApplicantChart() {{
        var el = document.getElementById("applicant-chart");
        var sub = document.getElementById("applicants-sub");
        if (!el) return;
        var counts = {{}};
        getLaneItems().forEach(function (it) {{
          var name = cleanDisplay(it.applicant_or_sponsor);
          if (!name || name.toLowerCase() === "unspecified") return;
          counts[name] = (counts[name] || 0) + 1;
        }});
        var entries = Object.keys(counts).map(function (k) {{
          return {{ name: k, count: counts[k] }};
        }});
        entries.sort(function (a, b) {{ return b.count - a.count || a.name.localeCompare(b.name); }});
        var top = entries.slice(0, 5);
        if (sub) sub.textContent = "Top " + top.length + " of " + entries.length;
        if (!top.length) {{
          el.innerHTML = '<div style="font-size:12.5px;color:var(--text-3);">No applicant data in this lane.</div>';
          return;
        }}
        var maxV = Math.max(1, top[0].count);
        el.innerHTML = top.map(function (entry, idx) {{
          var w = Math.max(4, Math.round((entry.count / maxV) * 100));
          var active = state.applicant === entry.name ? " active" : "";
          var barCls = idx >= 3 ? "muted" : "";
          return (
            '<button type="button" class="applicant-row' + active + '" data-applicant="' + esc(entry.name) + '" title="Filter by ' + esc(entry.name) + '">' +
              '<div class="cluster-meta">' +
                '<span class="cluster-name">' + esc(entry.name) + '</span>' +
                '<span class="cluster-stat">' + entry.count.toLocaleString() + '</span>' +
              '</div>' +
              '<div class="bar-track"><div class="bar-fill ' + barCls + '" style="width:' + w + '%;"></div></div>' +
            '</button>'
          );
        }}).join("");
      }}

      function renderLaneKpis() {{
        var laneItems = getLaneItems();
        var k510 = 0, maude = 0, c1 = 0;
        laneItems.forEach(function (it) {{
          if (it.id_type === "510k") k510 += 1;
          else if (it.id_type === "mdr_report_key") maude += 1;
          if (it.recall_class === "Class I") c1 += 1;
        }});
        var el510 = document.getElementById("kpi-510k");
        var elMaude = document.getElementById("kpi-maude");
        var elC1 = document.getElementById("kpi-class1");
        var elArch = document.getElementById("kpi-archive");
        var hint = document.getElementById("lane-hint");
        if (el510) el510.textContent = k510.toLocaleString();
        if (elMaude) elMaude.textContent = maude.toLocaleString();
        if (elC1) elC1.textContent = c1.toLocaleString();
        if (elArch) elArch.textContent = (state.lane === "all" ? Number(DATA.meta.archive_total || ITEMS.length) : laneItems.length).toLocaleString();
        if (hint) {{
          hint.textContent = state.lane === "primary"
            ? "7 verified Class II ortho & robotics codes"
            : (state.lane === "secondary" ? "Cross-MedTech major & Class I alerts" : "Showing both primary & secondary lanes");
        }}
      }}

      function renderChips() {{
        var host = document.getElementById("active-chips");
        var resetBtn = document.getElementById("reset-filters-btn");
        if (!host) return;
        var chips = [];
        if (state.code) chips.push({{ k: "code", text: "Code: " + state.code }});
        if (state.cluster) chips.push({{ k: "cluster", text: "Mode: " + (CLUSTER_LABEL_MAP[state.cluster] || state.cluster) }});
        if (state.applicant) chips.push({{ k: "applicant", text: "Applicant: " + state.applicant }});
        if (state.query.trim()) chips.push({{ k: "query", text: 'Search: "' + state.query.trim() + '"' }});
        host.innerHTML = chips.map(function (ch) {{
          return '<button type="button" class="filter-chip" data-clear="' + ch.k + '">' + esc(ch.text) + ' &times;</button>';
        }}).join("");
        var hasAny = chips.length > 0 || state.view !== "overview" || state.lane !== "all";
        if (resetBtn) resetBtn.classList.toggle("hidden", !hasAny);
      }}

      function renderTable() {{
        var tbody = document.getElementById("signal-tbody");
        var empty = document.getElementById("empty-state");
        var countEl = document.getElementById("feed-count");
        var pageMeta = document.getElementById("page-meta");
        var prevBtn = document.getElementById("prev-page");
        var nextBtn = document.getElementById("next-page");
        var heading = document.getElementById("feed-heading");

        var titles = {{
          overview: "Recent Regulatory Signal Feed",
          "510k": "510(k) Clearances (180d)",
          maude: "MAUDE Safety Reports (90d)",
          class1: "Class I Recall Watch",
          clinical: "Clinical Trials & PubMed"
        }};
        if (heading) heading.textContent = titles[state.view] || titles.overview;

        var filtered = getFilteredItems();
        var total = filtered.length;
        var totalPages = Math.max(1, Math.ceil(total / state.pageSize));
        if (state.page > totalPages) state.page = totalPages;
        if (state.page < 1) state.page = 1;
        var start = (state.page - 1) * state.pageSize;
        var slice = filtered.slice(start, start + state.pageSize);

        if (countEl) {{
          countEl.textContent = total === 0
            ? "Showing 0 of " + ITEMS.length.toLocaleString()
            : "Showing " + (start + 1).toLocaleString() + "\u2013" + (start + slice.length).toLocaleString() + " of " + total.toLocaleString();
        }}
        if (pageMeta) pageMeta.textContent = "Page " + state.page + " of " + totalPages;
        if (prevBtn) prevBtn.disabled = state.page <= 1;
        if (nextBtn) nextBtn.disabled = state.page >= totalPages;

        if (!slice.length) {{
          tbody.innerHTML = "";
          empty.classList.remove("hidden");
          return;
        }}
        empty.classList.add("hidden");

        ["official_id", "applicant", "event_date"].forEach(function (k) {{
          var ind = document.getElementById("sort-" + k);
          if (ind) ind.textContent = state.sortBy === k ? (state.sortDir === "asc" ? "\u25B4" : "\u25BE") : "";
        }});

        tbody.innerHTML = slice.map(function (it) {{
          var st = shortType(it);
          var ms = metaSnippet(it);
          var primaryCode = (it.product_codes && it.product_codes[0]) || "-";
          var sel = state.selectedId === it.official_id ? " selected" : "";
          var idCls = it.recall_class === "Class I" ? "id-pill class1" : "id-pill";
          return (
            '<tr class="' + sel + '" data-select-id="' + esc(it.official_id) + '">' +
              '<td class="col-id"><span class="' + idCls + '">' + esc(it.official_id) + '</span></td>' +
              '<td class="col-type"><span class="type-badge ' + st.cls + '">' + esc(st.text) + '</span></td>' +
              '<td class="col-code"><span class="code-tag">' + esc(primaryCode) + '</span></td>' +
              '<td class="col-title"><div class="cell-title" title="' + esc(it.title) + '">' + esc(it.title) + '</div></td>' +
              '<td class="col-app"><div class="cell-applicant" title="' + esc(it.applicant_or_sponsor) + '">' + esc(it.applicant_or_sponsor) + '</div></td>' +
              '<td class="col-date mono">' + esc(fmtDate(it.event_date)) + '</td>' +
              '<td class="col-meta"><div class="cell-meta ' + ms.cls + '" title="' + esc(ms.text) + '">' + esc(ms.text) + '</div></td>' +
            '</tr>'
          );
        }}).join("");
      }}

      function renderDrawer(item, forceOpen) {{
        var drawer = document.getElementById("detail-drawer");
        var badgeEl = document.getElementById("drawer-badge");
        var bodyEl = document.getElementById("drawer-body");
        var footEl = document.getElementById("drawer-foot");
        var backdrop = document.getElementById("backdrop");
        if (!drawer || !bodyEl || !footEl) return;

        if (!item) {{
          badgeEl.className = "drawer-badge";
          badgeEl.textContent = "Signal Detail";
          bodyEl.innerHTML = '<div style="color:var(--text-3);font-size:13px;">Select any clearance, MAUDE event, recall, or trial row to inspect official metadata.</div>';
          footEl.innerHTML = "";
          return;
        }}

        var primaryCode = (item.product_codes && item.product_codes[0]) || "";
        var codeMeta = CODES_META[primaryCode] || {{}};
        var reg = codeMeta.regulation_number || "";
        var b = badgeInfo(item);
        badgeEl.className = "drawer-badge" + (b.cls ? " " + b.cls : "");
        var badgeParts = [b.text];
        if (primaryCode) badgeParts.push(primaryCode);
        if (reg) badgeParts.push(reg);
        badgeEl.textContent = badgeParts.join(" \u00b7 ");

        var specRows = [];
        specRows.push(["Official ID", '<span class="spec-pill">' + esc(item.official_id) + '</span>']);
        specRows.push(["Applicant / Sponsor", esc(item.applicant_or_sponsor)]);
        if (item.id_type === "510k") {{
          specRows.push(["Device Class", esc(codeMeta.device_class || "Class II")]);
          specRows.push(["Predicate", esc(item.predicate_hint || "See FDA 510(k) Summary PDF")]);
        }} else if (item.recall_class) {{
          specRows.push(["Recall Class", '<span style="color:var(--crimson);font-weight:600;">' + esc(item.recall_class) + '</span>']);
        }} else if (item.maude_cluster) {{
          specRows.push(["Failure Mode", esc(CLUSTER_LABEL_MAP[item.maude_cluster] || item.maude_cluster)]);
        }}
        if (item.product_codes && item.product_codes.length) {{
          specRows.push(["Product Code(s)", '<span class="mono">' + esc(item.product_codes.join(", ")) + '</span>']);
        }}
        if (codeMeta.segment) {{
          specRows.push(["Segment", esc(codeMeta.segment)]);
        }}
        specRows.push(["Source", esc(sourceDisplay(item))]);

        var summaryText = cleanDisplay(item.summary) || "Open the official record below to review complete FDA/source documentation.";
        bodyEl.innerHTML =
          '<div>' +
            '<h2 class="drawer-title">' + esc(item.title) + '</h2>' +
            '<div class="drawer-subdate">Event Date: ' + esc(fmtDate(item.event_date)) + '</div>' +
          '</div>' +
          '<div class="spec-grid">' +
            specRows.map(function (r) {{
              return '<div class="spec-row"><span class="spec-k">' + esc(r[0]) + '</span><span class="spec-v">' + r[1] + '</span></div>';
            }}).join("") +
          '</div>' +
          '<div>' +
            '<div class="summary-label">Regulatory Summary</div>' +
            '<p class="summary-text">' + esc(summaryText) + '</p>' +
          '</div>';

        var url = safeUrl(item.url);
        var linkHtml = url
          ? '<a class="btn btn-primary btn-full" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" data-official-link="' + esc(item.official_id) + '">Open Official FDA Record &#8599;</a>'
          : '<button type="button" class="btn btn-primary btn-full" disabled>Official link unavailable</button>';
        footEl.innerHTML =
          linkHtml +
          '<div class="drawer-secondary">Need custom tracking for this code? <button type="button" data-action="inquiry">Request Custom Brief</button></div>';

        if (forceOpen && window.innerWidth < 1220) {{
          drawer.classList.add("open");
          drawer.setAttribute("aria-hidden", "false");
          if (backdrop) backdrop.classList.add("open");
        }} else if (window.innerWidth >= 1220) {{
          drawer.setAttribute("aria-hidden", "false");
        }}
      }}

      function closeOverlays() {{
        var drawer = document.getElementById("detail-drawer");
        var rail = document.getElementById("nav-rail");
        var backdrop = document.getElementById("backdrop");
        if (rail) rail.classList.remove("open");
        if (drawer && window.innerWidth < 1220) {{
          drawer.classList.remove("open");
          drawer.setAttribute("aria-hidden", "true");
        }}
        if (backdrop) backdrop.classList.remove("open");
      }}

      function renderHealth() {{
        var tbody = document.getElementById("health-tbody");
        var dot = document.getElementById("rail-health-dot");
        if (!tbody) return;
        var hasErr = false;
        if (!HEALTH_SOURCES.length) {{
          tbody.innerHTML = '<tr><td colspan="8" style="color:var(--text-3);">No source telemetry rows in this payload.</td></tr>';
          return;
        }}
        tbody.innerHTML = HEALTH_SOURCES.map(function (s) {{
          var ok = s.status === "ok";
          if (!ok) hasErr = true;
          return (
            '<tr>' +
              '<td class="mono">' + esc(s.source_id) + '</td>' +
              '<td class="' + (ok ? "status-ok" : "status-err") + '">' + esc(s.status.toUpperCase()) + '</td>' +
              '<td class="mono">' + Number(s.fetched_count || 0).toLocaleString() + '</td>' +
              '<td class="mono">' + Number(s.accepted_count || 0).toLocaleString() + '</td>' +
              '<td class="mono">' + Number(s.dropped_invalid_count || 0).toLocaleString() + '</td>' +
              '<td class="mono">' + esc(s.used_window_days) + '</td>' +
              '<td class="mono">' + esc(s.latency_ms) + '</td>' +
              '<td class="health-err-cell" style="color:var(--text-3);">' + esc(s.error_message || "-") + '</td>' +
            '</tr>'
          );
        }}).join("");
        if (dot) {{
          dot.className = "status-dot" + (hasErr ? " warn" : "");
        }}
      }}

      function syncRailActive() {{
        document.querySelectorAll("#primary-nav .nav-item").forEach(function (btn) {{
          btn.classList.toggle("active", btn.getAttribute("data-view") === state.view);
        }});
        document.querySelectorAll("#codes-rail .code-item").forEach(function (btn) {{
          btn.classList.toggle("active", btn.getAttribute("data-code") === state.code);
        }});
        document.querySelectorAll("#lane-tabs .lane-tab").forEach(function (btn) {{
          btn.classList.toggle("active", btn.getAttribute("data-lane") === state.lane);
        }});
        document.querySelectorAll("#quick-tabs .qtab").forEach(function (btn) {{
          btn.classList.toggle("active", btn.getAttribute("data-qview") === state.view);
        }});
      }}

      function renderAll() {{
        syncRailActive();
        renderLaneKpis();
        renderSpotlight();
        renderClusterChart();
        renderCodeChart();
        renderApplicantChart();
        renderChips();
        renderTable();
      }}

      function selectRecord(oid, openMobileDrawer) {{
        var found = ITEMS.find(function (it) {{ return it.official_id === oid; }});
        if (!found) return;
        state.selectedId = oid;
        renderSpotlight();
        renderTable();
        renderDrawer(found, openMobileDrawer);
      }}

      function exportCsv() {{
        var rows = getFilteredItems();
        function cell(v) {{
          var s = cleanDisplay(v).replace(/\\r?\\n/g, " ");
          return '"' + s.replace(/"/g, '""') + '"';
        }}
        var lines = [CSV_COLS.join(",")];
        rows.forEach(function (it) {{
          lines.push(CSV_COLS.map(function (col) {{
            if (col === "product_codes") return cell((it.product_codes || []).join(";"));
            return cell(it[col]);
          }}).join(","));
        }});
        var bom = "\\uFEFF";
        var blob = new Blob([bom + lines.join("\\r\\n")], {{ type: "text/csv;charset=utf-8;" }});
        var a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "ortho_fda_signals_filtered.csv";
        document.body.appendChild(a);
        a.click();
        setTimeout(function () {{ URL.revokeObjectURL(a.href); a.remove(); }}, 200);
        telemetry.emit("csv_export", {{ row_count: rows.length }});
        showToast("Exported " + rows.length.toLocaleString() + " signals (UTF-8-SIG CSV)");
      }}

      function openCtaModal(kind) {{
        var modal = document.getElementById("cta-modal");
        var titleEl = document.getElementById("modal-title");
        var bodyEl = document.getElementById("modal-body");
        if (!modal || !titleEl || !bodyEl) return;
        if (kind === "newsletter") {{
          titleEl.textContent = "Weekly Regulatory Digest";
          bodyEl.textContent = "The free weekly subscription link is being finalized for public launch. Bookmark this zero-login hub or export the UTF-8-SIG audit CSV anytime — refreshed every Monday UTC 06:00.";
        }} else {{
          titleEl.textContent = "Request Custom Code Surveillance";
          bodyEl.textContent = "The direct inquiry URL is not configured in this local preview yet. Once live, RA/QA teams can request monitoring for additional FDA product codes or predicate sets directly from here.";
        }}
        modal.classList.add("open");
        modal.setAttribute("aria-hidden", "false");
      }}

      function handleCta(kind) {{
        if (kind === "newsletter") {{
          telemetry.emit("newsletter_cta_click", {{ configured: !!CTA.newsletter_url }});
          if (CTA.newsletter_url) {{
            window.open(CTA.newsletter_url, "_blank", "noopener,noreferrer");
          }} else {{
            openCtaModal("newsletter");
          }}
        }} else {{
          telemetry.emit("custom_inquiry_cta_click", {{ configured: !!CTA.inquiry_url }});
          if (CTA.inquiry_url) {{
            window.open(CTA.inquiry_url, "_blank", "noopener,noreferrer");
          }} else {{
            openCtaModal("inquiry");
          }}
        }}
      }}

      // Delegated Click Handlers
      document.addEventListener("click", function (ev) {{
        var target = ev.target;
        var laneBtn = target.closest("[data-lane]");
        if (laneBtn) {{
          state.lane = laneBtn.getAttribute("data-lane") || "all";
          state.page = 1;
          telemetry.emit("tab_switch", {{ lane: state.lane }});
          renderAll();
          return;
        }}
        var qvBtn = target.closest("[data-qview]");
        if (qvBtn) {{
          state.view = qvBtn.getAttribute("data-qview") || "overview";
          if (state.view === "class1") state.lane = "all";
          if (state.view !== "maude") state.cluster = "";
          state.page = 1;
          telemetry.emit("tab_switch", {{ view: state.view }});
          renderAll();
          return;
        }}
        var navBtn = target.closest("[data-view]");
        if (navBtn) {{
          state.view = navBtn.getAttribute("data-view") || "overview";
          if (state.view === "class1") state.lane = "all";
          if (state.view !== "maude") state.cluster = "";
          state.page = 1;
          telemetry.emit("tab_switch", {{ view: state.view }});
          closeOverlays();
          renderAll();
          return;
        }}
        var appBtn = target.closest("[data-applicant]");
        if (appBtn) {{
          var ap = appBtn.getAttribute("data-applicant") || "";
          state.applicant = state.applicant === ap ? "" : ap;
          state.page = 1;
          telemetry.emit("filter_apply", {{ filter: "applicant", value: state.applicant }});
          renderAll();
          return;
        }}
        var sortBtn = target.closest("[data-sort]");
        if (sortBtn) {{
          var sk = sortBtn.getAttribute("data-sort") || "event_date";
          if (state.sortBy === sk) {{
            state.sortDir = state.sortDir === "desc" ? "asc" : "desc";
          }} else {{
            state.sortBy = sk;
            state.sortDir = sk === "event_date" ? "desc" : "asc";
          }}
          state.page = 1;
          telemetry.emit("filter_apply", {{ filter: "sort", value: sk + ":" + state.sortDir }});
          renderTable();
          return;
        }}
        var codeBtn = target.closest("[data-code]");
        if (codeBtn) {{
          var c = codeBtn.getAttribute("data-code") || "";
          state.code = state.code === c ? "" : c;
          state.page = 1;
          telemetry.emit("filter_apply", {{ filter: "product_code", value: state.code }});
          closeOverlays();
          renderAll();
          return;
        }}
        var clusterBtn = target.closest("[data-cluster]");
        if (clusterBtn) {{
          var cl = clusterBtn.getAttribute("data-cluster") || "";
          if (state.cluster === cl) {{
            state.cluster = "";
          }} else {{
            state.cluster = cl;
            state.view = "maude";
          }}
          state.page = 1;
          telemetry.emit("filter_apply", {{ filter: "maude_cluster", value: state.cluster }});
          renderAll();
          return;
        }}
        var clearBtn = target.closest("[data-clear]");
        if (clearBtn) {{
          var key = clearBtn.getAttribute("data-clear");
          if (key === "code") state.code = "";
          if (key === "cluster") state.cluster = "";
          if (key === "applicant") state.applicant = "";
          if (key === "query") {{
            state.query = "";
            var si = document.getElementById("search-input");
            if (si) si.value = "";
          }}
          state.page = 1;
          telemetry.emit("filter_apply", {{ filter: "clear_" + key, value: "" }});
          renderAll();
          return;
        }}
        var offLink = target.closest("[data-official-link]");
        if (offLink) {{
          telemetry.emit("official_link_click", {{ official_id: offLink.getAttribute("data-official-link") }});
          return;
        }}
        var ctaBtn = target.closest("[data-action]");
        if (ctaBtn) {{
          handleCta(ctaBtn.getAttribute("data-action"));
          return;
        }}
        var selEl = target.closest("[data-select-id]");
        if (selEl) {{
          selectRecord(selEl.getAttribute("data-select-id"), true);
          return;
        }}
      }});

      document.getElementById("search-input").addEventListener("input", function (ev) {{
        state.query = ev.target.value || "";
        state.page = 1;
        clearTimeout(window.__medSearchT);
        window.__medSearchT = setTimeout(function () {{
          telemetry.emit("filter_apply", {{ filter: "search", value: state.query }});
          renderAll();
        }}, 120);
      }});

      function resetAll() {{
        state.lane = "all";
        state.view = "overview";
        state.code = "";
        state.cluster = "";
        state.applicant = "";
        state.query = "";
        state.sortBy = "event_date";
        state.sortDir = "desc";
        state.page = 1;
        var si = document.getElementById("search-input");
        if (si) si.value = "";
        telemetry.emit("filter_apply", {{ filter: "reset", value: "" }});
        renderAll();
      }}
      document.getElementById("reset-filters-btn").addEventListener("click", resetAll);
      document.getElementById("empty-reset-btn").addEventListener("click", resetAll);

      document.getElementById("prev-page").addEventListener("click", function () {{
        if (state.page > 1) {{ state.page -= 1; renderTable(); }}
      }});
      document.getElementById("next-page").addEventListener("click", function () {{
        state.page += 1;
        renderTable();
      }});
      document.getElementById("page-size").addEventListener("change", function (ev) {{
        state.pageSize = parseInt(ev.target.value, 10) || 25;
        state.page = 1;
        renderTable();
      }});

      document.getElementById("export-csv-btn").addEventListener("click", exportCsv);
      document.getElementById("jump-health-btn").addEventListener("click", function () {{
        closeOverlays();
        var det = document.getElementById("health-details");
        if (det) {{ det.open = true; det.scrollIntoView({{ behavior: "smooth", block: "start" }}); }}
      }});

      document.getElementById("mobile-menu-btn").addEventListener("click", function () {{
        document.getElementById("nav-rail").classList.add("open");
        document.getElementById("backdrop").classList.add("open");
      }});
      document.getElementById("backdrop").addEventListener("click", closeOverlays);
      document.getElementById("drawer-close").addEventListener("click", function () {{
        var drawer = document.getElementById("detail-drawer");
        if (window.innerWidth < 1220) {{
          closeOverlays();
        }} else if (drawer) {{
          state.selectedId = "";
          renderSpotlight();
          renderTable();
          renderDrawer(null, false);
        }}
      }});

      function closeModal() {{
        var m = document.getElementById("cta-modal");
        if (m) {{ m.classList.remove("open"); m.setAttribute("aria-hidden", "true"); }}
      }}
      document.getElementById("modal-close").addEventListener("click", closeModal);
      document.getElementById("modal-ok").addEventListener("click", closeModal);
      document.getElementById("cta-modal").addEventListener("click", function (ev) {{
        if (ev.target === this) closeModal();
      }});

      document.addEventListener("keydown", function (ev) {{
        if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {{
          ev.preventDefault();
          var si = document.getElementById("search-input");
          if (si) {{ si.focus(); si.select(); }}
        }} else if (ev.key === "Escape") {{
          closeModal();
          closeOverlays();
        }}
      }});

      // Initial render (default select newest spotlight 510(k) on desktop)
      renderHealth();
      var initSpots = getSpotlights();
      var initialRecord = initSpots[0] || ITEMS[0] || null;
      if (initialRecord) {{
        state.selectedId = initialRecord.official_id;
      }}
      renderAll();
      renderDrawer(initialRecord, false);
    }})();
  </script>
</body>
</html>
"""
