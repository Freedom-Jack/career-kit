import hashlib
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from pypdf import PdfReader

from careerkit.build import build, latexmk_path, pdf_check
from careerkit.imports import compare, import_linkedin, read_linkedin
from careerkit.model import (ROOT, check_json_resume, claim_text, load_profiles, load_records,
                             projection, read_json, select_claims, write_json)
from careerkit.render import linkedin, website


class CareerTests(unittest.TestCase):
    def setUp(self):
        build_dir = ROOT / "build"
        build_dir.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="career-test-", dir=build_dir)
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.data, self.rules = load_records()
        self.data["dataset"] = "example"  # All mutations live only in this fixture.
        self.original = (ROOT / "data/career.json").read_bytes()

    def tearDown(self):
        self.assertEqual(self.original, (ROOT / "data/career.json").read_bytes())

    def inputs(self):
        data, policy = self.folder / "fixture.json", self.folder / "allow.json"
        write_json(data, self.data)
        write_json(policy, self.rules)
        return data, policy

    def bundle(self, name="result", **opts):
        data, policy = self.inputs()
        return build(out=self.folder / name, data_path=data, rules_path=policy, **opts)

    def test_invalid_data_and_duplicate_keys(self):
        key = "cgi-lead"
        record = self.data["roles"][key]
        for field, value in (("unexpected", 2), ("endDate", "2024-05"),
                             ("endDate", "2025-02-30"), ("source", "absent"), ("state", "guess")):
            with self.subTest(field=field, value=value):
                initial = dict(record)
                record[field] = value
                with self.assertRaises(ValueError):
                    load_records(*self.inputs())
                record.clear()
                record.update(initial)
        self.data["claims"]["email-agent"]["wording"]["linkedin"] = "Unbound {net_return}"
        with self.assertRaisesRegex(ValueError, "placeholder"):
            load_records(*self.inputs())
        duplicate = self.folder / "duplicate.json"
        duplicate.write_text('{"a":1,"a":2}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            read_json(duplicate)

    def test_role_selection_and_jd(self):
        view = projection(self.data, self.rules, "resume")
        profiles = load_profiles()
        outcomes = {p: select_claims(view, config, "one-page")[0]["cgi-lead"] for p, config in profiles.items()}
        self.assertEqual(len({tuple(ids) for ids in outcomes.values()}), len(profiles))
        self.assertEqual(outcomes["director"][0], "technical-leadership")
        self.assertEqual(outcomes["architect"][0], "migration-agent")
        self.assertEqual(select_claims(view, profiles["general"], "one-page", "evaluation regression")[0]["cgi-lead"][0],
                         "evaluation")
        self.assertEqual(len(select_claims(view, profiles["director"], "full")[0]["cgi-lead"]), 4)
        self.assertIn("targeting 50%", claim_text(view, "migration-agent", "resume"))
        for profile in profiles.values():
            self.assertEqual(set(select_claims(view, profile)[0]), set(view["roles"]))

    def test_undated_qualifications_and_independent_draft(self):
        view = projection(self.data, self.rules, "website")
        site, standard, gaps = website(view)
        check_json_resume(standard)
        self.assertEqual(len(standard["certificates"]), 2)
        self.assertEqual(site["certificates"], [])
        self.assertEqual(len(gaps), 2)
        self.assertIn("degree", site["education"][0])
        self.assertNotIn("degree", standard["education"][0])
        self.assertIn("## Projects", linkedin(view))
        self.assertIn("I led development", linkedin(view))
        self.data["certificates"]["azure-architect"]["date"] = "2020"  # Synthetic, never promoted.
        self.assertEqual(len(website(projection(self.data, self.rules, "website"))[0]["certificates"]), 1)

    def test_channel_denials_and_dependent_awards(self):
        self.rules["cgi-lead"] = ["linkedin"]
        self.rules["ai-ml"] = ["resume"]
        for channel in ("resume", "website"):
            view = projection(self.data, self.rules, channel)
            self.assertNotIn("email-agent", view["claims"])
            self.assertNotIn("impact-2026", view["awards"])
            self.assertNotIn("Two-time", view["identity"]["summary"])
        self.assertIn("Two-time", projection(self.data, self.rules, "linkedin")["identity"]["summary"])
        self.assertNotIn("ai-ml", projection(self.data, self.rules, "website")["skills"])
        self.rules.pop("identity")
        with self.assertRaisesRegex(ValueError, "identity"):
            projection(self.data, self.rules, "website")

    def test_supplemental_linkedin_sections_and_site_dependencies(self):
        view = projection(self.data, self.rules, "linkedin")
        doc = {"awards": [{"name": "CGI Impact Award", "date": "Jan 2024"}],
               "certificates": [{"name": self.data["certificates"]["azure-architect"]["name"],
                                 "start": "2021"}], "skills": [{"name": "Python"}]}
        report = compare(doc, view)
        self.assertEqual(report["awards"]["items"][0]["record"], "impact-2024")
        self.assertEqual(report["certificates"]["items"][0]["fields"]["start"]["status"], "review")
        self.assertEqual(report["skills"]["items"][0]["fields"]["name"]["status"], "same")
        self.assertNotIn("positions", report)
        view["identity"]["profiles"] = []
        with self.assertRaisesRegex(ValueError, "existing website"):
            website(view)

    def test_private_supplement_cannot_shadow_public_data(self):
        private_path = self.folder / "private.json"
        write_json(private_path, {"sources": {"extra": {"kind": "owner", "scope": "public", "reference": "x"}}})
        with self.assertRaisesRegex(ValueError, "private"):
            load_records(*self.inputs(), private_path)
        write_json(private_path, {"roles": {"cgi-lead": {}}})
        with self.assertRaisesRegex(ValueError, "collides"):
            load_records(*self.inputs(), private_path)

    def test_import_archive_and_idempotent_comparison(self):
        source = self.folder / "native.zip"
        with ZipFile(source, "w") as archive:
            archive.writestr("download/Positions.csv", "\ufeffCompany Name,Title,Started On,Finished On,Description\n"
                             'CGI,Alternate title,Jan 2025,,New wording\nCGI,Alternate title,Jan 2025,,New wording\n'
                             "Example Co,Intern,May 2019,Sep 2019,Candidate detail\n")
            archive.writestr("Profile.csv", "Summary,Private Email\nA different intro,DO-NOT-IMPORT\n")
            archive.writestr("Connections.csv", "Email\nDO-NOT-IMPORT\n")
        view = projection(self.data, self.rules, "linkedin")
        dest = import_linkedin(source, view, self.folder)
        self.assertEqual(dest, import_linkedin(source, view, self.folder))
        report = read_json(dest / "comparison.json")
        self.assertEqual(len(report["positions"]), 2)
        first, second = report["positions"]
        self.assertEqual((first["role"], first["fields"]["title"]["status"]), ("cgi-lead", "review"))
        self.assertEqual(first["fields"]["start"]["status"], "same")
        self.assertEqual(second["status"], "candidate")
        self.assertIn("education", report["missingSections"])
        self.assertNotIn("education", report)
        self.assertNotIn("DO-NOT-IMPORT", (dest / "snapshot.json").read_text(encoding="utf-8"))
        ambiguous = compare({"positions": [{"company": "CGI", "title": "Unclear"}]}, view)
        self.assertEqual(ambiguous["positions"][0]["status"], "ambiguous")
        bad = self.folder / "bad.json"
        write_json(bad, {"positions": [{"company": "Example"}]})
        with self.assertRaises(ValueError):
            read_linkedin(bad)

    def test_rebuild_preserves_last_good_output_and_foreign_files(self):
        directory = self.bundle(text_only=True)
        expected = (directory / "resume.tex").read_bytes()
        self.data["roles"]["cgi-lead"]["source"] = "missing"
        with self.assertRaises(ValueError):
            self.bundle(text_only=True)
        self.assertEqual((directory / "resume.tex").read_bytes(), expected)
        self.data["roles"]["cgi-lead"]["source"] = "resume-2026-12"
        foreign = self.folder / "foreign"
        foreign.mkdir()
        (foreign / "keep").touch()
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.bundle(name="foreign", text_only=True)
        self.assertTrue((foreign / "keep").is_file())
        with self.assertRaisesRegex(ValueError, "Example"):
            data, rules = self.inputs()
            build(out=ROOT / "build/career/never-created", text_only=True, data_path=data, rules_path=rules)

    @unittest.skipUnless(latexmk_path(), "PDF checks need latexmk and pdfLaTeX")
    def test_pdf_replay_metric_edit_and_private_canaries(self):
        # Simulated restricted material, limited to this temporary dataset.
        secret = "CONFIDENTIALCANARY"
        jd_secret = "RAWJDCANARY"
        self.data["sources"]["priv"] = {"kind": "owner", "scope": "private", "reference": secret}
        for idx, (state, source, allowed) in enumerate([
                ("documented", "priv", True), ("pending", "resume-2026-12", True),
                ("conflict", "resume-2026-12", True), ("documented", "resume-2026-12", False)]):
            key = f"probe-{idx}"
            self.data["claims"][key] = {"source": source, "state": state, "role": "cgi-lead",
                "kind": "project", "name": secret, "topics": [secret], "statement": secret,
                "links": [{"label": secret, "url": "https://example.org/" + secret}]}
            if allowed:
                self.rules[key] = ["resume", "website", "linkedin"]
        self.data["identity"]["locator"] = secret
        first = self.bundle(jd=jd_secret)
        second = self.bundle(name="repeat", jd=jd_secret)
        def digests(folder):
            return {p.relative_to(folder): hashlib.sha256(p.read_bytes()).digest()
                    for p in folder.rglob("*") if p.is_file()}
        self.assertEqual(digests(first), digests(second))
        self.data["claims"]["email-agent"]["metrics"]["autonomy"]["display"] = "88%"
        self.bundle(jd=jd_secret)
        for version, links in (("resume.pdf", 6), ("resume-static.pdf", 0)):
            self.assertEqual(pdf_check(first / version, one_page=True), (1, links))
            reader = PdfReader(first / version)
            content = reader.pages[0].extract_text()
            self.assertIn("88%", content)
            self.assertNotIn("89%", content)
            self.assertIn("Certifications", content)
            self.assertNotIn(secret, content + str(reader.metadata))
        for name in ("linkedin.md", "website/content/resume.json", "website/resume.json"):
            self.assertIn("88%", (first / name).read_text(encoding="utf-8"))
            self.assertNotIn("88%", (second / name).read_text(encoding="utf-8"))
        for file in first.rglob("*"):
            if file.is_file():
                self.assertNotIn(secret.encode(), file.read_bytes())
                self.assertNotIn(jd_secret.encode(), file.read_bytes())
