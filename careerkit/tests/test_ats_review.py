import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import Mock, patch

from pypdf import PdfWriter

from careerkit.ats import PageOverflow, check_reading_order
from careerkit.build import latexmk_path, pdf_check
from careerkit.delivery import REGULAR, build_collection
from careerkit.model import (CAREER, ROOT, check_rewrite, claim_text, load_profiles, load_records,
                             matches, projection, read_json, select_claims, write_json)
from careerkit.review import REPORT, REQUEST, STATE, ReviewError, refresh_review


class ATSTests(unittest.TestCase):
    def test_alias_selection_and_boundaries(self):
        view = projection(*load_records(), "resume")
        profile = load_profiles()["architect"]
        def hits(jd):
            return {r["id"] for r in select_claims(view, profile, jd=jd)[1] if r["jdTopics"]}
        self.assertEqual(hits("RAG"), {"migration-agent", "rag-chatbot"})
        self.assertEqual(hits("Retrieval‑Augmented Generation"), hits("RAG"))
        self.assertEqual(hits("retrieval augmented generation"), hits("RAG"))
        self.assertTrue(matches("large language models", "LLM"))
        self.assertFalse(matches("vLLM", "LLM"))
        self.assertFalse(matches("bragging", "RAG"))
        self.assertFalse(hits("direct reports"))

    def test_missing_email_wrong_date_order_and_heading_in_prose(self):
        fields = [("name", "Sample Person"), ("email", "person@example.org"), ("section", "Experience"),
                  ("job title", "Staff Engineer"), ("employment dates", "Jan 2025 – Present")]
        good = "Sample Person\nperson@example.org\nExperience\nStaff Engineer\nJan 2025 – Present"
        check_reading_order(good, fields, "fixture")
        for wrong in (good.replace(".org", ".organization"), good.replace("Experience", "Has experience"),
                      good.replace("Staff Engineer", "Senior Engineer"), good.replace("2025", "2024"),
                      good.replace("Staff Engineer\nJan 2025 – Present", "Jan 2025 – Present\nStaff Engineer")):
            with self.subTest(wrong=wrong), self.assertRaisesRegex(ValueError, "missed or reordered"):
                check_reading_order(wrong, fields, "fixture")

    def test_real_pdf_with_extra_page_names_edition_and_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.pdf"
            writer = PdfWriter()
            for _ in range(2):
                writer.add_blank_page(612, 792)
            writer.write(path)
            with self.assertRaisesRegex(PageOverflow, "architect: expected 1 page, found 2") as exc:
                pdf_check(path, one_page=True, label="architect", overflow_tip=("long-bullet", "Shorten this experience"))
            self.assertEqual(exc.exception.issue["id"], "claims.long-bullet")


class ReviewTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "build").mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=ROOT / "build", prefix="ats-test-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.career = self.root / "career.json"
        shutil.copyfile(CAREER, self.career)
        env = patch("careerkit.review.getenv", return_value=None)
        env.start()
        self.addCleanup(env.stop)
        self.reviewed = Mock(side_effect=lambda p, m: {"requestId": p["requestId"], "suggestions": []})

    def review(self, **options):
        return refresh_review(self.root, runner=self.reviewed, **options)

    def edit(self, change):
        data = read_json(self.career)
        change(data)
        write_json(self.career, data)

    def response(self, suggestions):
        path = self.root / "response.json"
        write_json(path, {"requestId": read_json(self.root / REQUEST)["requestId"], "suggestions": suggestions})
        return path

    def test_batch_once_deduplicate_and_review_only_changed_edition(self):
        self.review(model="test-model")
        self.assertEqual(self.reviewed.call_count, 1)
        first = self.reviewed.call_args.args[0]
        self.assertFalse(any("static" in row["profiles"] for row in first["changes"]))
        self.review()
        self.edit(lambda data: data.update(asOf="2026-12-05"))
        self.review()
        self.assertEqual(self.reviewed.call_count, 1)
        self.edit(lambda d: d["claims"]["email-agent"]["metrics"]["autonomy"].update(display="88%"))
        self.review()
        changes = self.reviewed.call_args.args[0]["changes"]
        self.assertEqual([r["id"] for r in changes], ["claims.email-agent"])
        self.assertEqual(set(changes[0]["profiles"]), {"general", "architect", "director"})
        self.edit(lambda d: d["claims"]["email-agent"].update(profileWording={
            "architect": "Led an enterprise email agent handling {autonomy} autonomously across {volume} emails monthly."}))
        self.review()
        self.assertEqual(self.reviewed.call_args.args[0]["changes"][0]["profiles"], ["architect"])
        view = projection(*load_records(self.career), "resume")
        self.assertIn("handling 88%", claim_text(view, "email-agent", "resume", "architect"))
        for channel, target in (("resume", "director"), ("resume", "general"), ("website", None), ("linkedin", None)):
            self.assertNotIn("handling 88%", claim_text(view, "email-agent", channel, target))
        self.assertEqual(read_json(self.root / REQUEST)["changes"], [])

    def test_manual_approval_stale_response_and_sensitive_fields(self):
        data = read_json(self.career)
        data["claims"]["email-agent"]["locator"] = "FIXTURE-SECRET-LOCATOR"
        data["identity"]["email"] = "ignored@example.org"
        data["claims"]["regulatory-updates"].update(state="pending", statement="FIXTURE-PENDING {reduction}")
        del data["allowlist"]["data-lineage"]
        data["claims"]["data-lineage"]["statement"] = "FIXTURE-DENIED"
        write_json(self.career, data)
        self.review(prepare_only=True)
        packet = read_json(self.root / REQUEST)
        for secret in ("FIXTURE-", "ignored@example.org", "https://", "locator"):
            self.assertNotIn(secret, json.dumps(packet))
        suggestion = {"id": "claims.migration-agent", "profile": "architect",
                      "wording": "Lead a migration agent using LangGraph, RAG and vLLM, targeting {effort} less manual work.",
                      "reason": "Make the hands-on architecture clear."}
        path = self.response([suggestion])
        self.edit(lambda d: d["claims"]["migration-agent"]["metrics"]["effort"].update(display="45%"))
        with self.assertRaisesRegex(ReviewError, "Stale"):
            self.review(response_path=path)
        path = self.response([suggestion])
        before = self.career.read_bytes()
        self.review(response_path=path)
        self.review(response_path=path)
        self.assertEqual(before, self.career.read_bytes())
        report = (self.root / REPORT).read_text(encoding="utf-8")
        for term in ("Architect", "Original", "Suggestion", "45%", "resume-2026-12", "{effort}"):
            self.assertIn(term, report)
        self.edit(lambda d: d["allowlist"].pop("cgi-lead"))
        self.review(prepare_only=True)
        for file in (REPORT, REQUEST, STATE):
            self.assertNotIn("claims.migration-agent", (self.root / file).read_text(encoding="utf-8"))

    def test_invalid_rewrites_and_duplicate_award_are_rejected(self):
        self.review(prepare_only=True)
        fact = {"effort": {"display": "50%", "kind": "target"}}
        for sentence in ("Reduced work by {effort}.", "Reduced work by {effort}, beating the target.",
                         "Aim to cut cost 80%.", "Target {effort} with 25 direct reports."):
            with self.subTest(sentence=sentence), self.assertRaises(ValueError):
                check_rewrite("Target {effort} less work.", sentence, fact)
        with self.assertRaisesRegex(ValueError, "Direct reports"):
            check_rewrite("Coordinate a team of {team}.", "Manage {team} direct reports.", {"team": {"kind": "reported"}})
        with self.assertRaisesRegex(ValueError, "estimate"):
            check_rewrite("Estimate {m} saved.", "Delivered {m} savings.", {"m": {"kind": "estimate"}})
        row = {"id": "identity.summary", "profile": "shared", "wording": "CGI Impact Award winner.", "reason": "shorter"}
        with self.assertRaisesRegex(ReviewError, "repeats an award"):
            self.review(response_path=self.response([row]))
        with self.assertRaisesRegex(ReviewError, "Schema violation"):
            self.review(response_path=self.response([row] * 4))
        self.assertTrue(read_json(self.root / REQUEST)["changes"])

    def test_revocation_during_model_call_refreshes_packet_without_an_extra_call(self):
        def revoke(packet, model):
            self.edit(lambda d: d["allowlist"].pop("cgi-lead"))
            return {"requestId": packet["requestId"], "suggestions": []}
        self.reviewed.side_effect = revoke
        with self.assertRaisesRegex(ReviewError, "changed during review"):
            self.review(model="test-model")
        self.assertEqual(self.reviewed.call_count, 1)
        for path in (REPORT, REQUEST, STATE):
            self.assertNotIn("migration-agent", (self.root / path).read_text(encoding="utf-8"))

    def test_failure_retry_no_model_in_ci_and_overflow_cache(self):
        self.review(model="test-model")
        self.edit(lambda d: d["claims"]["email-agent"]["metrics"]["autonomy"].update(display="88%"))
        with patch("careerkit.review.getenv", return_value="true"):
            self.review()
        self.assertEqual(self.reviewed.call_count, 1)
        self.reviewed.side_effect = ReviewError("offline")
        with self.assertRaisesRegex(ReviewError, "offline"):
            self.review()
        self.review()
        self.assertEqual(self.reviewed.call_count, 2)
        self.reviewed.side_effect = lambda p, m: {"requestId": p["requestId"], "suggestions": []}
        self.review(retry=True)
        fit = {"profile": "architect", "id": "claims.migration-agent", "pages": 2, "overflowLines": 2}
        self.review(fit=fit)
        final_request = self.reviewed.call_args.args[0]
        self.assertEqual(final_request["shortenForOnePage"], fit)
        self.assertEqual(final_request["changes"][0]["profiles"], ["architect"])
        self.review(fit=fit)
        self.review(fit={})
        self.assertEqual(self.reviewed.call_count, 4)

    @unittest.skipUnless(latexmk_path(), "Needs a real PDF engine")
    def test_overflow_preserves_last_delivery_and_prepares_shortening(self):
        (self.root / REGULAR).write_bytes(b"previous good delivery")
        self.edit(lambda d: d["claims"]["evaluation"].update(statement="Evaluate production systems. " * 160))
        with self.assertRaisesRegex(PageOverflow, r"general: expected 1 page.*claims.evaluation"):
            build_collection(self.root)
        self.assertEqual((self.root / REGULAR).read_bytes(), b"previous good delivery")
        self.assertEqual(read_json(self.root / REQUEST)["shortenForOnePage"]["id"], "claims.evaluation")
