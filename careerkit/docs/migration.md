# Career repository maintenance guide

## Setup

Run commands from the repository root. PDF generation requires Python 3.12 or later, latexmk, pdfLaTeX, and Latin Modern fonts. Windows users can install TeX Live. The build workflow lists the Ubuntu packages. [TeX Live installation manual](https://tug.org/texlive/doc/texlive-en/texlive-en.pdf#page=10) · [Ubuntu build workflow](../../.github/workflows/build-latex-pdf.yml)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r careerkit/requirements.txt
.\.venv\Scripts\python.exe career.py build
```

On macOS or Linux, run `python3 -m venv .venv`, `source .venv/bin/activate`, and `python -m pip install -r careerkit/requirements.txt`. The remaining examples use the virtual environment's `python`. On Windows, use the full interpreter path above.

## Daily workflow

1. Update the relevant record, source, and `asOf` in `career.json`. For example, `claims.migration-agent.metrics.effort` stores the target referenced by `{effort}`. Retain qualifiers such as “target” and “about.” For new records, grant channel permissions explicitly in `allowlist`. [Career data](../../career.json)
2. Run `python career.py build` to validate the data, generate four PDFs, and check page count, reading order, and links. If a résumé spills onto a second page, the message identifies the edition, extracted overflow lines, and a bullet to consider shortening. The last successful PDFs remain available.
3. Inspect the affected outputs. If you use AI review, read its suggestions and save approved wording to the source before rebuilding. Commit the source changes you have reviewed.

| Use | Local output |
| --- | --- |
| Regular résumé for visitors and the website | `QijinXu_Resume.pdf` |
| Static résumé with shared copy and zero embedded links | `manual/QijinXu_Resume_Static.pdf` |
| Hands-on architecture and production implementation | `manual/QijinXu_Resume_Architect.pdf` |
| Cross-functional decisions, delivery, and business outcomes | `manual/QijinXu_Resume_Engineering_Leadership.pdf` |
| LinkedIn | Copy from `manual/LinkedIn/draft.md`. Open local import comparisons from `manual/LinkedIn/review.md`. |
| AI wording suggestions | `manual/resume-review.md` |
| Website and other tools | `build/website/content/resume.json` for the current site. `build/website/resume.json` for portable JSON Resume. |

`build/review.json` records selected entries, website data gaps, and PDF checks. Use `python career.py build --text-only` to refresh text and JSON without compiling or checking PDFs.

## Resume review

To enable automatic review, choose a model on a machine signed in to the Codex CLI. The following Terra model was verified in this repository. The model choice and cache live in `build/ats/state.json`. [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive/)

```sh
python career.py review --model gpt-6.1-terra
```

Continue using the daily build command. It batches changed public wording and its supporting facts into one request, with shared copy for the regular and static PDFs. Identical inputs add zero model calls. An `asOf` change alone reuses the review. Changes to review instructions or the response format recalculate pending entries. The report holds up to three suggestions. GitHub Actions checks formats and data. Model review runs locally.

If a model call fails, the PDFs can still build and the request stays pending. Automatic builds skip another attempt for that same request. Use `python career.py review` to retry with a configured model. If the initial setup fails, retry the command with `--model`.

**Use an existing AI conversation.** Run `python career.py review --prepare` and give the assistant the changes in `build/ats/request.json` and the response schema. Save the reply locally and run `python career.py review --import-result build/ats/answer.json`. Replies must include the current `requestId` and can contain zero suggestions. Stale replies are rejected. [Response schema](../schemas/review-response.schema.json)

**Accept a suggestion.** In `manual/resume-review.md`, check the original, proposed wording, reason, and source. Copy the wording that retains the metric placeholders. Save it on the relevant claim under `profileWording.architect`, `profileWording.director`, or `profileWording.general`. The last key serves both the regular and static editions. The summary uses `identity.summary` and the generator appends award recognition. Keep actual titles and management scope aligned with the evidence.

To track application outcomes, record the edition, role type, applications, dates, and first-round interviews locally in `private/`.

## Publishing on GitHub

Use the stable regular résumé address for visitors and for the personal website. [Public PDF](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume.pdf)

| Action | Result |
| --- | --- |
| Push to `main` or `codex/**`, or open a pull request | GitHub validates the source, runs tests, and checks the four PDFs. |
| Manually run the workflow from `main` with `publish` enabled | After validation, the workflow updates the regular PDF and website JSON on `resume-pdf`. |
| Upload a targeted résumé or update LinkedIn | Use the appropriate PDF or draft in `manual/` directly on the target platform. |

Confirm the latest commit on remote `main` is the revision you reviewed. Open **Actions → Build career résumé → Run workflow**, select `main`, and enable `publish`, which defaults to off. If `main` advances during verification, review the new revision and run again. The first publication with the new workflow removes the legacy static PDF from the publication branch. [Workflow](../../.github/workflows/build-latex-pdf.yml) · [Publishing script](../tools/publish-pdfs.sh)

Local PDF generation creates no source commits. Sync first when the remote source branch contains commits you lack. Publication uses the dedicated branch and a stable URL.

## Website data

The website reads `content/resume.json` from its own checkout. This repository's `build/website/content/resume.json` matches that input. Once the feed is published, the website can fetch it at build time. [Feed address](https://raw.githubusercontent.com/Freedom-Jack/career-kit/resume-pdf/website/resume.json) · [Verified website consumer](https://github.com/Freedom-Jack/my-website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/resume.ts)

1. With the owner's approval, copy the sync script to `tools/sync-site.mjs` in the website's Node 24 project. [Sync script](../tools/sync-site.mjs)
2. Add `"prebuild": "node tools/sync-site.mjs"` to the website's package scripts, or add the command to its existing prebuild step. The website validates downloaded data with its Zod schema before replacing the input. A download or validation failure preserves the old input and stops the build.

Set `CAREER_RESUME_URL` to use a local test fixture. See the independent website contract check. [Verification commands](verification.md#verification-commands)

## Imported sources

| Source | Use and retention |
| --- | --- |
| Original PDF and corresponding TeX | Extracted four roles and ten claims, retaining reported metrics, awards, education, and certificates. Public records cite a fixed Git version. The original PDF and extracted pages stay local. [Migration source](https://github.com/Freedom-Jack/career-kit/blob/41d5c03391ebf36e0d5f962ac494a844694f3054/resume_ats.tex) |
| Version before experience was shortened | Preserved longer project wording in local originals and Git history. [Earlier version](https://github.com/Freedom-Jack/career-kit/blob/ee165a8/resume_ats.tex) |
| Owner-provided LinkedIn content | Matched roles by employer and starting month. Snapshots, comparisons, and notes are in local `private/knowledge/`. Pending candidate facts are in `private/records.json`. |
| Personal website résumé and schema | Verified sections, date formats, fields, and the input path. [Résumé page](https://qijinxu.com/resume/) |

## Import more material

Substitute your own files. For LinkedIn, choose the command that matches your input. The ZIP path can also point to an extracted directory.

```sh
python career.py import-resume private/inbox/previous-resume.pdf
python career.py import-linkedin private/inbox/linkedin-paste.json
python career.py import-linkedin private/inbox/Basic_LinkedInDataExport.zip
```

- Pasted content uses a JSON object with available fields such as `summary`, `headline`, and `positions`. Positions need `company` and `title`. Optional fields include `start`, `end`, `employmentType`, `location`, and `description`. Omit unavailable sections. An empty end date can represent an ongoing role.
- English CSV imports support Profile, Positions, Skills, Projects, Education, Honors, and Certifications, including UTF-8 BOM and nested directories. For an unsupported export language or format, use the pasted JSON format.
- Imports archive PDFs or TeX by file hash and LinkedIn by normalized content hash. They deduplicate identical rows. Re-importing the same LinkedIn snapshot recalculates `comparison.json`. Hashes and `sourceRow` help trace evidence.
- Role comparison uses employer and start month first, then looks for the same employer and title. It reports ambiguous matches, differences, missing sections, and new items. Other categories match by name, with award year used to distinguish repeated awards. The owner reviews differences in meaning.
- Add supplemental facts to `private/records.json` with `scope: private` sources. Use unique IDs and reference existing public roles where appropriate. Use `pending` for unconfirmed facts and `conflict` for contradictory accounts. Mark estimates and targets as `estimate` and `target`. Run `python career.py validate --private` when the file exists.
- After approval, copy the public fact, wording, and source into `career.json` and grant the appropriate channels. Keep original evidence local. A superseded private candidate can be marked `retired` and linked in local notes to the new public ID. Private backups are the owner's responsibility. Git ignore rules control tracking.

## Advanced selection

Use an isolated build for a specific job description. This example uses the checked-in test fixture. Substitute your own local job description for a real application.

```sh
python career.py build --profile architect --jd careerkit/tests/fixtures/example-jd.txt
```

Outputs appear in `build/career/`. Profiles include `general`, `architect`, `director`, `staff`, and `principal`. The `director` ID selects the engineering leadership direction. Custom builds also support `--length full` and `--template reader`. Profiles and job descriptions order and select approved material while preserving actual job titles. [Profile configuration](../views/profiles.json)

The legacy `latexmk -pdf resume_ats.tex resume_ats_static.tex` entry point still works from the repository root. It writes to `build/latexmk/`.
