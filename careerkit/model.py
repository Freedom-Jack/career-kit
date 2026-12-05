"""Validate the authored records, apply publication permissions, then select claims."""

import calendar
from collections import Counter
import datetime as dt
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, Draft7Validator, FormatChecker

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parent
CAREER = ROOT / "career.json"
GROUPS = ("roles", "claims", "skills", "education", "awards", "certificates")
CHANNELS = ("resume", "linkedin", "website")
ID = re.compile(r"[a-z][a-z0-9-]*")
FIELD = re.compile(r"\{([a-z][a-z0-9_]*)\}")
ALIASES = (
    ("RAG", "retrieval augmented generation"),
    ("LLM", "LLMs", "large language model", "large language models"),
    ("PII", "personally identifiable information"),
    ("ML", "machine learning"),
    ("MCP", "model context protocol"),
    ("ETL", "extract transform load"),
)
QUALIFIERS = {
    "target": r"\b(?:target(?:s|ed|ing)?|aim(?:s|ed|ing)?|goal|project(?:s|ed)|expect(?:s|ed)|intended)\b",
    "estimate": r"\b(?:estimat(?:e|es|ed)|approx(?:\.|imately)?|about|roughly|projected)\b|[~≈]",
}


def check_rewrite(original, suggestion, metrics):
    """Reject easily detectable changes in evidence before an owner reviews the prose."""
    if Counter(FIELD.findall(suggestion)) != Counter(FIELD.findall(original)) or re.search(r"[{}]", FIELD.sub("", suggestion)):
        raise ValueError("Keep the original metric placeholders")
    numbers = r"\d+(?:[.,]\d+)*(?:%|\+)?"
    if set(re.findall(numbers, FIELD.sub("", suggestion))) - set(re.findall(numbers, FIELD.sub("", original))):
        raise ValueError("New numbers need a documented fact")
    for name in FIELD.findall(suggestion):
        kind = metrics[name]["kind"]
        if kind in QUALIFIERS:
            marker = "{" + name + "}"
            clause = next(c for c in re.split(r"[,;.!?]\s+|\b(?:but|whereas)\b", suggestion, flags=re.I)
                          if marker in c)
            before, _, after = clause.partition(marker)
            trailing = re.match(r"\s*[\[(]?\s*(?:" + QUALIFIERS[kind] + ")", after, re.I)
            if not re.search(QUALIFIERS[kind], before, re.I) and not trailing:
                raise ValueError(f"Keep the {kind} qualifier for {{{name}}}")
    if re.search(r"\bdirect reports?\b", suggestion, re.I) and not re.search(r"\bdirect reports?\b", original, re.I):
        raise ValueError("Direct reports require evidence in the source statement")


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8", newline="\n")


def check_schema(value, schema, validator=Draft202012Validator):
    error = next(validator(schema, format_checker=FormatChecker()).iter_errors(value), None)
    if error:
        # Do not echo an entire confidential record into a build log.
        raise ValueError(f"Schema violation at {error.json_path} ({error.validator})")


def check_date(value):
    parts = value.split("-")
    dt.date(*map(int, parts + ["1"] * (3 - len(parts))))


def check_url(url):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or re.search(r"[\s\\{}]", url)):
        raise ValueError("Profile and evidence links must be HTTPS URLs without credentials")


def load_records(data_path=CAREER, rules_path=None, private_path=None):
    data = read_json(data_path)
    schema = read_json(PACKAGE / "schemas/career.schema.json")
    check_schema(data, schema)
    if Path(data_path).resolve() == CAREER.resolve():
        if data["dataset"] != "real" or any(s["scope"] != "public" for s in data["sources"].values()):
            raise ValueError("The tracked career file must contain public real records only")
    if private_path:
        supplement = read_json(private_path)
        if set(supplement) - {"sources", *GROUPS}:
            raise ValueError("Unknown private supplement group")
        sources = supplement.get("sources", {})
        if any(s.get("scope") != "private" for s in sources.values()):
            raise ValueError("Every supplemental source must be private")
        for group, records in supplement.items():
            if records.keys() & data[group].keys():
                raise ValueError(f"Private supplement collides with canonical IDs in {group}")
            if group != "sources" and any(r.get("source") not in sources for r in records.values()):
                raise ValueError("Every supplemental record must reference a private source")
            data[group].update(records)
        check_schema(data, schema)
    embedded = data.get("allowlist", {})
    rules = read_json(rules_path) if rules_path else embedded
    ids = {"identity"}
    entries = [("identity", data["identity"])]
    for group in GROUPS:
        for key, record in data[group].items():
            if key in ids:
                raise ValueError(f"Record ID is used twice: {key}")
            ids.add(key)
            entries.append((key, record))
    for key, record in entries:
        if record["source"] not in data["sources"]:
            raise ValueError(f"Unknown source for {key}")
        for field in ("startDate", "endDate", "date"):
            if field in record:
                check_date(record[field])
        if "startDate" in record and "endDate" in record:
            width = min(len(record["startDate"]), len(record["endDate"]))
            if record["endDate"][:width] < record["startDate"][:width]:
                raise ValueError(f"End date precedes start date for {key}")
        for link in record.get("profiles", []) + record.get("links", []):
            check_url(link["url"])
        if "url" in record:
            check_url(record["url"])
    for key, claim in data["claims"].items():
        if claim["role"] not in data["roles"]:
            raise ValueError(f"Unknown role for {key}")
        metrics = set(claim.get("metrics", {}))
        if set(FIELD.findall(claim["statement"])) != metrics:
            raise ValueError(f"Metric placeholders and definitions disagree for {key}")
        for wording in [claim["statement"], *claim.get("wording", {}).values()]:
            if set(FIELD.findall(wording)) - metrics or re.search(r"[{}]", FIELD.sub("", wording)):
                raise ValueError(f"Invalid metric placeholder for {key}")
        for wording in claim.get("profileWording", {}).values():
            check_rewrite(claim.get("wording", {}).get("resume", claim["statement"]), wording, claim.get("metrics", {}))
    for key, award in data["awards"].items():
        if award["claim"] not in data["claims"]:
            raise ValueError(f"Unknown claim for {key}")
    if set(data["identity"].get("recognition", {}).get("awards", [])) - data["awards"].keys():
        raise ValueError("Recognition references an unknown award")
    if not isinstance(rules, dict) or (set(rules) | set(embedded)) - ids:
        raise ValueError("Allowlist contains unknown record IDs")
    for key, channels in rules.items():
        if (not isinstance(channels, list) or not all(c in CHANNELS for c in channels)
                or len(channels) != len(set(channels))):
            raise ValueError(f"Invalid allowlist channels for {key}")
    if rules_path and "allowlist" in data:
        rules = {k: [c for c in channels if c in embedded.get(k, [])] for k, channels in rules.items()}
    return data, rules


def load_profiles(path=PACKAGE / "views/profiles.json"):
    profiles = read_json(path)
    schema = {"type": "object", "minProperties": 1, "propertyNames": {"pattern": "^" + ID.pattern + "$"},
              "additionalProperties": {"type": "object", "required": ["priority", "perRole"],
                "additionalProperties": False,
                "properties": {"priority": {"type": "array", "uniqueItems": True,
                                           "items": {"type": "string", "minLength": 1}},
                               "perRole": {"type": "integer", "minimum": 1},
                               "headline": {"type": "string", "minLength": 1},
                               "experienceFirst": {"type": "boolean"}}}}
    check_schema(profiles, schema)
    return {name: dict(profile, id=name) for name, profile in profiles.items()}


def projection(data, rules, channel):
    def allowed(key, record):
        return (channel in rules.get(key, []) and record["state"] == "documented"
                and data["sources"][record["source"]]["scope"] == "public")

    if not allowed("identity", data["identity"]):
        raise ValueError(f"No approved identity for {channel}")
    result = {"identity": dict(data["identity"]), "asOf": data["asOf"]}
    for group in GROUPS:
        result[group] = {key: record for key, record in data[group].items() if allowed(key, record)}
    result["claims"] = {key: record for key, record in result["claims"].items()
                        if record["role"] in result["roles"]}
    result["awards"] = {key: record for key, record in result["awards"].items()
                        if record["claim"] in result["claims"]}
    recognition = result["identity"].pop("recognition", None)
    if recognition and all(key in result["awards"] for key in recognition["awards"]):
        names = [result["awards"][key]["title"] for key in recognition["awards"]]
        if len(set(names)) == 1:
            count = {1: "", 2: "Two-time ", 3: "Three-time "}.get(len(names), f"{len(names)}-time ")
            award_text = count + names[0]
        else:
            award_text = " and ".join(dict.fromkeys(names))
        result["identity"]["summary"] += f" {award_text} winner {recognition['context']}."
    result["roles"] = dict(sorted(result["roles"].items(),
                                  key=lambda item: item[1]["startDate"], reverse=True))
    return result


def topic_key(term):
    return re.sub(r"[\s\u2010-\u2014-]+", " ", term.casefold()).strip()


TOPIC_GROUP = {topic_key(term): group for group in ALIASES for term in group}


def matches(text, term):
    haystack = topic_key(text)
    variants = TOPIC_GROUP.get(topic_key(term), (term,))
    return any(re.search(r"(?<!\w)" + re.escape(topic_key(v)) + r"(?!\w)", haystack) for v in variants)


def select_claims(view, profile, length="full", jd=""):
    """Within each actual role, JD matches take priority, then profile topics, then authored order."""
    selected = {}
    decisions = []
    preference = [t.casefold() for t in profile["priority"]]
    for role_id in view["roles"]:
        candidates = []
        for key, item in view["claims"].items():
            if item["role"] != role_id:
                continue
            jd_hits = [t for t in item["topics"] if matches(jd, t)]
            topics = {t.casefold() for t in item["topics"]}
            profile_hits = [t for t in preference if t in topics]
            # Earlier priorities win ties between equally relevant records.
            rank = (len(jd_hits), len(profile_hits), tuple(t in topics for t in preference))
            candidates.append((rank, key, jd_hits, profile_hits))
        candidates.sort(key=lambda c: c[0], reverse=True)
        limit = len(candidates) if length == "full" else profile["perRole"]
        selected[role_id] = [c[1] for c in candidates[:limit]]
        for index, (_, key, jd_hits, profile_hits) in enumerate(candidates):
            decisions.append({"id": key, "selected": index < limit, "jdTopics": jd_hits,
                              "profileTopics": profile_hits})
    return selected, decisions


def wording_for(record, channel, profile=None):
    if channel == "resume" and profile in record.get("profileWording", {}):
        return record["profileWording"][profile]
    return record.get("wording", {}).get(channel, record["statement"])


def claim_text(view, key, channel, profile=None):
    record = view["claims"][key]
    wording = wording_for(record, channel, profile)
    body = FIELD.sub(lambda m: record["metrics"][m[1]]["display"], wording)
    awards = [f"{a['title']} {a['date'][:4]}" for a in view["awards"].values() if a["claim"] == key]
    return (", ".join(awards) + ": " if awards else "") + body


def month(value):
    if not value:
        return "Present"
    parts = value.split("-")
    if len(parts) == 1:
        return value
    return f"{calendar.month_abbr[int(parts[1])]} {parts[0]}"


def date_range(record):
    return month(record["startDate"]) + " – " + month(record.get("endDate"))


def position(role):
    return role["position"] + (f" ({role['employmentType']})" if role.get("employmentType") else "")


def check_json_resume(payload):
    check_schema(payload, read_json(PACKAGE / "schemas/upstream/jsonresume-v1.2.1.json"), Draft7Validator)
