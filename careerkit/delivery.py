"""Generate the regular résumé, three manual uploads, and the website's input together."""

from pathlib import Path
import re
import sys
import tempfile

from .ats import PageOverflow
from .build import install_files, render_resume
from .model import ROOT, load_profiles, load_records, projection, write_json
from .render import linkedin, write_website
from .review import ReviewError, refresh_review

REGULAR = Path("QijinXu_Resume.pdf")
MANUAL = Path("manual")
PDF_PATHS = {
    "general": REGULAR,
    "architect": MANUAL / "QijinXu_Resume_Architect.pdf",
    "director": MANUAL / "QijinXu_Resume_Engineering_Leadership.pdf",
}
STATIC = MANUAL / "QijinXu_Resume_Static.pdf"
SITE = Path("build/website/content/resume.json")


def linkedin_review(root):
    """Link to private local evidence without copying its contents into the handoff."""
    knowledge = root / "private/knowledge"
    lines = ["# LinkedIn review", "", "Copy the text for LinkedIn from [draft.md](draft.md).", ""]
    if (knowledge / "review-notes.md").is_file():
        lines.extend(["[Open local review notes](../../private/knowledge/review-notes.md)", ""])
    diffs = sorted(p for p in knowledge.glob("linkedin-*/comparison.json")
                   if re.fullmatch(r"linkedin-[0-9a-f]{16}", p.parent.name))
    if diffs:
        lines.extend(["Field-by-field comparisons", ""])
        for path in diffs:
            lines.append("- [Import snapshot " + path.parent.name.removeprefix("linkedin-") + "](../../" +
                         path.relative_to(root).as_posix() + ")")
    else:
        lines.append("Run `python career.py import-linkedin` with your source file, then rebuild to see comparisons here.")
    return "\n".join(lines).rstrip() + "\n"


def build_collection(root=ROOT, *, text_only=False):
    root = Path(root).resolve()
    data, rules = load_records(root / "career.json")
    if data["dataset"] != "real":
        raise ValueError("Only the real career file can supply the four delivery PDFs")
    profiles = load_profiles()
    resume = projection(data, rules, "resume")
    drafts = projection(data, rules, "linkedin")
    site = projection(data, rules, "website")
    build_dir = root / "build"
    build_dir.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".delivery-", dir=build_dir) as tmp:
        work = Path(tmp)
        files, selections, pdf_checks = {}, {}, {}
        for name, target in PDF_PATHS.items():
            section = work / name
            section.mkdir()
            checks = {}
            try:
                selections[name] = render_resume(section, resume, profiles[name], "one-page", "ats", "",
                                                 pdf=not text_only, include_static=name == "general", checks=checks)
            except PageOverflow as error:
                review_after_build(root, error.issue)
                raise
            if not text_only:
                files[target] = section / "resume.pdf"
                pdf_checks[name] = checks["resume"]
                if name == "general":
                    pdf_checks["static"] = checks["resume-static"]
        if not text_only:
            files[STATIC] = work / "general/resume-static.pdf"
        draft = work / "linkedin.md"
        draft.write_text(linkedin(drafts), encoding="utf-8", newline="\n")
        files[MANUAL / "LinkedIn/draft.md"] = draft
        review = work / "linkedin-review.md"
        review.write_text(linkedin_review(root), encoding="utf-8", newline="\n")
        files[MANUAL / "LinkedIn/review.md"] = review
        gaps = write_website(work / "website", site)
        files[SITE] = work / "website/content/resume.json"
        files[Path("build/website/resume.json")] = work / "website/resume.json"
        write_json(work / "review.json", {"selection": selections, "websiteGaps": gaps, "pdfChecks": pdf_checks})
        files[Path("build/review.json")] = work / "review.json"
        install_files(root, files, work)
    review_after_build(root, None if text_only else {})
    return root / (MANUAL / "LinkedIn/draft.md" if text_only else REGULAR)


def review_after_build(root, fit):
    try:
        refresh_review(root, fit=fit)
    except ReviewError as error:
        print(f"Résumé review pending: {error}", file=sys.stderr)
