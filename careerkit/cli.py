import argparse
from pathlib import Path
import sys
from zipfile import BadZipFile

from pypdf.errors import PdfReadError

from .build import build
from .imports import import_linkedin, import_resume
from .model import ROOT, load_profiles, load_records, projection
from .render import linkedin


def parser():
    cli = argparse.ArgumentParser(description="Build and review career information locally")
    subs = cli.add_subparsers(dest="command", required=True)
    validate = subs.add_parser("validate", help="Check facts, policy, references and profiles")
    validate.add_argument("--private", action="store_true", help="Also validate private/records.json")
    generate = subs.add_parser("build", help="Generate a local review bundle")
    for sub in (validate, generate):
        sub.add_argument("--data", type=Path, default=ROOT / "data/career.json")
        sub.add_argument("--allowlist", type=Path, default=ROOT / "views/allowlist.json")
    generate.add_argument("--profile", default="general")
    generate.add_argument("--length", choices=("one-page", "full"), default="one-page")
    generate.add_argument("--template", choices=("ats", "reader"), default="ats")
    generate.add_argument("--jd", type=Path, help="Local plain-text job description")
    generate.add_argument("--out", type=Path, help="Dedicated bundle directory under build/")
    generate.add_argument("--text-only", action="store_true", help="Skip the PDF toolchain")
    subs.add_parser("prepare-tex", help="Generate inputs for the historical root LaTeX wrappers")
    subs.add_parser("linkedin", help="Print the approved LinkedIn draft without building a PDF")
    for name in ("import-linkedin", "import-resume"):
        subs.add_parser(name, help="Read a local source into the ignored private directory").add_argument("file", type=Path)
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "build":
            jd = args.jd.read_text(encoding="utf-8-sig") if args.jd else ""
            print(build(args.profile, args.length, args.template, jd, args.out, args.text_only,
                        args.data, args.allowlist))
        elif args.command == "prepare-tex":
            print(build(out=ROOT / "build/root-latex", text_only=True))
        elif args.command == "validate":
            data, rules = load_records(args.data, args.allowlist, ROOT / "private/records.json" if args.private else None)
            for channel in ("resume", "linkedin", "website"):
                projection(data, rules, channel)
            print(f"Validated {len(data['roles'])} roles, {len(data['claims'])} claims and {len(load_profiles())} profiles.")
        elif args.command == "import-resume":
            print(import_resume(args.file))
        else:
            view = projection(*load_records(), "linkedin")
            if args.command == "import-linkedin":
                print(import_linkedin(args.file, view))
            else:
                sys.stdout.buffer.write(linkedin(view).encode("utf-8"))
    except (OSError, ValueError, BadZipFile, PdfReadError) as error:
        print(f"career-kit: {error}", file=sys.stderr)
        return 1
    return 0
