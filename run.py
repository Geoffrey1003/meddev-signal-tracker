#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Project_21_MedDev_Intel · Ortho & Robotics FDA Signal Tracker Pipeline

Pure Python 3.11+ standard-library pipeline wiring intel_core.py and site_renderer.py:
  1. Supports --days, --dry-run, --no-sync, --output-dir (default: "site").
  2. Never touches legacy outputs/ directory.
  3. Enforces INV-01 (official_id + http(s) url), INV-02 (negative filter + lane routing),
     INV-03 (idempotent history merge), INV-04 (UTF-8-SIG audit CSV), INV-05 (atomic site swap
     & non-zero exit without overwriting on all-source failure).
"""

from __future__ import annotations

import argparse
import datetime
import email.utils
import hashlib
import html as html_lib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import intel_core
import site_renderer

PROJECT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = PROJECT_DIR.parent.parent
SOURCES_PATH = PROJECT_DIR / "sources.json"
EVOLUTION_JSON = WORKSPACE_ROOT / "dashboard" / "data" / "evolution.json"
DASHBOARD_JSON = WORKSPACE_ROOT / "dashboard" / "data" / "dashboard-data.json"

PREDICATE_FALLBACK = "See FDA 510(k) Summary PDF"
OPENFDA_MIN_INTERVAL_SEC = 1.65
OPENFDA_MAX_RETRIES = 3
OPENFDA_PAGE_LIMIT = 100
OPENFDA_MAX_SKIP = 1000
MAUDE_BISECT_THRESHOLD = 400
MAUDE_MIN_SLICE_DAYS = 7

_last_openfda_request_ts: float = 0.0


def load_config() -> dict[str, Any]:
    with open(SOURCES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def strip_html(text: Any, max_len: int = 400) -> str:
    raw = "" if text is None else str(text)
    cleaned = html_lib.unescape(raw)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len]


def normalize_date_str(val: Any) -> str:
    """Normalize common FDA/PubMed/RSS date strings to YYYY-MM-DD."""
    if not isinstance(val, str) or not val.strip():
        return ""
    s = val.strip()
    if re.fullmatch(r"\d{8}", s):
        return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m_slash = re.match(r"^(\d{4})/(\d{2})/(\d{2})", s)
    if m_slash:
        return f"{m_slash.group(1)}-{m_slash.group(2)}-{m_slash.group(3)}"
    try:
        dt = email.utils.parsedate_to_datetime(s)
        if dt is not None:
            return dt.date().isoformat()
    except (TypeError, ValueError):
        pass
    return s[:10]


def fetch_text(url: str, ua: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _openfda_throttle(api_key: str) -> None:
    global _last_openfda_request_ts
    if not api_key:
        now = time.monotonic()
        elapsed = now - _last_openfda_request_ts
        if _last_openfda_request_ts > 0 and elapsed < OPENFDA_MIN_INTERVAL_SEC:
            time.sleep(OPENFDA_MIN_INTERVAL_SEC - elapsed)
    _last_openfda_request_ts = time.monotonic()


def fetch_openfda_json(
    endpoint: str,
    params: dict[str, Any],
    ua: str,
    api_key: str = "",
    timeout: int = 30,
) -> dict[str, Any] | None:
    """Fetch openFDA JSON with optional API key, rate-limit throttling, 404->None, 429/5xx backoff."""
    query_params = dict(params)
    if api_key:
        query_params["api_key"] = api_key
    url = f"https://api.fda.gov/device/{endpoint}.json?" + urllib.parse.urlencode(query_params)

    last_exc: Exception | None = None
    for attempt in range(OPENFDA_MAX_RETRIES + 1):
        _openfda_throttle(api_key)
        try:
            text = fetch_text(url, ua, timeout=timeout)
            return json.loads(text)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            if exc.code in (429, 500, 502, 503, 504) and attempt < OPENFDA_MAX_RETRIES:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                delay = (1.5 * (2**attempt))
                if retry_after and retry_after.isdigit():
                    delay = max(delay, float(retry_after))
                time.sleep(min(delay, 20.0))
                last_exc = exc
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt < OPENFDA_MAX_RETRIES:
                time.sleep(1.5 * (2**attempt))
                last_exc = exc
                continue
            raise
    if last_exc is not None:
        raise last_exc
    return None


def tag_category(category_rules: list[dict[str, Any]], *texts: Any) -> str:
    blob = " ".join(str(t) for t in texts if t).lower()
    for rule in category_rules:
        if any(k in blob for k in rule.get("keywords", [])):
            return str(rule["name"])
    return "其他"


def score_item(item: dict[str, Any], scoring_cfg: dict[str, Any]) -> tuple[float, str, str]:
    source_id = str(item.get("source_id") or item.get("source") or "")
    base = float(scoring_cfg.get("source_base", {}).get(source_id, 3.0))
    blob = " ".join(
        str(item.get(k, "") or "")
        for k in ("title", "summary", "applicant_or_sponsor", "category", "recall_class", "maude_cluster")
    ).lower()

    score = base
    for rule in scoring_cfg.get("boost_keywords", []):
        if any(k in blob for k in rule.get("keywords", [])):
            score += float(rule.get("bonus", 0.0))

    cat_bonus = scoring_cfg.get("category_bonus", {}).get(item.get("category", ""), 0.0)
    score += float(cat_bonus)
    score = round(min(score, 5.0), 2)

    if score >= 4.4:
        grade = "S级 · 必看"
        grade_code = "S"
    elif score >= 3.7:
        grade = "A级 · 重点"
        grade_code = "A"
    else:
        grade = "B级 · 速览"
        grade_code = "B"
    return score, grade, grade_code


def _extract_seven_codes(cfg: dict[str, Any]) -> list[str]:
    raw = cfg.get("product_codes") or {}
    return [str(k).strip().upper() for k in raw.keys() if str(k).strip()]


def _format_code_clause(field_name: str, codes: list[str]) -> str:
    joined = " OR ".join(f'"{c}"' for c in codes)
    return f"{field_name}:({joined})"


def _normalize_510k_predicate(raw_record: dict[str, Any]) -> str:
    for key in ("predicate_device", "predicate_number", "predicate_k_number", "statement_or_summary"):
        val = raw_record.get(key)
        if isinstance(val, str):
            m = re.search(r"\bK\d{6}\b", val.upper())
            if m and m.group(0) != str(raw_record.get("k_number") or "").upper():
                return m.group(0)
        elif isinstance(val, list):
            for entry in val:
                m = re.search(r"\bK\d{6}\b", str(entry).upper())
                if m and m.group(0) != str(raw_record.get("k_number") or "").upper():
                    return m.group(0)
    return PREDICATE_FALLBACK


# -------------------- Live Collectors --------------------


def collect_openfda_510k(
    src: dict[str, Any],
    ua: str,
    cfg: dict[str, Any],
    api_key: str,
    days_override: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    days = days_override or int(src.get("days", 180))
    windows = [days] + [int(d) for d in src.get("fallbackDays", [365]) if int(d) > days]
    codes = _extract_seven_codes(cfg)
    category_rules = cfg.get("category_rules", [])
    end = datetime.date.today()
    code_clause = _format_code_clause("product_code", codes)

    last_err = ""
    for win in windows:
        start = end - datetime.timedelta(days=win)
        search_q = f"{code_clause} AND decision_date:[{start.strftime('%Y%m%d')} TO {end.strftime('%Y%m%d')}]"
        collected: list[dict[str, Any]] = []
        skip = 0
        try:
            while skip <= OPENFDA_MAX_SKIP:
                data = fetch_openfda_json(
                    "510k",
                    {
                        "search": search_q,
                        "sort": "decision_date:desc",
                        "limit": OPENFDA_PAGE_LIMIT,
                        "skip": skip,
                    },
                    ua=ua,
                    api_key=api_key,
                )
                if data is None:
                    break
                results = data.get("results") or []
                if not results:
                    break
                for r in results:
                    knum = str(r.get("k_number") or "").strip().upper()
                    name = strip_html(r.get("device_name", ""), 220)
                    applicant = strip_html(r.get("applicant", ""), 140)
                    pcode = str(r.get("product_code") or "").strip().upper()
                    decision_code = str(r.get("decision_code") or "").strip()
                    clearance_type = str(r.get("clearance_type") or "").strip()
                    summary_parts = [p for p in (
                        f"Applicant: {applicant}" if applicant else "",
                        f"Decision: {decision_code}" if decision_code else "",
                        f"Type: {clearance_type}" if clearance_type else "",
                        f"Code: {pcode}" if pcode else "",
                    ) if p]
                    collected.append(
                        {
                            "official_id": knum,
                            "id_type": "510k",
                            "source": src["id"],
                            "source_id": src["id"],
                            "source_name": src["name"],
                            "product_codes": [pcode] if pcode else [],
                            "title": name or f"FDA 510(k) Clearance {knum}",
                            "applicant_or_sponsor": applicant,
                            "event_date": normalize_date_str(r.get("decision_date", "")),
                            "recall_class": "",
                            "maude_cluster": "",
                            "predicate_hint": _normalize_510k_predicate(r),
                            "url": f"https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID={knum}" if knum else "",
                            "summary": " | ".join(summary_parts),
                            "category": tag_category(category_rules, name, applicant, pcode),
                        }
                    )
                total_avail = int(((data.get("meta") or {}).get("results") or {}).get("total") or 0)
                skip += len(results)
                if len(results) < OPENFDA_PAGE_LIMIT or (total_avail and skip >= total_avail):
                    break
            if collected:
                return collected, {"status": "ok", "count": len(collected), "used_days": win, "error": ""}
            last_err = f"HTTP 404 ({win}d empty)"
        except Exception as exc:  # noqa: BLE001
            return [], {"status": "error", "count": 0, "used_days": win, "error": str(exc)}

    return [], {"status": "warn", "count": 0, "used_days": windows[-1], "error": last_err or "No records in window"}


def _fetch_maude_slice(
    code_clause: str,
    start_date: datetime.date,
    end_date: datetime.date,
    ua: str,
    api_key: str,
) -> list[dict[str, Any]]:
    """Fetch a single MAUDE date slice, bisecting down to 7d if volume exceeds threshold."""
    search_q = (
        f"{code_clause} AND "
        f"date_received:[{start_date.strftime('%Y%m%d')} TO {end_date.strftime('%Y%m%d')}]"
    )
    first_page = fetch_openfda_json(
        "event",
        {
            "search": search_q,
            "sort": "date_received:desc",
            "limit": OPENFDA_PAGE_LIMIT,
            "skip": 0,
        },
        ua=ua,
        api_key=api_key,
    )
    if first_page is None:
        return []

    total_avail = int(((first_page.get("meta") or {}).get("results") or {}).get("total") or 0)
    span_days = (end_date - start_date).days + 1
    if total_avail > MAUDE_BISECT_THRESHOLD and span_days > MAUDE_MIN_SLICE_DAYS:
        mid = start_date + datetime.timedelta(days=span_days // 2)
        left = _fetch_maude_slice(code_clause, start_date, mid - datetime.timedelta(days=1), ua, api_key)
        right = _fetch_maude_slice(code_clause, mid, end_date, ua, api_key)
        return right + left

    results = list(first_page.get("results") or [])
    skip = len(results)
    while len(results) >= OPENFDA_PAGE_LIMIT and skip <= OPENFDA_MAX_SKIP and (not total_avail or skip < total_avail):
        page = fetch_openfda_json(
            "event",
            {
                "search": search_q,
                "sort": "date_received:desc",
                "limit": OPENFDA_PAGE_LIMIT,
                "skip": skip,
            },
            ua=ua,
            api_key=api_key,
        )
        if page is None:
            break
        batch = page.get("results") or []
        if not batch:
            break
        results.extend(batch)
        skip += len(batch)
        if len(batch) < OPENFDA_PAGE_LIMIT:
            break
    return results


def collect_openfda_maude(
    src: dict[str, Any],
    ua: str,
    cfg: dict[str, Any],
    api_key: str,
    days_override: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    days = days_override or int(src.get("days", 90))
    slice_days = max(MAUDE_MIN_SLICE_DAYS, int(src.get("sliceDays", 15)))
    windows = [days] + [int(d) for d in src.get("fallbackDays", [180]) if int(d) > days]
    codes = _extract_seven_codes(cfg)
    category_rules = cfg.get("category_rules", [])
    code_clause = _format_code_clause("device.device_report_product_code", codes)
    end_all = datetime.date.today()

    last_err = ""
    for win in windows:
        start_all = end_all - datetime.timedelta(days=win)
        deduped_raw: dict[str, dict[str, Any]] = {}
        try:
            cursor_end = end_all
            while cursor_end >= start_all:
                cursor_start = max(start_all, cursor_end - datetime.timedelta(days=slice_days - 1))
                rows = _fetch_maude_slice(code_clause, cursor_start, cursor_end, ua, api_key)
                for r in rows:
                    mdr_key = str(r.get("mdr_report_key") or "").strip()
                    if mdr_key and mdr_key not in deduped_raw:
                        deduped_raw[mdr_key] = r
                cursor_end = cursor_start - datetime.timedelta(days=1)

            items: list[dict[str, Any]] = []
            for mdr_key, r in deduped_raw.items():
                devices = r.get("device")
                if not isinstance(devices, list):
                    devices = [devices] if isinstance(devices, dict) else []
                first_dev = devices[0] if devices else {}
                brand = strip_html(first_dev.get("brand_name") or first_dev.get("generic_name") or "", 180)
                mfr = strip_html(first_dev.get("manufacturer_d_name") or "", 140)
                ev_type = strip_html(r.get("event_type") or "", 60)

                pcodes: list[str] = []
                for d in devices:
                    if isinstance(d, dict):
                        c = str(d.get("device_report_product_code") or "").strip().upper()
                        if c and c not in pcodes:
                            pcodes.append(c)

                mdr_texts = r.get("mdr_text")
                narrative_parts: list[str] = []
                if isinstance(mdr_texts, list):
                    for entry in mdr_texts:
                        if isinstance(entry, dict) and entry.get("text"):
                            narrative_parts.append(strip_html(entry.get("text"), 600))
                narrative = " ".join(p for p in narrative_parts if p).strip()
                summary = narrative[:420] if narrative else f"Event: {ev_type} | Manufacturer: {mfr}"
                title = f"{brand} ({ev_type})" if brand and ev_type else (brand or f"MAUDE Report MDR-{mdr_key}")

                items.append(
                    {
                        "official_id": f"MDR-{mdr_key}",
                        "id_type": "mdr_report_key",
                        "source": src["id"],
                        "source_id": src["id"],
                        "source_name": src["name"],
                        "product_codes": pcodes,
                        "title": title,
                        "applicant_or_sponsor": mfr,
                        "event_date": normalize_date_str(r.get("date_received", "")),
                        "recall_class": "",
                        "maude_cluster": "",
                        "predicate_hint": "",
                        "narrative": narrative,
                        "url": f"https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id={mdr_key}",
                        "summary": summary,
                        "category": tag_category(category_rules, brand, mfr, narrative),
                    }
                )
            if items:
                return items, {"status": "ok", "count": len(items), "used_days": win, "error": ""}
            last_err = f"HTTP 404 ({win}d empty)"
        except Exception as exc:  # noqa: BLE001
            return [], {"status": "error", "count": 0, "used_days": win, "error": str(exc)}

    return [], {"status": "warn", "count": 0, "used_days": windows[-1], "error": last_err or "No records in window"}


def collect_openfda_recall(
    src: dict[str, Any],
    ua: str,
    cfg: dict[str, Any],
    api_key: str,
    days_override: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Dual-channel recall collector: 7-code primary channel + Class I secondary channel."""
    days = days_override or int(src.get("days", 60))
    windows = [days] + [int(d) for d in src.get("fallbackDays", [90]) if int(d) > days]
    codes = _extract_seven_codes(cfg)
    category_rules = cfg.get("category_rules", [])
    code_clause = _format_code_clause("product_code", codes)
    end = datetime.date.today()

    collected_by_id: dict[str, dict[str, Any]] = {}
    used_win = days
    errors: list[str] = []
    any_channel_succeeded = False

    # Channel 1: 7 product codes on device/recall.json
    for win in windows:
        start = end - datetime.timedelta(days=win)
        search_q = f"{code_clause} AND event_date_initiated:[{start.strftime('%Y%m%d')} TO {end.strftime('%Y%m%d')}]"
        try:
            data = fetch_openfda_json(
                "recall",
                {
                    "search": search_q,
                    "sort": "event_date_initiated:desc",
                    "limit": OPENFDA_PAGE_LIMIT,
                },
                ua=ua,
                api_key=api_key,
            )
            any_channel_succeeded = True
            used_win = win
            if data and data.get("results"):
                for r in data["results"]:
                    res_id = str(r.get("res_event_number") or "").strip()
                    oid = str(r.get("cfres_id") or (f"RES-{res_id}" if res_id else "")).strip()
                    pcode = str(r.get("product_code") or "").strip().upper()
                    prod = strip_html(r.get("product_description", ""), 200)
                    firm = strip_html(r.get("recalling_firm", ""), 140)
                    reason = strip_html(r.get("reason_for_recall", ""), 340)
                    if not oid:
                        continue
                    collected_by_id[oid] = {
                        "official_id": oid,
                        "id_type": "recall_number",
                        "source": src["id"],
                        "source_id": src["id"],
                        "source_name": src["name"],
                        "product_codes": [pcode] if pcode else [],
                        "title": prod or f"FDA Device Recall {oid}",
                        "applicant_or_sponsor": firm,
                        "event_date": normalize_date_str(r.get("event_date_initiated", "")),
                        "recall_class": "",
                        "maude_cluster": "",
                        "predicate_hint": "",
                        "url": f"https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm?id={res_id}" if res_id else "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm",
                        "summary": f"[{firm}] {reason}" if firm and reason else (reason or prod),
                        "category": tag_category(category_rules, prod, reason, pcode),
                    }
                break
        except Exception as exc:  # noqa: BLE001
            errors.append(f"7-code recall: {exc}")
            break

    # Channel 2: Cross-category Class I recalls on device/enforcement.json
    for win in windows:
        start = end - datetime.timedelta(days=win)
        search_q = f'classification:"Class I" AND report_date:[{start.strftime("%Y%m%d")} TO {end.strftime("%Y%m%d")}]'
        try:
            data = fetch_openfda_json(
                "enforcement",
                {
                    "search": search_q,
                    "sort": "report_date:desc",
                    "limit": min(int(src.get("limit", 100)), OPENFDA_PAGE_LIMIT),
                },
                ua=ua,
                api_key=api_key,
            )
            any_channel_succeeded = True
            if data and data.get("results"):
                for r in data["results"]:
                    rnum = str(r.get("recall_number") or "").strip()
                    event_id = str(r.get("event_id") or "").strip()
                    oid = rnum or (f"RES-{event_id}" if event_id else "")
                    if not oid:
                        continue
                    prod = strip_html(r.get("product_description", ""), 200)
                    firm = strip_html(r.get("recalling_firm", ""), 140)
                    reason = strip_html(r.get("reason_for_recall", ""), 340)
                    pcode = str(r.get("product_code") or "").strip().upper()
                    rec = {
                        "official_id": oid,
                        "id_type": "recall_number",
                        "source": src["id"],
                        "source_id": src["id"],
                        "source_name": src["name"],
                        "product_codes": [pcode] if pcode else [],
                        "title": f"Class I Recall: {prod}" if prod and not prod.lower().startswith("class i") else (prod or f"Class I Recall {oid}"),
                        "applicant_or_sponsor": firm,
                        "event_date": normalize_date_str(r.get("recall_initiation_date") or r.get("report_date") or ""),
                        "recall_class": "Class I",
                        "maude_cluster": "",
                        "predicate_hint": "",
                        "url": f"https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm?id={event_id}" if event_id else "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm",
                        "summary": f"[{firm}] {reason}" if firm and reason else (reason or prod),
                        "category": tag_category(category_rules, prod, reason, pcode),
                    }
                    if oid in collected_by_id:
                        collected_by_id[oid]["recall_class"] = "Class I"
                    else:
                        collected_by_id[oid] = rec
                break
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Class I enforcement: {exc}")
            break

    items = list(collected_by_id.values())
    if not any_channel_succeeded and errors:
        return [], {"status": "error", "count": 0, "used_days": used_win, "error": "; ".join(errors)}
    status = "ok" if items else ("error" if errors else "warn")
    return items, {"status": status, "count": len(items), "used_days": used_win, "error": "; ".join(errors)}


def collect_pubmed(
    src: dict[str, Any],
    ua: str,
    cfg: dict[str, Any],
    days_override: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    days = days_override or int(src.get("days", 14))
    limit = int(src.get("limit", 35))
    query = src.get("query", '"orthopedic implant"')
    windows = [days] + [int(d) for d in src.get("fallbackDays", []) if int(d) > days]
    category_rules = cfg.get("category_rules", [])
    last_err = ""

    for win in windows:
        try:
            esearch = fetch_text(
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
                + urllib.parse.urlencode(
                    {
                        "db": "pubmed",
                        "term": query,
                        "reldate": win,
                        "datetype": "pdat",
                        "retmax": limit,
                        "retmode": "json",
                    }
                ),
                ua,
            )
            ids = json.loads(esearch).get("esearchresult", {}).get("idlist", [])
            if not ids:
                continue
            efetch = fetch_text(
                "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
                + urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids), "retmode": "xml"}),
                ua,
            )
            root = ET.fromstring(efetch)
            today = datetime.date.today().isoformat()
            items: list[dict[str, Any]] = []
            for art in root.iter("PubmedArticle"):
                pmid = (art.findtext(".//PMID") or "").strip()
                title_el = art.find(".//ArticleTitle")
                title = strip_html("".join(title_el.itertext()) if title_el is not None else "", 300)
                journal = strip_html(art.findtext(".//Journal/Title") or "", 140)
                abstract_el = art.find(".//AbstractText")
                abstract = strip_html("".join(abstract_el.itertext()) if abstract_el is not None else "", 420)
                pub_year = (art.findtext(".//JournalIssue/PubDate/Year") or "").strip()
                pub_month = (art.findtext(".//JournalIssue/PubDate/Month") or "").strip()
                pub_day = (art.findtext(".//JournalIssue/PubDate/Day") or "").strip()
                event_date = today
                if pub_year.isdigit() and pub_month.isdigit() and pub_day.isdigit():
                    event_date = f"{pub_year}-{int(pub_month):02d}-{int(pub_day):02d}"
                items.append(
                    {
                        "official_id": f"PMID-{pmid}" if pmid else "",
                        "id_type": "pmid",
                        "source": src["id"],
                        "source_id": src["id"],
                        "source_name": src["name"],
                        "product_codes": [],
                        "title": title,
                        "applicant_or_sponsor": journal,
                        "event_date": event_date,
                        "recall_class": "",
                        "maude_cluster": "",
                        "predicate_hint": "",
                        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
                        "summary": abstract or journal,
                        "category": tag_category(category_rules, title, abstract),
                    }
                )
            return items, {"status": "ok", "count": len(items), "used_days": win, "error": ""}
        except Exception as exc:  # noqa: BLE001
            last_err = str(exc)

    return [], {"status": "error" if last_err else "warn", "count": 0, "used_days": windows[-1], "error": last_err or "No records in window"}


def collect_clinicaltrials_v2(
    src: dict[str, Any],
    ua: str,
    cfg: dict[str, Any],
    days_override: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    days = days_override or int(src.get("days", 30))
    limit = int(src.get("limit", 25))
    query = src.get("query", "orthopedic implant OR surgical robot")
    category_rules = cfg.get("category_rules", [])
    url = "https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(
        {
            "query.term": query,
            "sort": "LastUpdatePostDate:desc",
            "pageSize": limit,
            "format": "json",
        }
    )
    try:
        data = json.loads(fetch_text(url, ua, timeout=30))
        items: list[dict[str, Any]] = []
        for st in data.get("studies", []):
            proto = st.get("protocolSection", {})
            ident = proto.get("identificationModule", {})
            status_mod = proto.get("statusModule", {})
            sponsor_mod = proto.get("sponsorCollaboratorsModule", {})
            desc_mod = proto.get("descriptionModule", {})
            nct = str(ident.get("nctId") or "").strip().upper()
            title = strip_html(ident.get("briefTitle") or ident.get("officialTitle") or "", 260)
            sponsor = strip_html((sponsor_mod.get("leadSponsor") or {}).get("name", ""), 140)
            summary = strip_html(desc_mod.get("briefSummary", ""), 360)
            updated = normalize_date_str((status_mod.get("lastUpdatePostDateStruct") or {}).get("date", ""))
            overall_status = strip_html(status_mod.get("overallStatus", ""), 60)
            if not title:
                continue
            items.append(
                {
                    "official_id": nct,
                    "id_type": "nct",
                    "source": src["id"],
                    "source_id": src["id"],
                    "source_name": src["name"],
                    "product_codes": [],
                    "title": title,
                    "applicant_or_sponsor": sponsor,
                    "event_date": updated,
                    "recall_class": "",
                    "maude_cluster": "",
                    "predicate_hint": "",
                    "url": f"https://clinicaltrials.gov/study/{nct}" if nct else "",
                    "summary": f"[{overall_status}] {sponsor} — {summary}"[:380] if overall_status else summary,
                    "category": tag_category(category_rules, title, summary),
                }
            )
        return items, {"status": "ok" if items else "warn", "count": len(items), "used_days": days, "error": ""}
    except Exception as exc:  # noqa: BLE001
        return [], {"status": "error", "count": 0, "used_days": days, "error": str(exc)}


def collect_rss(
    src: dict[str, Any],
    ua: str,
    cfg: dict[str, Any],
    days_override: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    days = days_override or int(src.get("days", 14))
    limit = int(src.get("limit", 25))
    category_rules = cfg.get("category_rules", [])
    try:
        xml_text = fetch_text(src["url"], ua, timeout=25)
        root = ET.fromstring(xml_text)
        items: list[dict[str, Any]] = []
        for node in root.iter():
            if node.tag.split("}")[-1].lower() not in ("item", "entry"):
                continue
            title = url = date_str = summary = guid = ""
            for child in node:
                ctag = child.tag.split("}")[-1].lower()
                ctext = (child.text or "").strip()
                if ctag == "title":
                    title = strip_html(ctext, 260)
                elif ctag == "link":
                    url = ctext or (child.attrib.get("href") or "").strip()
                elif ctag in ("pubdate", "updated", "published"):
                    date_str = normalize_date_str(ctext)
                elif ctag in ("description", "summary", "content"):
                    summary = strip_html(ctext, 380)
                elif ctag in ("guid", "id"):
                    guid = ctext
            if not title:
                continue
            key_material = guid or url or title
            digest = hashlib.sha1(key_material.encode("utf-8", errors="ignore")).hexdigest()[:10].upper()
            oid = f"RSS-{src['id'].upper()}-{digest}"
            items.append(
                {
                    "official_id": oid,
                    "id_type": "rss_guid",
                    "source": src["id"],
                    "source_id": src["id"],
                    "source_name": src["name"],
                    "product_codes": [],
                    "title": title,
                    "applicant_or_sponsor": src["name"],
                    "event_date": date_str,
                    "recall_class": "",
                    "maude_cluster": "",
                    "predicate_hint": "",
                    "url": url,
                    "summary": summary,
                    "category": tag_category(category_rules, title, summary),
                }
            )
            if len(items) >= limit:
                break
        return items, {"status": "ok" if items else "warn", "count": len(items), "used_days": days, "error": ""}
    except Exception as exc:  # noqa: BLE001
        return [], {"status": "error", "count": 0, "used_days": days, "error": str(exc)}


# -------------------- Filtering, Ranking & Dashboard Sync --------------------


def process_and_rank_items(
    raw_items: list[dict[str, Any]],
    cfg: dict[str, Any],
) -> tuple[list[dict[str, Any]], int, int]:
    """Apply INV-01, INV-02, predicate normalization, deduplication by official_id, and ranking."""
    scoring_cfg = cfg.get("scoring", {})
    category_rules = cfg.get("category_rules", [])
    src_names = {s["id"]: s["name"] for s in cfg.get("sources", [])}

    dropped_invalid_count = 0
    dropped_filtered_count = 0
    deduped: dict[str, dict[str, Any]] = {}

    for raw in raw_items:
        if not intel_core.validate_record_invariant(raw):
            dropped_invalid_count += 1
            continue

        routed = intel_core.route_and_filter_item(raw, cfg)
        if routed is None:
            dropped_filtered_count += 1
            continue

        sid = str(routed.get("source_id") or routed.get("source") or "").strip()
        routed["source"] = sid
        routed["source_id"] = sid
        routed["source_name"] = str(routed.get("source_name") or src_names.get(sid, sid))

        id_type = str(routed.get("id_type") or "").strip().lower()
        if (id_type in {"510k", "k_number", "fda_510k"} or sid == "openfda_510k") and not str(
            routed.get("predicate_hint") or ""
        ).strip():
            routed["predicate_hint"] = PREDICATE_FALLBACK

        if not str(routed.get("category") or "").strip():
            routed["category"] = tag_category(
                category_rules,
                routed.get("title", ""),
                routed.get("summary", ""),
                routed.get("applicant_or_sponsor", ""),
            )

        score, grade, grade_code = score_item(routed, scoring_cfg)
        routed["score"] = score
        routed["grade"] = grade
        routed["grade_code"] = grade_code

        oid = str(routed["official_id"]).strip()
        if oid not in deduped:
            deduped[oid] = routed

    ranked = list(deduped.values())
    ranked.sort(
        key=lambda x: (
            0 if x.get("tab_lane") == "primary" else 1,
            0 if x.get("recall_class") == "Class I" else 1,
            -float(x.get("score") or 0.0),
            str(x.get("event_date") or ""),
            str(x.get("official_id") or ""),
        )
    )
    return ranked, dropped_invalid_count, dropped_filtered_count


def compute_kpis(
    items: list[dict[str, Any]],
    maude_clusters: dict[str, Any],
    archive_total: int,
    valid_codes: set[str],
) -> dict[str, int]:
    k510_count = 0
    class1_count = 0
    for rec in items:
        id_type = str(rec.get("id_type") or "").strip().lower()
        src = str(rec.get("source") or rec.get("source_id") or "").strip().lower()
        codes = {str(c).strip().upper() for c in (rec.get("product_codes") or []) if c}
        if (id_type in {"510k", "k_number", "fda_510k"} or src == "openfda_510k") and (codes & valid_codes):
            k510_count += 1
        if str(rec.get("recall_class") or "").strip().lower() == "class i":
            class1_count += 1
    return {
        "k510_count": k510_count,
        "maude_total": int(maude_clusters.get("total_deduped_reports") or 0),
        "class1_count": class1_count,
        "archive_total": archive_total,
    }


def sync_dashboard(payload: dict[str, Any]) -> None:
    today = payload["meta"]["run_date"]
    total = payload["meta"]["total_items"]
    s_cnt = payload["meta"]["grade_counts"]["S"]
    a_cnt = payload["meta"]["grade_counts"]["A"]
    source_stats = payload["source_stats"]
    ok_sources = sum(1 for st in source_stats.values() if st["status"] == "ok")
    total_sources = len(source_stats)

    if EVOLUTION_JSON.exists():
        evo = json.loads(EVOLUTION_JSON.read_text(encoding="utf-8"))
        evo.setdefault("meta", {})["lastAudited"] = today
        for sig in evo.get("signals", []):
            if sig.get("target") == "meddev-intel":
                sig["value"] = f"{total}条({s_cnt}S/{a_cnt}A) · {ok_sources}/{total_sources}源健康"
                sig["level"] = "ok" if ok_sources >= 5 else "warn"
        for src in evo.get("sources", []):
            sid = src.get("id")
            if sid in source_stats:
                st = source_stats[sid]
                src["status"] = st["status"]
                src["lastCount"] = st["count"]
                src["lastRun"] = today
        EVOLUTION_JSON.write_text(json.dumps(evo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if DASHBOARD_JSON.exists():
        dash = json.loads(DASHBOARD_JSON.read_text(encoding="utf-8"))
        item = dash.get("items", {}).get("meddev-intel")
        if item:
            item["updated"] = today
            item["status"] = f"已自动更新 · {total}条({s_cnt}S/{a_cnt}A)"
            item["progressLabel"] = (
                f"Project_21 7源全自动管线已跑通（{ok_sources}/{total_sources}源健康，最新 {total} 条）"
                "→ Site + Audit CSV + Social Teardown 已同步"
            )
            dash.setdefault("meta", {})["lastUpdated"] = today
            DASHBOARD_JSON.write_text(json.dumps(dash, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# -------------------- Main Pipeline --------------------


def main() -> int:
    parser = argparse.ArgumentParser(description="Ortho & Robotics FDA Signal Tracker Pipeline")
    parser.add_argument("--days", type=int, default=None, help="Override default lookback window (days)")
    parser.add_argument("--dry-run", action="store_true", help="Offline mode using deterministic samples")
    parser.add_argument("--no-sync", action="store_true", help="Skip syncing workspace dashboard JSONs")
    parser.add_argument("--output-dir", type=str, default="site", help="Target static site output directory")
    args = parser.parse_args()

    cfg = load_config()
    ua = cfg.get("user_agent", "Mozilla/5.0")
    api_key = os.environ.get("OPENFDA_API_KEY", "").strip()
    enabled_sources = [s for s in cfg.get("sources", []) if s.get("enabled", True)]

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    today = now_utc.date()
    iso_week = today.isocalendar()[1]
    issue_label = f"{today.year} W{iso_week:02d} ({today.isoformat()})"
    generated_at = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

    raw_items: list[dict[str, Any]] = []
    source_stats: dict[str, dict[str, Any]] = {}

    if args.dry_run:
        print(f"[DRY-RUN] Building Ortho & Robotics FDA Signal Tracker artifacts ({issue_label})...")
        raw_items = intel_core.build_dry_run_items(cfg)
        counts_by_src: dict[str, int] = {}
        for r in raw_items:
            sid = str(r.get("source") or r.get("source_id") or "")
            if sid:
                counts_by_src[sid] = counts_by_src.get(sid, 0) + 1
        for src in enabled_sources:
            sid = src["id"]
            source_stats[sid] = {
                "status": "ok",
                "count": counts_by_src.get(sid, 0),
                "used_days": args.days or int(src.get("days", 14)),
                "error": "",
            }
    else:
        print(f"[LIVE] Collecting {len(enabled_sources)} enabled sources ({issue_label})...")
        for src in enabled_sources:
            stype = src["type"]
            if stype == "openfda_510k":
                got, st = collect_openfda_510k(src, ua, cfg, api_key, args.days)
            elif stype == "openfda_event":
                got, st = collect_openfda_maude(src, ua, cfg, api_key, args.days)
            elif stype == "openfda_recall":
                got, st = collect_openfda_recall(src, ua, cfg, api_key, args.days)
            elif stype == "pubmed":
                got, st = collect_pubmed(src, ua, cfg, args.days)
            elif stype == "clinicaltrials_v2":
                got, st = collect_clinicaltrials_v2(src, ua, cfg, args.days)
            elif stype == "rss":
                got, st = collect_rss(src, ua, cfg, args.days)
            else:
                got, st = [], {"status": "warn", "count": 0, "used_days": 0, "error": f"Unknown type: {stype}"}
            raw_items.extend(got)
            source_stats[src["id"]] = st
            print(f"  [{st['status'].upper()}] {src['id']}: {st['count']} items ({st['used_days']}d) {st['error']}")

    # Evaluate overall source health (INV-05)
    failed_sources = [sid for sid, st in source_stats.items() if st.get("status") == "error"]
    if enabled_sources and len(failed_sources) == len(enabled_sources):
        overall_status = "failed"
        print(
            f"[FAILED] All {len(enabled_sources)} enabled sources failed; "
            f"aborting without overwriting {args.output_dir}.",
            file=sys.stderr,
        )
        return 1
    elif failed_sources:
        overall_status = "degraded"
    else:
        overall_status = "healthy"

    ranked, dropped_invalid_count, dropped_filtered_count = process_and_rank_items(raw_items, cfg)

    output_dir = Path(args.output_dir)
    prev_history_path = output_dir / "data" / "history.json"
    prev_items: list[dict[str, Any]] = []
    if prev_history_path.exists():
        try:
            prev_payload = json.loads(prev_history_path.read_text(encoding="utf-8"))
            if isinstance(prev_payload, dict) and isinstance(prev_payload.get("items"), list):
                prev_items = prev_payload["items"]
            elif isinstance(prev_payload, list):
                prev_items = prev_payload
        except Exception as exc:  # noqa: BLE001
            print(f"[WARN] Could not parse existing history.json ({exc}); starting fresh history.", file=sys.stderr)

    merged_history = intel_core.merge_history(prev_items, ranked, generated_at)
    seen_lookup = {
        str(r.get("official_id") or ""): (r.get("first_seen_at", generated_at), r.get("last_seen_at", generated_at))
        for r in merged_history
    }
    for rec in ranked:
        first_seen, last_seen = seen_lookup.get(rec["official_id"], (generated_at, generated_at))
        rec["first_seen_at"] = first_seen
        rec["last_seen_at"] = last_seen

    maude_window_days = next(
        (int(s.get("days", 90)) for s in enabled_sources if s.get("type") == "openfda_event"),
        90,
    )
    if args.days:
        maude_window_days = args.days
    maude_clusters = intel_core.cluster_maude_events(ranked, cfg, window_days=maude_window_days)

    valid_codes = set(_extract_seven_codes(cfg))
    kpis = compute_kpis(ranked, maude_clusters, len(merged_history), valid_codes)

    grade_counts = {
        "S": sum(1 for x in ranked if x.get("grade_code") == "S"),
        "A": sum(1 for x in ranked if x.get("grade_code") == "A"),
        "B": sum(1 for x in ranked if x.get("grade_code") == "B"),
    }
    primary_count = sum(1 for x in ranked if x.get("tab_lane") == "primary")
    secondary_count = sum(1 for x in ranked if x.get("tab_lane") == "secondary")

    per_source_accepted: dict[str, int] = {}
    for x in ranked:
        sid = str(x.get("source_id") or "")
        if sid:
            per_source_accepted[sid] = per_source_accepted.get(sid, 0) + 1
    per_source_invalid: dict[str, int] = {}
    for x in raw_items:
        if not intel_core.validate_record_invariant(x):
            sid = str(x.get("source_id") or "")
            if sid:
                per_source_invalid[sid] = per_source_invalid.get(sid, 0) + 1

    health_sources = [
        {
            "source_id": src["id"],
            "id": src["id"],
            "name": src["name"],
            "status": source_stats[src["id"]]["status"],
            "fetched_count": source_stats[src["id"]]["count"],
            "accepted_count": per_source_accepted.get(src["id"], 0),
            "dropped_invalid_count": per_source_invalid.get(src["id"], 0),
            "used_window_days": source_stats[src["id"]]["used_days"],
            "latency_ms": source_stats[src["id"]].get("latency_ms", ""),
            "error_message": source_stats[src["id"]]["error"],
            "count": source_stats[src["id"]]["count"],
            "used_days": source_stats[src["id"]]["used_days"],
            "error": source_stats[src["id"]]["error"],
        }
        for src in enabled_sources
        if src["id"] in source_stats
    ]

    payload: dict[str, Any] = {
        "meta": {
            "project": "Project_21_MedDev_Intel",
            "mode": "dry-run" if args.dry_run else "live",
            "issue_label": issue_label,
            "run_date": today.isoformat(),
            "generated_at": generated_at,
            "total_items": len(ranked),
            "archive_total": len(merged_history),
            "primary_count": primary_count,
            "secondary_count": secondary_count,
            "dropped_invalid_count": dropped_invalid_count,
            "dropped_filtered_count": dropped_filtered_count,
            "grade_counts": grade_counts,
        },
        "kpis": kpis,
        "product_codes": cfg.get("product_codes", {}),
        "cta_config": cfg.get("cta_config", {}),
        "maude_clusters": maude_clusters,
        "health": {
            "run_id": generated_at,
            "overall_status": overall_status,
            "dropped_invalid_count": dropped_invalid_count,
            "dropped_filtered_count": dropped_filtered_count,
            "sources": health_sources,
        },
        "source_stats": source_stats,
        "items": ranked,
    }

    history_payload = {
        "meta": {
            "project": "Project_21_MedDev_Intel",
            "updated_at": generated_at,
            "total_items": len(merged_history),
        },
        "items": merged_history,
    }

    def _write_site(staging_dir: Path) -> None:
        data_dir = staging_dir / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "latest.json").write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (data_dir / "history.json").write_text(
            json.dumps(history_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        intel_core.write_audit_csv(data_dir / "ortho_fda_signals.csv", ranked)
        intel_core.write_social_teardown_md(data_dir / "weekly_social_teardown.md", payload)
        html_str = site_renderer.render_html(payload)
        (staging_dir / "index.html").write_text(html_str, encoding="utf-8")

    target_path = intel_core.atomic_write_site(output_dir, _write_site)

    print(
        f"\nArtifacts written atomically to {target_path} "
        f"(items={len(ranked)}, archive={len(merged_history)}, "
        f"dropped_invalid={dropped_invalid_count}, dropped_filtered={dropped_filtered_count}, "
        f"status={overall_status}):"
    )
    print(f"  - {target_path / 'data' / 'latest.json'}")
    print(f"  - {target_path / 'data' / 'history.json'}")
    print(f"  - {target_path / 'data' / 'ortho_fda_signals.csv'}")
    print(f"  - {target_path / 'data' / 'weekly_social_teardown.md'}")
    print(f"  - {target_path / 'index.html'}")

    if args.dry_run or args.no_sync:
        print("  [SKIP] Dashboard sync skipped (dry-run / --no-sync)")
    else:
        sync_dashboard(payload)
        print(f"  [SYNC] Synced {EVOLUTION_JSON} & {DASHBOARD_JSON}")

    return 0


if __name__ == "__main__":
    sys.exit(main())

