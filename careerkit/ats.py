"""Read the rendered résumé in the order a text-based parser receives it."""

import re
import unicodedata

from .model import claim_text, date_range, position

HEADINGS = ("Summary", "Technical Skills", "Experience", "Education", "Certifications")


class PageOverflow(ValueError):
    """The named one-page edition needs a shorter selection or wording."""

    def __init__(self, edition, pages, extra_lines, candidate, tip):
        super().__init__(f"{edition}: expected 1 page, found {pages} ({extra_lines} overflow text lines). {tip}")
        self.issue = {"profile": edition.split()[0] if candidate else "shared",
                      "id": "claims." + candidate if candidate else "identity.summary",
                      "pages": pages, "overflowLines": extra_lines}

def expected_fields(view, selected, profile, expanded):
    fields = [("name", view["identity"]["name"])]
    if profile.get("headline"):
        fields.append(("headline", profile["headline"]))
    fields.extend([("email", view["identity"]["email"]), ("section", "Summary")])
    skills = [("section", "Technical Skills")] if view["skills"] else []
    experience_first = expanded or profile.get("experienceFirst")
    if not experience_first:
        fields.extend(skills)
    roles = [role for key, role in view["roles"].items() if selected[key]]
    if roles:
        fields.append(("section", "Experience"))
    previous = None
    for role in roles:
        if expanded or role["name"] != previous:
            fields.append(("employer", role["name"]))
        fields.extend([("job title", position(role)), ("employment dates", date_range(role))])
        previous = role["name"]
    if experience_first:
        fields.extend(skills)
    if view["education"]:
        fields.append(("section", "Education"))
        for entry in view["education"].values():
            fields.extend([("school", entry["institution"]), ("education dates", date_range(entry))])
    if view["certificates"]:
        fields.append(("section", "Certifications"))
    return fields


def compact(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = text.translate(str.maketrans({"’": "'", "‘": "'", "–": "-", "—": "-", "‑": "-", "\u00ad": ""}))
    return re.sub(r"\s+", " ", text).strip()


def check_reading_order(text, fields, label):
    # Mark only standalone headings so a word in a summary cannot impersonate a missing section.
    headings = {heading.casefold() for heading in HEADINGS}
    lines = [("§" + line.strip() + "§") if line.strip().casefold() in headings else line
             for line in text.splitlines()]
    extracted = compact("\n".join(lines))
    cursor = 0
    for kind, value in fields:
        expected = compact("§" + value + "§" if kind == "section" else value)
        suffix = r"(?![\w.@-])" if kind == "email" else r"(?!\w)"
        match = re.search(r"(?<!\w)" + re.escape(expected) + suffix, extracted[cursor:])
        if match is None:
            raise ValueError(f"{label}: extraction missed or reordered {kind} ({value})")
        cursor += match.end()


def compression_tip(view, selected, profile):
    candidates = [(len(claim_text(view, key, "resume", profile)), key)
                  for ids in selected.values() for key in ids]
    if not candidates:
        return None, "Review the summary length."
    key = max(candidates)[1]
    return key, (f"Start with the longest selected experience bullet: {view['claims'][key]['name']} "
                 f"(claims.{key}). Keep the metric qualifiers and rebuild.")
