"""Offline deterministic unit & end-to-end tests for Project_21_MedDev_Intel.

Pure Python 3.11+ standard-library unittest suite covering INV-01 through INV-05,
MAUDE clustering reproducibility, dry-run end-to-end pipeline + verify_invariants,
and site_renderer output guarantees.
"""

from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(PROJECT_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import intel_core  # noqa: E402
import run as pipeline_run  # noqa: E402
import site_renderer  # noqa: E402
import verify_invariants  # noqa: E402

FIXTURE_PATH = PROJECT_ROOT / "tests" / "fixtures" / "denoising_regression.json"
SEVEN_CODES = ("GWO", "HRS", "MAX", "ODP", "NKB", "OLO", "HAW")
SIX_TELEMETRY_EVENTS = (
    "tab_switch",
    "filter_apply",
    "csv_export",
    "official_link_click",
    "newsletter_cta_click",
    "custom_inquiry_cta_click",
)


def _dir_sha256(root: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        h.update(rel.encode("utf-8"))
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


class TestMedDevIntelPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cfg: dict[str, Any] = pipeline_run.load_config()
        cls.fixture: dict[str, Any] = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    # ---- INV-01: Official traceability & dirty-sample dropping ----
    def test_inv01_validate_record_invariant_and_drop_dirty(self) -> None:
        for invalid in self.fixture["invalid_samples"]:
            self.assertFalse(
                intel_core.validate_record_invariant(invalid),
                f"Expected invalid sample to fail INV-01: {invalid}",
            )

        self.assertFalse(intel_core.validate_record_invariant({"official_id": "None", "url": "https://fda.gov/a"}))
        self.assertFalse(intel_core.validate_record_invariant({"official_id": "null", "url": "https://fda.gov/a"}))
        self.assertFalse(intel_core.validate_record_invariant({"official_id": "K260001", "url": "http://"}))
        self.assertTrue(
            intel_core.validate_record_invariant(
                {"official_id": "K260001", "url": "https://www.accessdata.fda.gov/pmn?ID=K260001"}
            )
        )

        mixed = list(self.fixture["positive_samples"][:2]) + list(self.fixture["invalid_samples"])
        ranked, dropped_invalid, dropped_filtered = pipeline_run.process_and_rank_items(mixed, self.cfg)
        self.assertEqual(dropped_invalid, len(self.fixture["invalid_samples"]))
        self.assertEqual(dropped_filtered, 0)
        self.assertEqual(len(ranked), 2)
        for rec in ranked:
            self.assertTrue(intel_core.validate_record_invariant(rec))

    # ---- INV-02: Permanent positive/negative denoising regression ----
    def test_inv02_denoising_regression_zero_mislabels(self) -> None:
        positives = self.fixture["positive_samples"]
        negatives = self.fixture["negative_samples"]
        self.assertGreaterEqual(len(positives), 8)
        self.assertGreaterEqual(len(negatives), 4)

        seen_codes: set[str] = set()
        saw_secondary_class1 = False

        for sample in positives:
            self.assertTrue(intel_core.validate_record_invariant(sample))
            routed = intel_core.route_and_filter_item(sample, self.cfg)
            self.assertIsNotNone(routed, f"Positive sample unexpectedly dropped: {sample['official_id']}")
            assert routed is not None
            self.assertEqual(
                routed["tab_lane"],
                sample["expected_tab_lane"],
                f"Wrong tab_lane for {sample['official_id']}",
            )
            for code in routed["product_codes"]:
                if code in SEVEN_CODES:
                    seen_codes.add(code)
            if routed.get("recall_class") == "Class I" and routed["tab_lane"] == "secondary":
                saw_secondary_class1 = True

        self.assertEqual(seen_codes, set(SEVEN_CODES))
        self.assertTrue(saw_secondary_class1)

        for neg in negatives:
            routed = intel_core.route_and_filter_item(neg, self.cfg)
            self.assertIsNone(routed, f"Negative sample leaked through filter: {neg['title']}")

    # ---- INV-03: Idempotent history merge & immutable first_seen_at ----
    def test_inv03_merge_history_idempotent_and_first_seen_immutable(self) -> None:
        t1 = "2026-12-01T06:00:00Z"
        t2 = "2026-12-08T06:00:00Z"
        t3 = "2026-12-15T06:00:00Z"

        batch1 = [
            {
                "official_id": "K260114",
                "event_date": "2026-12-01",
                "title": "PEEK Cranioplasty Plate",
                "url": "https://www.accessdata.fda.gov/pmn?ID=K260114",
            },
            {
                "official_id": "K260205",
                "event_date": "2026-11-28",
                "title": "Locking Bone Plate",
                "url": "https://www.accessdata.fda.gov/pmn?ID=K260205",
            },
        ]

        h1 = intel_core.merge_history([], batch1, t1)
        self.assertEqual(len(h1), 2)
        h1_map = {r["official_id"]: r for r in h1}
        self.assertEqual(h1_map["K260114"]["first_seen_at"], t1)
        self.assertEqual(h1_map["K260114"]["last_seen_at"], t1)

        # Second identical run with attempted first_seen_at tamper in incoming record
        batch2 = [
            {
                "official_id": "K260114",
                "event_date": "2026-12-01",
                "title": "PEEK Cranioplasty Plate Updated",
                "url": "https://www.accessdata.fda.gov/pmn?ID=K260114",
                "first_seen_at": "2099-01-01T00:00:00Z",
            }
        ]
        h2 = intel_core.merge_history(h1, batch2, t2)
        self.assertEqual(len(h2), 2)
        h2_map = {r["official_id"]: r for r in h2}
        self.assertEqual(h2_map["K260114"]["first_seen_at"], t1)
        self.assertEqual(h2_map["K260114"]["last_seen_at"], t2)
        self.assertEqual(h2_map["K260205"]["first_seen_at"], t1)
        self.assertEqual(h2_map["K260205"]["last_seen_at"], t1)

        # Incremental third run adding a new record
        batch3 = [
            {
                "official_id": "K260309",
                "event_date": "2026-12-14",
                "title": "Cervical Cage",
                "url": "https://www.accessdata.fda.gov/pmn?ID=K260309",
            }
        ]
        h3 = intel_core.merge_history(h2, batch3, t3)
        self.assertEqual(len(h3), 3)
        h3_ids = [r["official_id"] for r in h3]
        self.assertEqual(len(h3_ids), len(set(h3_ids)))
        h3_map = {r["official_id"]: r for r in h3}
        self.assertEqual(h3_map["K260114"]["first_seen_at"], t1)
        self.assertEqual(h3_map["K260309"]["first_seen_at"], t3)
        self.assertEqual(h3_map["K260309"]["last_seen_at"], t3)

    # ---- INV-04: UTF-8-SIG audit CSV BOM, columns & zero None/null ----
    def test_inv04_write_audit_csv_bom_columns_and_zero_nulls(self) -> None:
        sample_rows = [
            {
                "official_id": "K260114",
                "id_type": "510k",
                "tab_lane": "primary",
                "product_codes": ["GWO", None, "None"],
                "title": "PEEK Cranioplasty\nSystem",
                "applicant_or_sponsor": None,
                "event_date": "2026-12-18",
                "recall_class": "null",
                "maude_cluster": "None",
                "predicate_hint": "See FDA 510(k) Summary PDF",
                "url": "https://www.accessdata.fda.gov/pmn?ID=K260114",
                "summary": "Cleared cranioplasty implant.",
                "first_seen_at": "2026-12-18T06:00:00Z",
                "last_seen_at": "2026-12-18T06:00:00Z",
                "extra_unmapped_field": "should_be_ignored",
            }
        ]
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "ortho_fda_signals.csv"
            intel_core.write_audit_csv(csv_path, sample_rows)

            raw_bytes = csv_path.read_bytes()
            self.assertTrue(raw_bytes.startswith(b"\xef\xbb\xbf"))

            with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
                reader = csv.DictReader(fh)
                self.assertEqual(tuple(reader.fieldnames or ()), intel_core.AUDIT_CSV_COLUMNS)
                rows = list(reader)
                self.assertEqual(len(rows), 1)
                row = rows[0]
                self.assertNotIn(None, row)
                for col, val in row.items():
                    self.assertIsNotNone(val, f"Missing value in column {col}")
                    self.assertNotIn(val.strip().lower(), {"none", "null"}, f"Literal None/null in {col}")
                self.assertEqual(row["product_codes"], "GWO")
                self.assertEqual(row["title"], "PEEK Cranioplasty System")

    # ---- INV-05: Atomic rollback, predicate fallback, empty mdr_text ----
    def test_inv05_atomic_write_rollback_and_fallbacks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "site"
            (target / "data").mkdir(parents=True)
            (target / "index.html").write_text("<html>original</html>", encoding="utf-8")
            (target / "data" / "latest.json").write_text('{"items":[]}\n', encoding="utf-8")
            before_sha = _dir_sha256(target)

            def _failing_writer(staging_dir: Path) -> None:
                (staging_dir / "index.html").write_text("<html>partial</html>", encoding="utf-8")
                raise RuntimeError("Simulated mid-write failure")

            with self.assertRaises(RuntimeError):
                intel_core.atomic_write_site(target, _failing_writer)

            after_sha = _dir_sha256(target)
            self.assertEqual(before_sha, after_sha)

            # Verify no lingering staging directories
            leftovers = [p.name for p in Path(tmp).iterdir() if "_staging_" in p.name]
            self.assertEqual(leftovers, [])

        # Missing predicate degrades to "See FDA 510(k) Summary PDF"
        self.assertEqual(
            pipeline_run._normalize_510k_predicate({"k_number": "K260114"}),
            "See FDA 510(k) Summary PDF",
        )
        ranked, _, _ = pipeline_run.process_and_rank_items(
            [
                {
                    "official_id": "K260999",
                    "id_type": "510k",
                    "source": "openfda_510k",
                    "product_codes": ["GWO"],
                    "title": "PEEK Cranial Plate Without Predicate",
                    "applicant_or_sponsor": "Test Med Inc.",
                    "event_date": "2026-12-18",
                    "predicate_hint": "",
                    "url": "https://www.accessdata.fda.gov/pmn?ID=K260999",
                    "summary": "Cranioplasty plate summary.",
                }
            ],
            self.cfg,
        )
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0]["predicate_hint"], "See FDA 510(k) Summary PDF")

        # Empty or short mdr_text classifies into unspecified_review
        self.assertEqual(intel_core.classify_maude_narrative("", self.cfg), "unspecified_review")
        self.assertEqual(intel_core.classify_maude_narrative("Pending info", self.cfg), "unspecified_review")

    # ---- MAUDE clustering reproducibility ----
    def test_maude_clustering_reproducible_and_deduped(self) -> None:
        maude_items = [
            {
                "official_id": "MDR-1001",
                "id_type": "mdr_report_key",
                "source": "openfda_event",
                "product_codes": ["NKB"],
                "event_date": "2026-12-15",
                "url": "https://www.accessdata.fda.gov/maude/1001",
                "narrative": "Pedicle screw breakage and rod fatigue fracture observed post-operatively.",
            },
            # Duplicate official_id should be deduplicated
            {
                "official_id": "MDR-1001",
                "id_type": "mdr_report_key",
                "source": "openfda_event",
                "product_codes": ["NKB"],
                "event_date": "2026-12-15",
                "url": "https://www.accessdata.fda.gov/maude/1001",
                "narrative": "Pedicle screw breakage and rod fatigue fracture observed post-operatively.",
            },
            {
                "official_id": "MDR-1002",
                "id_type": "mdr_report_key",
                "source": "openfda_event",
                "product_codes": ["OLO"],
                "event_date": "2026-12-14",
                "url": "https://www.accessdata.fda.gov/maude/1002",
                "narrative": "Robotic arm optical tracking registration drift caused software trajectory offset.",
            },
            {
                "official_id": "MDR-1003",
                "id_type": "mdr_report_key",
                "source": "openfda_event",
                "product_codes": ["HAW"],
                "event_date": "2026-12-13",
                "url": "https://www.accessdata.fda.gov/maude/1003",
                "narrative": "",
            },
        ]

        res1 = intel_core.cluster_maude_events(maude_items, self.cfg, window_days=90)
        res2 = intel_core.cluster_maude_events(maude_items, self.cfg, window_days=90)
        self.assertEqual(res1, res2)
        self.assertEqual(res1["total_deduped_reports"], 3)

        counts = {c["cluster_key"]: c["count"] for c in res1["clusters"]}
        self.assertEqual(counts["mechanical_material"], 1)
        self.assertEqual(counts["software_navigation"], 1)
        self.assertEqual(counts["unspecified_review"], 1)

    # ---- End-to-end dry-run + verify_invariants (1st & 2nd run with --prev-history) ----
    def test_e2e_dry_run_produces_five_files_and_passes_verify_invariants(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site_dir = Path(tmp) / "site"
            prev_history_copy = Path(tmp) / "prev_history.json"

            # First dry-run
            proc1 = subprocess.run(
                [sys.executable, str(PROJECT_ROOT / "run.py"), "--dry-run", "--output-dir", str(site_dir), "--no-sync"],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc1.returncode, 0, f"run.py failed:\n{proc1.stdout}\n{proc1.stderr}")

            expected_files = [
                site_dir / "index.html",
                site_dir / "data" / "latest.json",
                site_dir / "data" / "history.json",
                site_dir / "data" / "ortho_fda_signals.csv",
                site_dir / "data" / "weekly_social_teardown.md",
            ]
            for fpath in expected_files:
                self.assertTrue(fpath.exists() and fpath.stat().st_size > 0, f"Missing or empty: {fpath}")

            # Verify invariants on first run
            ver1 = subprocess.run(
                [sys.executable, str(PROJECT_ROOT / "scripts" / "verify_invariants.py"), "--site-dir", str(site_dir)],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(ver1.returncode, 0, f"verify_invariants failed:\n{ver1.stdout}\n{ver1.stderr}")
            self.assertIn("INVARIANTS_OK", ver1.stdout)

            # Save prev_history.json and execute second dry-run into the same site_dir
            prev_history_copy.write_text(
                (site_dir / "data" / "history.json").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            proc2 = subprocess.run(
                [sys.executable, str(PROJECT_ROOT / "run.py"), "--dry-run", "--output-dir", str(site_dir), "--no-sync"],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc2.returncode, 0, f"2nd run.py failed:\n{proc2.stdout}\n{proc2.stderr}")

            ver2 = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_ROOT / "scripts" / "verify_invariants.py"),
                    "--site-dir",
                    str(site_dir),
                    "--prev-history",
                    str(prev_history_copy),
                ],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(ver2.returncode, 0, f"2nd verify_invariants failed:\n{ver2.stdout}\n{ver2.stderr}")
            self.assertIn("INVARIANTS_OK", ver2.stdout)

            # Negative check: verify_invariants catches tampered first_seen_at
            tampered = json.loads(prev_history_copy.read_text(encoding="utf-8"))
            tampered["items"][0]["first_seen_at"] = "1999-01-01T00:00:00Z"
            prev_history_copy.write_text(json.dumps(tampered), encoding="utf-8")
            ok_tamper, logs_tamper = verify_invariants.verify_site(site_dir, prev_history_path=prev_history_copy)
            self.assertFalse(ok_tamper)
            self.assertTrue(any("INV-03" in line and "[FAIL]" in line for line in logs_tamper))

    # ---- site_renderer.render_html guarantees ----
    def test_site_renderer_contains_seven_codes_six_telemetry_events_and_no_oeo(self) -> None:
        raw_items = intel_core.build_dry_run_items(self.cfg)
        ranked, dropped_inv, dropped_flt = pipeline_run.process_and_rank_items(raw_items, self.cfg)
        maude_clusters = intel_core.cluster_maude_events(ranked, self.cfg, window_days=90)
        payload = {
            "meta": {
                "generated_at": "2026-12-23T06:00:00Z",
                "total_items": len(ranked),
                "archive_total": len(ranked),
            },
            "product_codes": self.cfg["product_codes"],
            "cta_config": self.cfg["cta_config"],
            "maude_clusters": maude_clusters,
            "health": {
                "overall_status": "healthy",
                "dropped_invalid_count": dropped_inv,
                "dropped_filtered_count": dropped_flt,
                "sources": [],
            },
            "items": ranked,
        }
        html_out = site_renderer.render_html(payload)
        self.assertTrue(html_out.strip())
        for code in SEVEN_CODES:
            self.assertIn(code, html_out, f"Missing product code {code} in rendered HTML")
        for ev in SIX_TELEMETRY_EVENTS:
            self.assertIn(ev, html_out, f"Missing telemetry event {ev} in rendered HTML")
        self.assertNotIn("OEO", html_out)

    # ---- v2.1 P2 tuning: encoding cleanup, orthospinenews routing, expanded MAUDE rules ----
    def test_v21_p2_encoding_cleanup_and_routing_tuning(self) -> None:
        self.assertEqual(
            intel_core.sanitize_encoding_text("SOLERA® VOYAGER\u00bf Spinal  System — doesn\u00bft fail\ufffd"),
            "SOLERA® VOYAGER Spinal System — doesn't fail",
        )
        rss_sample = {
            "official_id": "RSS-ORTHO1",
            "id_type": "rss",
            "source": "orthospinenews",
            "product_codes": [],
            "title": "What's next in orthopaedics? AAOS spotlights five trends to watch in 2027",
            "url": "https://orthospinenews.com/2026/12/22/whats-next-in-orthopaedics/",
            "summary": "Robotic-assisted joint replacement outlook.",
        }
        routed = intel_core.route_and_filter_item(rss_sample, self.cfg)
        self.assertIsNotNone(routed)
        assert routed is not None
        self.assertEqual(routed["tab_lane"], "primary")

        cluster_key = intel_core.classify_maude_narrative(
            "During adjusting the rod, separation of the screw from the tulip head of a pedicle screw occurred.",
            self.cfg,
        )
        self.assertEqual(cluster_key, "mechanical_material")

        routed_enc = intel_core.route_and_filter_item(
            {
                "official_id": "MDR-9990001",
                "id_type": "mdr_report_key",
                "source": "openfda_event",
                "product_codes": ["NKB"],
                "title": "ELEVATE\u00bf Spinal System",
                "summary": "It doesn\u00bft lock properly due to screw separation.",
                "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=9990001",
            },
            self.cfg,
        )
        self.assertIsNotNone(routed_enc)
        assert routed_enc is not None
        self.assertNotIn("\u00bf", routed_enc["title"])
        self.assertIn("doesn't", routed_enc["summary"])
        self.assertEqual(routed_enc["maude_cluster"], "mechanical_material")

        # Class I recall with "bariatric" must never be dropped by soft-tissue negative keywords
        bariatric_c1 = intel_core.route_and_filter_item(
            {
                "official_id": "Z-0480-2027",
                "id_type": "recall_number",
                "source": "openfda_recall",
                "product_codes": [],
                "recall_class": "Class I",
                "title": "Class I Recall: Medline Brand bariatric beds",
                "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfres/res.cfm?id=99999",
                "summary": "Severe entrapment risk.",
            },
            self.cfg,
        )
        self.assertIsNotNone(bariatric_c1)
        assert bariatric_c1 is not None
        self.assertEqual(bariatric_c1["tab_lane"], "secondary")

        # Damaged packaging must route to packaging_sterility, not mechanical_material
        self.assertEqual(
            intel_core.classify_maude_narrative(
                "Sterile barrier damaged packaging seal breach observed before surgery.",
                self.cfg,
            ),
            "packaging_sterility",
        )


if __name__ == "__main__":
    unittest.main()
