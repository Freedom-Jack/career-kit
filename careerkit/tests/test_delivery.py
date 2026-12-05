from pathlib import Path
import shutil
import tempfile
import unittest

from pypdf import PdfReader

from careerkit.build import latexmk_path, pdf_check
from careerkit.delivery import PDF_PATHS, REGULAR, SITE, STATIC, build_collection, install_files
from careerkit.model import CAREER, ROOT, read_json, write_json


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "build").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "build", prefix="delivery-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "build").mkdir()
        shutil.copyfile(CAREER, self.root / "career.json")

    def test_text_only_uses_public_policy_and_links_to_local_notes(self):
        private = self.root / "private/knowledge"
        private.mkdir(parents=True)
        note = private / "review-notes.md"
        note.write_text("CONFIDENTIAL REVIEW FIXTURE", encoding="utf-8")
        data = read_json(self.root / "career.json")
        del data["allowlist"]["email-agent"]
        write_json(self.root / "career.json", data)
        build_collection(self.root, text_only=True)
        review = (self.root / "manual/LinkedIn/review.md").read_text(encoding="utf-8")
        self.assertIn("../../private/knowledge/review-notes.md", review)
        self.assertNotIn("CONFIDENTIAL REVIEW FIXTURE", review)
        self.assertNotIn("89%", (self.root / SITE).read_text(encoding="utf-8"))
        self.assertNotIn("89%", (self.root / "manual/LinkedIn/draft.md").read_text(encoding="utf-8"))
        self.assertFalse((self.root / REGULAR).exists())

    def test_install_restores_earlier_file_on_failure(self):
        regular = self.root / REGULAR
        regular.write_bytes(b"previous PDF")
        work = self.root / "build/stage"
        work.mkdir()
        incoming = work / "first"
        incoming.write_bytes(b"new PDF")
        other = work / "second"
        other.write_bytes(b"another PDF")
        (self.root / STATIC).mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "Expected a file"):
            install_files(self.root, {REGULAR: incoming, STATIC: other}, work)
        self.assertEqual(regular.read_bytes(), b"previous PDF")
        self.assertFalse((self.root / "build/.delivery.lock").exists())

    @unittest.skipUnless(latexmk_path(), "Delivery check needs latexmk and pdfLaTeX")
    def test_four_delivery_pdfs_and_distinct_focus(self):
        self.assertEqual(build_collection(self.root), self.root / REGULAR)
        self.assertEqual({p.relative_to(self.root) for p in self.root.rglob("*.pdf")},
                         {*PDF_PATHS.values(), STATIC})
        for target in PDF_PATHS.values():
            self.assertEqual(pdf_check(self.root / target, one_page=True), (1, 6))
        self.assertEqual(pdf_check(self.root / STATIC, one_page=True, expected_links=[]), (1, 0))
        text = {name: PdfReader(self.root / path).pages[0].extract_text() for name, path in PDF_PATHS.items()}
        self.assertIn("AI/ML Architecture & Engineering", text["architect"])
        self.assertIn("Engineering Leadership & Delivery", text["director"])
        self.assertLess(text["director"].index("Experience"), text["director"].index("Technical Skills"))
        selection = read_json(self.root / "build/review.json")["selection"]
        def picks(name):
            return [s["id"] for s in selection[name] if s["selected"]]
        self.assertEqual(picks("architect")[:3], ["migration-agent", "evaluation", "email-agent"])
        self.assertEqual(picks("director")[:2], ["technical-leadership", "email-agent"])
        self.assertTrue((self.root / SITE).is_file())
