"""Build into a fresh directory, validate the result, then replace the last good bundle."""

import datetime as dt
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from pypdf import PdfReader

from .ats import PageOverflow, check_reading_order, compression_tip, expected_fields
from .model import CAREER, ROOT, load_profiles, load_records, projection, select_claims, write_json
from .render import linkedin, write_resume, write_website

MARKER = ".career-kit-generated"


def latexmk_path():
    engine = shutil.which("latexmk")
    if engine:
        return engine
    for folder in (ROOT / "build/ssot-tools/TinyTeX/bin").glob("*"):
        engine = shutil.which("latexmk", path=str(folder))
        if engine:
            return engine
    return None


def pdf_check(path, *, one_page, expected_links=None, fields=(), label=None, overflow_tip=(None, "")):
    label = label or path.name
    reader = PdfReader(path)
    texts = [page.extract_text() or "" for page in reader.pages]
    if one_page and len(texts) != 1:
        extra_lines = sum(len(t.strip().splitlines()) for t in texts[1:])
        raise PageOverflow(label, len(texts), extra_lines, *overflow_tip)
    if not texts or any(not t.strip() for t in texts):
        raise ValueError(f"No extractable text on a page of {label}")
    check_reading_order("\n".join(texts), fields, label)
    uris = []
    for page in reader.pages:
        for ref in page.get("/Annots", []):
            annotation = ref.get_object()
            if annotation.get("/Subtype") == "/Link":
                uris.append(str(annotation.get("/A", {}).get("/URI", "")))
    if expected_links is not None and sorted(uris) != sorted(expected_links):
        raise ValueError(f"Unexpected PDF link targets in {label}")
    return len(texts), len(uris)


def compile_pdfs(stage, as_of, one_page, expected_links, include_static, fields, profile_id, tip):
    engine = latexmk_path()
    if not engine:
        raise ValueError("Install latexmk and pdfLaTeX, or use --text-only")
    date = dt.datetime.fromisoformat(as_of).replace(tzinfo=dt.timezone.utc)
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(int(date.timestamp())), FORCE_SOURCE_DATE="1", TZ="UTC")
    env["PATH"] = str(Path(engine).parent) + os.pathsep + env.get("PATH", "")
    targets = {"resume": expected_links}
    if include_static:
        targets["resume-static"] = []
    proc = subprocess.run([engine, "-norc", "-pdf", "-interaction=nonstopmode", "-halt-on-error",
                           "-file-line-error", "-latexoption=-no-shell-escape", *(stem + ".tex" for stem in targets)],
                          cwd=stage, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        lines = proc.stdout.decode("utf-8", errors="replace").splitlines()
        raise ValueError("latexmk failed:\n" + "\n".join(lines[-35:]))
    checks = {}
    for stem, links in targets.items():
        label = profile_id + (" (static)" if stem == "resume-static" else "")
        pages, count = pdf_check(stage / (stem + ".pdf"), one_page=one_page, expected_links=links,
                                 fields=fields, label=label, overflow_tip=tip)
        checks[stem] = {"pages": pages, "links": count, "fieldsChecked": len(fields)}
        for suffix in (".aux", ".fdb_latexmk", ".fls", ".log", ".out", ".synctex.gz"):
            (stage / (stem + suffix)).unlink(missing_ok=True)
    return checks


def render_resume(folder, resume, profile, length, layout, jd, *, pdf, include_static, checks=None):
    selected, decisions = select_claims(resume, profile, length, jd)
    write_resume(folder, resume, selected, layout, length, profile, include_static=include_static)
    if pdf:
        links = ["mailto:" + resume["identity"]["email"]]
        links.extend(p["url"] for p in resume["identity"]["profiles"])
        links.extend(link["url"] for keys in selected.values() for key in keys
                     for link in resume["claims"][key].get("links", []))
        fields = expected_fields(resume, selected, profile, layout == "reader" and length == "full")
        profile_id = profile.get("id", "general")
        result = compile_pdfs(folder, resume["asOf"], length == "one-page", links, include_static,
                              fields, profile_id, compression_tip(resume, selected, profile_id))
        if checks is not None:
            checks.update(result)
    return decisions


def install_files(root, files, work):
    """Replace generated files only. If a PDF is open and replacement fails, restore the previous set."""
    lock = root / "build/.delivery.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError("Another build is installing the delivery files; retry after it finishes") from None
    installed = []
    try:
        for relative, source in files.items():
            target = root / relative
            if not target.resolve().is_relative_to(root):
                raise ValueError("Delivery path points outside the repository")
            target.parent.mkdir(parents=True, exist_ok=True)
            backup = None
            if target.exists():
                if not target.is_file():
                    raise ValueError(f"Expected a file at {relative}")
                if target.read_bytes() == source.read_bytes():
                    continue
                backup = work / "previous" / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup)
            source.replace(target)
            installed.append((target, backup))
    except BaseException:
        for target, backup in reversed(installed):
            if backup:
                backup.replace(target)
            else:
                target.unlink()
        raise
    finally:
        lock.rmdir()


def build(profile="general", length="one-page", layout="ats", jd="", out=None, text_only=False,
          data_path=CAREER, rules_path=None):
    data, rules = load_records(data_path, rules_path)
    profiles = load_profiles()
    if profile not in profiles:
        raise ValueError("Unknown profile. Choose from " + ", ".join(profiles))
    suffix = "-jd-" + hashlib.sha256(jd.encode()).hexdigest()[:10] if jd else ""
    base = ROOT / "build" / ("career" if data["dataset"] == "real" else "examples")
    dest = Path(out or base / f"{profile}-{length}-{layout}{suffix}").resolve()
    if not dest.is_relative_to((ROOT / "build").resolve()) or dest == (ROOT / "build").resolve():
        raise ValueError("Choose a dedicated output directory inside build/")
    if data["dataset"] == "example" and dest.is_relative_to((ROOT / "build/career").resolve()):
        raise ValueError("Example data belongs in a separate bundle outside build/career/")
    views = {name: projection(data, rules, name) for name in ("resume", "linkedin", "website")}
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Each writer owns its staging directory. Only one writer may exchange a named bundle.
    with tempfile.TemporaryDirectory(prefix=".career-", dir=dest.parent) as tmp:
        work = Path(tmp)
        stage = work / "result"
        stage.mkdir()
        decisions = render_resume(stage, views["resume"], profiles[profile], length, layout, jd,
                                  pdf=not text_only, include_static=True)
        (stage / "linkedin.md").write_text(linkedin(views["linkedin"]), encoding="utf-8", newline="\n")
        gaps = write_website(stage / "website", views["website"])
        write_json(stage / "review.json", {"profile": profile, "length": length, "template": layout,
                                          "selection": decisions, "websiteGaps": gaps})
        (stage / MARKER).write_text("career-kit v1\n", encoding="ascii")
        lock = dest.with_name("." + dest.name + ".lock")
        try:
            lock.mkdir()
        except FileExistsError:
            raise ValueError(f"Another build owns {lock.name}; retry after it finishes") from None
        try:
            backup = work / "previous"
            if dest.exists():
                if not (dest / MARKER).is_file():
                    raise ValueError("The output directory already exists and is not a generated career bundle")
                dest.rename(backup)
            try:
                stage.rename(dest)
            except BaseException:
                if backup.exists():
                    backup.rename(dest)
                raise
        finally:
            lock.rmdir()
    return dest
