import argparse
from pathlib import Path
import sys
from zipfile import BadZipFile

from pypdf.errors import PdfReadError

from .build import build
from .delivery import build_collection
from .imports import import_linkedin, import_resume
from .model import CAREER, ROOT, load_profiles, load_records, projection
from .render import linkedin
from .review import refresh_review


def parser():
    cli = argparse.ArgumentParser(description="Build and review career information locally")
    subs = cli.add_subparsers(dest="command", required=True)
    validate = subs.add_parser("validate", help="Check facts, policy, references and profiles")
    validate.add_argument("--private", action="store_true", help="Also validate private/records.json")
    generate = subs.add_parser("build", help="Refresh the four delivery PDFs, LinkedIn drafts and website data")
    for sub in (validate, generate):
        sub.add_argument("--data", type=Path, help="Use a separate data file for validation or a custom bundle")
        sub.add_argument("--allowlist", type=Path, help="Optional external policy for a custom bundle")
    generate.add_argument("--profile", help="Generate a separate targeted review bundle")
    generate.add_argument("--length", choices=("one-page", "full"))
    generate.add_argument("--template", choices=("ats", "reader"))
    generate.add_argument("--jd", type=Path, help="Local plain-text job description")
    generate.add_argument("--out", type=Path, help="Dedicated bundle directory under build/")
    generate.add_argument("--text-only", action="store_true", help="Skip the PDF toolchain")
    review = subs.add_parser("review", help="Review changed public wording across the four editions")
    mode = review.add_mutually_exclusive_group()
    mode.add_argument("--model", help="Use this Codex model and remember it locally after success")
    mode.add_argument("--prepare", action="store_true", help="Prepare the portable JSON request offline")
    mode.add_argument("--import-result", type=Path, help="Validate a response to the current request")
    subs.add_parser("prepare-tex", help="Generate inputs for the historical root LaTeX wrappers")
    subs.add_parser("linkedin", help="Print the approved LinkedIn draft without building a PDF")
    for name in ("import-linkedin", "import-resume"):
        subs.add_parser(name, help="Read a local source into the ignored private directory").add_argument("file", type=Path)
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "build":
            if any((args.profile, args.length, args.template, args.jd, args.out, args.data, args.allowlist)):
                jd = args.jd.read_text(encoding="utf-8-sig") if args.jd else ""
                print(build(args.profile or "general", args.length or "one-page", args.template or "ats",
                            jd, args.out, args.text_only, args.data or CAREER, args.allowlist))
            else:
                print(build_collection(text_only=args.text_only))
                print("Manual materials: manual/")
                if not args.text_only:
                    print("PDF checks passed: general, static, architect, director (one page each).")
        elif args.command == "review":
            path = refresh_review(model=args.model, response_path=args.import_result, prepare_only=args.prepare, retry=True)
            sys.stdout.buffer.write((str(path) + "\n").encode("utf-8"))
        elif args.command == "prepare-tex":
            print(build(out=ROOT / "build/root-latex", text_only=True))
        elif args.command == "validate":
            data, rules = load_records(args.data or CAREER, args.allowlist, ROOT / "private/records.json" if args.private else None)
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
