"""Read owner-provided files locally. A comparison never edits the knowledge base."""

import csv
import hashlib
import io
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

from pypdf import PdfReader

from .model import ROOT, claim_text, read_json, write_json

# Select only professional columns from a native English-language LinkedIn export.
TABLES = {
    "profile": ("profile", {"Summary": "summary", "Headline": "headline"}),
    "positions": ("positions", {"Company Name": "company", "Title": "title", "Started On": "start",
                  "Finished On": "end", "Description": "description", "Location": "location",
                  "Employment Type": "employmentType"}),
    "skills": ("skills", {"Name": "name"}),
    "education": ("education", {"School Name": "institution", "Degree Name": "degree",
                  "Field Of Study": "area", "Start Date": "start", "End Date": "end", "Notes": "notes"}),
    "projects": ("projects", {"Title": "name", "Description": "description", "Url": "url",
                 "Started On": "start", "Finished On": "end"}),
    "certifications": ("certificates", {"Name": "name", "Authority": "issuer", "Url": "url",
                       "Started On": "start", "Finished On": "end"}),
    "honors": ("awards", {"Title": "name", "Description": "description", "Issued On": "date"}),
}


def clean_text(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().replace("’", "'").split())


def normalize_date(value):
    value = value.strip()
    if clean_text(value) in ("", "present", "current"):
        return ""
    for fmt in ("%Y-%m-%d", "%Y-%m", "%b %Y", "%B %Y", "%Y"):
        try:
            date = datetime.strptime(value, fmt)
            if fmt in ("%Y", "%Y-%m-%d"):
                return date.strftime(fmt)
            return date.strftime("%Y-%m")
        except ValueError:
            pass
    return value  # Retain unfamiliar source dates for human review.


def from_csv(files):
    doc = {}
    for name, raw in files:
        key = Path(name).stem.casefold()
        section, fields = TABLES[key]
        if section in doc or (section == "profile" and ("summary" in doc or "headline" in doc)):
            raise ValueError(f"More than one export table for {section}")
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
        if not set(fields).intersection(reader.fieldnames or []):
            raise ValueError(f"Unrecognized {section} export columns")
        rows = [{alias: row[col].strip() for col, alias in fields.items() if row.get(col)}
                for row in reader]
        if section == "profile":
            if rows:
                doc.update(rows[0])
        else:
            doc[section] = [row for row in rows if row]
    return doc


def read_linkedin(path):
    path = Path(path)
    def eligible(name):
        p = Path(name)
        return p.suffix.casefold() == ".csv" and p.stem.casefold() in TABLES
    if path.is_dir():
        doc = from_csv((p.name, p.read_bytes()) for p in sorted(path.rglob("*")) if p.is_file() and eligible(p.name))
    elif path.suffix.casefold() == ".zip":
        with ZipFile(path) as archive:
            entries = [i for i in archive.infolist() if eligible(i.filename)]
            if sum(i.file_size for i in entries) > 32 * 1024 * 1024:
                raise ValueError("Selected career tables exceed 32 MiB")
            doc = from_csv((i.filename, archive.read(i)) for i in entries)
    elif path.suffix.casefold() == ".json":
        original = read_json(path)
        if not isinstance(original, dict):
            raise ValueError("A manual snapshot must be a JSON object")
        doc = {k: original[k] for k in ("summary", "headline", "reference", "positions", "skills", "projects",
                                         "education", "awards", "certificates") if k in original}
    else:
        raise ValueError("Use an official ZIP, its directory, or a manual JSON snapshot")
    if not set(doc) - {"reference"}:
        raise ValueError("No supported LinkedIn career section was supplied")
    for key in ("summary", "headline", "reference"):
        if key in doc and not isinstance(doc[key], str):
            raise ValueError(f"Invalid text in {key}")
    for _, (key, fields) in TABLES.items():
        if key not in doc or key == "profile":
            continue
        if not isinstance(doc[key], list):
            raise ValueError(f"Expected a list in {key}")
        allowed = set(fields.values())
        for row in doc[key]:
            if not isinstance(row, dict) or set(row) - allowed or any(not isinstance(v, str) for v in row.values()):
                raise ValueError(f"Invalid row in {key}")
            if key == "positions" and not all(row.get(k) for k in ("company", "title")):
                raise ValueError("A position needs a company and title")
        # Identical exported rows refer to one candidate. Preserve authored order.
        seen = set()
        deduped = []
        for row in doc[key]:
            fingerprint = json.dumps(row, ensure_ascii=False, sort_keys=True)
            if fingerprint not in seen:
                seen.add(fingerprint)
                deduped.append(row)
        doc[key] = deduped
    return doc


def employer(name):
    first = name.split(",")[0]
    return re.sub(r"\s+(inc|incorporated|ltd|limited)\.?$", "", clean_text(first))


def difference(observed, baseline):
    return {"status": "same" if clean_text(observed) == clean_text(baseline) else "review",
            "observed": observed, "baseline": baseline}


def compare_section(rows, baseline, name_field):
    items, matched = [], set()
    for index, row in enumerate(rows):
        name = clean_text(row.get(name_field, ""))
        candidates = [key for key, record in baseline.items() if clean_text(record[name_field]) == name]
        if len(candidates) > 1:
            # Repeated awards and credentials can share a title across different years.
            date_field = "date" if "date" in row else "start"
            year = normalize_date(row.get(date_field, ""))[:4]
            dated = [k for k in candidates if year and baseline[k].get(date_field, "").startswith(year)]
            if dated:
                candidates = dated
        item = {"sourceRow": index, "observed": row}
        if len(candidates) == 1:
            key = candidates[0]
            matched.add(key)
            fields = {}
            for field, observed in row.items():
                expected = baseline[key].get(field, "")
                if field in ("start", "end", "date"):
                    observed, expected = normalize_date(observed), normalize_date(expected)
                fields[field] = difference(observed, expected)
            item.update(status="matched", record=key, fields=fields)
        else:
            item.update(status="ambiguous" if candidates else "candidate", possibleRecords=candidates)
        items.append(item)
    return {"items": items, "baselineOnly": [k for k in baseline if k not in matched]}


def compare(doc, view):
    report = {"comparedSections": [key for key in doc if key != "reference"],
              "missingSections": [key for key in ("summary", "headline", "positions", "skills", "projects",
                                  "education", "awards", "certificates") if key not in doc]}
    for key, base in (("summary", "summary"), ("headline", "label")):
        if key in doc:
            report[key] = difference(doc[key], view["identity"][base])
    if "positions" in doc:
        items, matched = [], set()
        for index, row in enumerate(doc["positions"]):
            at_company = [(k, r) for k, r in view["roles"].items() if employer(row["company"]) == employer(r["name"])]
            candidates = [(k, r) for k, r in at_company if row.get("start")
                          and normalize_date(row["start"])[:7] == r["startDate"][:7]]
            if not candidates:
                candidates = [(k, r) for k, r in at_company if clean_text(row["title"]) == clean_text(r["position"])]
            item = {"sourceRow": index, "title": row["title"]}
            if len(candidates) == 1:
                key, role = candidates[0]
                matched.add(key)
                fields = {"title": difference(row["title"], role["position"])}
                if "start" in row:
                    fields["start"] = difference(normalize_date(row["start"]), role["startDate"])
                if "end" in row:
                    fields["end"] = difference(normalize_date(row["end"]), role.get("endDate", ""))
                if "employmentType" in row:
                    fields["employmentType"] = difference(row["employmentType"], role.get("employmentType", ""))
                if row.get("description"):
                    prose = "\n\n".join(claim_text(view, k, "linkedin") for k, c in view["claims"].items()
                                          if c["role"] == key)
                    fields["description"] = difference(row["description"], prose)
                item.update(status="matched", role=key, fields=fields)
            else:
                item.update(status="ambiguous" if candidates or at_company else "candidate",
                            possibleRoles=[k for k, _ in candidates or at_company])
            items.append(item)
        report["positions"] = items
        report["baselineOnlyPositions"] = [k for k in view["roles"] if k not in matched]
    baseline = {
        "skills": {kw: {"name": kw} for s in view["skills"].values() for kw in s["keywords"]},
        "projects": {k: {"name": s["name"], "description": claim_text(view, k, "linkedin")}
                     for k, s in view["claims"].items() if s["kind"] == "project"},
        "education": {k: {"institution": s["institution"], "degree": s["studyType"], "area": s["area"],
                      "start": s["startDate"], "end": s["endDate"]} for k, s in view["education"].items()},
        "awards": {k: {"name": s["title"], "date": s["date"]} for k, s in view["awards"].items()},
        "certificates": {k: {"name": s["name"], "issuer": s["issuer"], "start": s.get("date", ""),
                         "url": s.get("url", "")} for k, s in view["certificates"].items()},
    }
    for key, records in baseline.items():
        if key in doc:
            report[key] = compare_section(doc[key], records, "institution" if key == "education" else "name")
    return report


def import_linkedin(path, view, private=ROOT / "private"):
    doc = read_linkedin(path)
    digest = hashlib.sha256(json.dumps(doc, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    folder = private / "knowledge" / ("linkedin-" + digest[:16])
    write_json(folder / "snapshot.json", {"sha256Normalized": digest, "sourceType":
               "owner-paste" if Path(path).suffix.casefold() == ".json" else "official-export", "sections": doc})
    write_json(folder / "comparison.json", compare(doc, view))
    return folder


def import_resume(path, private=ROOT / "private"):
    path = Path(path)
    suffix = path.suffix.casefold()
    if suffix not in {".pdf", ".tex"}:
        raise ValueError("Use an original résumé PDF or LaTeX source")
    raw = path.read_bytes()
    if suffix == ".pdf":
        pages = [p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages]
    else:
        pages = [raw.decode("utf-8-sig")]
    if not any(p.strip() for p in pages):
        raise ValueError("No résumé text found; supply the editable original or a text-based PDF")
    digest = hashlib.sha256(raw).hexdigest()
    folder = private / "knowledge" / ("resume-" + digest[:16])
    folder.mkdir(parents=True, exist_ok=True)
    (folder / ("original" + suffix)).write_bytes(raw)
    write_json(folder / "snapshot.json", {"sourceType": "resume", "sha256": digest, "pages": pages})
    return folder
