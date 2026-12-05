"""Render only selected records. Incoming evidence and review metadata stay outside these files."""

from itertools import groupby
from urllib.parse import quote

from .model import PACKAGE, check_json_resume, claim_text, date_range, position, write_json

TEX = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&",
       "#": r"\#", "_": r"\_", "%": r"\%", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
       "<": r"\textless{}", ">": r"\textgreater{}", "–": "--", "—": "---", "’": "'", "‘": r"\textquoteleft{}",
       "“": r"\textquotedblleft{}", "”": r"\textquotedblright{}", "‑": "-", "≤": r"\ensuremath{\leq}", "≥": r"\ensuremath{\geq}",
       "≈": r"\ensuremath{\approx}", "×": r"\ensuremath{\times}", "−": r"\ensuremath{-}"}


def tex(text):
    return "".join(TEX.get(c, c) for c in text)


def url_arg(url):
    value = quote(url, safe=":/@?=+,-._~!%&#")
    return value.replace("%", r"\%").replace("#", r"\#").replace("&", r"\&")


def linked(url, label):
    return r"\resumelink{" + url_arg(url) + "}{" + tex(label) + "}"


def latex(view, selected, layout, length, profile):
    person = view["identity"]
    contacts = " • ".join(linked(p["url"], p["label"]) for p in person["profiles"])
    body = [r"\vspace*{-1.2\baselineskip}", r"\begin{center}",
            r"{\LARGE \textbf{" + tex(person["name"]) + r"}}\\"]
    if profile.get("headline"):
        body.append(r"{\small\textbf{" + tex(profile["headline"]) + r"}}\\")
    body.extend([r"\vspace{3pt}", linked("mailto:" + person["email"], person["email"]) + r" \\", contacts,
                 r"\end{center}", r"\vspace{-10pt}", r"\section{Summary}", tex(person["summary"])])
    skill_block = []
    if view["skills"]:
        skill_block.extend([r"\section{Technical Skills}", r"\vspace{2pt}"])
        groups = [r"\textbf{" + tex(s["name"]) + ":} " + tex(", ".join(s["keywords"]))
                  for s in view["skills"].values()]
        skill_block.append((" " + r"\\" + "\n").join(groups))
    expanded = layout == "reader" and length == "full"
    experience_first = expanded or profile.get("experienceFirst", False)
    if not experience_first:
        body.extend(skill_block)
    roles = [(key, r) for key, r in view["roles"].items() if selected[key]]
    if roles:
        body.append(r"\section{Experience}")
    for employer, jobs in groupby(roles, key=lambda row: row[1]["name"]):
        for index, (key, job) in enumerate(jobs):
            profile_id = profile.get("id", "general")
            short_role = expanded and sum(len(claim_text(view, c, "resume", profile_id)) for c in selected[key]) <= 650
            if short_role:
                body.append(r"\par\noindent\begin{minipage}{\linewidth}\raggedright")
            if index == 0 or expanded:
                body.append(r"\resumeCompany{" + tex(employer) + "}{}")
            title = tex(job["position"])
            if job.get("employmentType"):
                title += r" \textnormal{(" + tex(job["employmentType"]) + ")}"
            body.append(r"\begin{resumeRole}{" + title + "}{" + tex(date_range(job)) + "}")
            for claim_id in selected[key]:
                line = r"\item " + tex(claim_text(view, claim_id, "resume", profile_id))
                links = view["claims"][claim_id].get("links", [])
                if links:
                    tags = [r"\linktag{" + tex(link["label"]) + "}{" + url_arg(link["url"]) + "}"
                            for link in links]
                    line += r"\resourcelinks{" + ", ".join(tags) + "}"
                body.append(line)
            body.append(r"\end{resumeRole}")
            if short_role:
                body.append(r"\end{minipage}\par")
    if experience_first:
        body.extend(skill_block)
    if view["education"]:
        body.append(r"\section{Education}")
    for edu in view["education"].values():
        degree = f"{edu['studyType']} in {edu['area']}"
        body.append(r"\resumeSubheading{" + tex(edu["institution"]) + "}{}{" + tex(degree) +
                    "}{" + tex(date_range(edu)) + "}")
        details = (["GPA: " + edu["score"]] if edu.get("score") else []) + edu.get("honors", [])
        if details:
            body.extend([r"\vspace{2pt}", tex("; ".join(details))])
    if view["certificates"]:
        body.extend([r"\section{Certifications}",
                     tex(", ".join(c["name"] for c in view["certificates"].values()))])
    template = (PACKAGE / "templates/ats.tex").read_text(encoding="utf-8")
    layout_tex = (PACKAGE / "templates/reader-layout.tex").read_text(encoding="utf-8") if layout == "reader" else ""
    if expanded:
        layout_tex = "\\def\\ResumeExpanded{}\n" + layout_tex
    return template.replace("%%LAYOUT%%", layout_tex).replace("%%CONTENT%%", "\n".join(body))


def website(view):
    """First build portable JSON Resume, then adapt it to the existing strict site contract."""
    p = view["identity"]
    if not {"GitHub", "LinkedIn"}.issubset(profile["network"] for profile in p["profiles"]):
        raise ValueError("The existing website requires an approved GitHub profile and LinkedIn profile")
    basics = {"name": p["name"], "label": p["label"], "email": p["email"], "summary": p["summary"],
              "profiles": [{k: item[k] for k in ("network", "username", "url")} for item in p["profiles"]]}
    work = []
    gaps = []
    for key, role in view["roles"].items():
        bullets = [claim_text(view, i, "website") for i, c in view["claims"].items() if c["role"] == key]
        if not bullets:
            gaps.append({"id": key, "reason": "Website requires at least one approved highlight"})
            continue
        entry = {"name": role["name"], "position": position(role), "startDate": role["startDate"],
                 "highlights": bullets}
        if role.get("endDate"):
            entry["endDate"] = role["endDate"]
        work.append(entry)
    if not work:
        raise ValueError("Website requires one approved role with a highlight")
    site_education = []
    standard_education = []
    for e in view["education"].values():
        entry = {k: e[k] for k in ("institution", "area", "studyType", "startDate", "endDate", "score") if k in e}
        standard_education.append(entry)
        site_education.append(dict(entry, degree=f"{e['studyType']} in {e['area']}", honors=e.get("honors", [])))
    certs, site_certs = [], []
    for key, c in view["certificates"].items():
        entry = {k: c[k] for k in ("name", "issuer", "date", "url") if k in c}
        certs.append(entry)
        if c.get("date"):
            site_certs.append(entry)
        else:
            gaps.append({"id": key, "reason": "No documented issue date; existing site requires date"})
    awards = [{k: a[k] for k in ("title", "date", "awarder")} for a in view["awards"].values()]
    skills = [{"name": s["name"], "keywords": s["keywords"]} for s in view["skills"].values()]
    common = {"basics": basics, "work": work, "awards": awards, "skills": skills,
              "meta": {"version": "1.0.0", "lastModified": view["asOf"]}}
    projects = [{"name": c["name"], "description": claim_text(view, key, "website")}
                for key, c in view["claims"].items() if c["kind"] == "project"]
    standard = dict(common, education=standard_education, certificates=certs, projects=projects)
    check_json_resume(standard)
    site = dict(common, education=site_education, certificates=site_certs)
    return site, standard, gaps


def linkedin(view):
    p = view["identity"]
    lines = ["# LinkedIn draft", "", "## Headline", "", p["label"], "", "## About", "", p["summary"],
             "", "## Experience", ""]
    for role_id, role in view["roles"].items():
        lines.extend([f"### {position(role)}", "", f"{role['name']} | {date_range(role)}", ""])
        for key, claim in view["claims"].items():
            if claim["role"] == role_id:
                lines.append("- " + claim_text(view, key, "linkedin"))
        lines.append("")
    projects = [(key, c) for key, c in view["claims"].items() if c["kind"] == "project"]
    if projects:
        lines.extend(["## Projects", ""])
        for key, claim in projects:
            lines.extend(["### " + claim["name"], "", claim_text(view, key, "linkedin"), ""])
    if view["skills"]:
        lines.extend(["## Skills", "", ", ".join(dict.fromkeys(
            word for group in view["skills"].values() for word in group["keywords"])), ""])
    for title, rows in [
        ("Education", [f"{e['studyType']} in {e['area']} | {e['institution']} | {date_range(e)}"
                       for e in view["education"].values()]),
        ("Licenses and certifications", [c["name"] for c in view["certificates"].values()]),
        ("Honors and awards", [f"{a['title']} ({a['date']})" for a in view["awards"].values()]),
    ]:
        if rows:
            lines.extend(["## " + title, "", *("- " + item for item in rows), ""])
    return "\n".join(lines).rstrip() + "\n"


def write_resume(folder, resume, selected, layout, length, profile, *, include_static):
    (folder / "resume.tex").write_text(latex(resume, selected, layout, length, profile),
                                       encoding="utf-8", newline="\n")
    if include_static:
        (folder / "resume-static.tex").write_text("\\def\\ResumeStatic{}\n\\input{resume.tex}\n",
                                                 encoding="utf-8", newline="\n")


def write_website(folder, web):
    site, standard, gaps = website(web)
    write_json(folder / "content/resume.json", site)
    write_json(folder / "resume.json", standard)
    return gaps
