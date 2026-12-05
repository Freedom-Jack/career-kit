# Career repository verification

On December 4, 2026, the build and incremental review passed 22 automated tests. GitHub Actions on Ubuntu 24.04 and Python 3.12 verified a clean checkout and built all four PDFs. The source push ran verification. Publication uses a manual workflow. [Verified commit](https://github.com/Freedom-Jack/career-kit/commit/89d14c97ba48a58ff9d6ecca4d65ce01a15c0146) · [CI run](https://github.com/Freedom-Jack/career-kit/actions/runs/47470057395) · [Latest runs](https://github.com/Freedom-Jack/career-kit/actions/workflows/build-latex-pdf.yml)

## Four PDFs

The checks covered the name, email, roles, dates, and section order. The two targeted editions also had their profile headings checked. All four were rendered with Poppler and inspected for the heading, bullets, and certificates.

| Edition | Pages | Text fields checked | Embedded links |
| --- | ---: | ---: | ---: |
| Regular | 1 | 19 | 6 |
| Static | 1 | 19 | 0 |
| Architect | 1 | 20 | 6 |
| Engineering Leadership | 1 | 20 | 6 |

The regular and static editions matched their pre-migration baselines at 499 and 497 ordered text tokens. Their SHA-256 values were `1c5eee84c481677aeba609f90b39c78131c12cc255ba74cbb0190aa9bb730f3e` and `169e9b066b1bf5e96d580a7754428cf674d51580ce9543bd00cf4cfb93768567`. Matching raw file hashes needs matching TeX, fonts, and packages.

## Feature verification

| Scenario | Result |
| --- | --- |
| Edit one fact | Changing a metric in an isolated example updated the regular and static PDFs, LinkedIn draft, and both JSON exports. Real career data retained the same bytes. |
| Selection and wording | Architect prioritizes migration and evaluation. Engineering Leadership shows cross-team delivery and puts Experience ahead of Technical Skills. An Architect wording override was isolated to that edition. RAG and its full term found the same two claims. Tests exercised five profiles, job description ranking, and one-page and full layouts. |
| Reading order and overflow | Invalid emails, dates, title order, and headings embedded in prose failed validation. An actual TeX overflow reported the edition, extra lines, and a bullet to shorten. The previous PDF was retained. |
| AI review and usage | A live `gpt-6.1-terra` run reviewed 24 public entries and returned one suggestion each for Architect and Engineering Leadership. The input omitted email, URLs, and private data. An unchanged build made zero model calls and reproduced eight file hashes. |
| Review validation | Tests covered changes shared by several editions or specific to one edition, invalid and stale replies, retries, and revoked permissions. The validation caught changed numbers, missing placeholders and qualifiers, unsupported direct reports, and duplicate awards. The owner reviews claims and wording for meaning. |
| LinkedIn and privacy | Source text and differences stayed local. A synthetic ZIP exercised CSV imports, BOM, nested files, duplicate entries, and omitted sections. Tests checked private, pending, conflicting, and unauthorized records, plus claims from hidden roles. Checks covered PDF text, links, metadata, website data, and Git paths. |
| Website | An isolated checkout of `7448aaa` ran the sync and website's `publicResume()` using its Zod schema. It accepted four roles, one education entry, and four skill groups. Invalid input preserved the old file and stopped the build. The portable JSON retained the two undated certificates. [Website consumer](https://github.com/Freedom-Jack/my-website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/resume.ts) |
| Build and publication | A clean source checkout regenerated four PDFs, the LinkedIn draft, both JSON exports, and the selection report. The legacy LaTeX command compiled, and a failed file replacement rolled back. A temporary bare Git repository tested first publish, unchanged output, removal of the old static PDF, stale source rejection, and JSON-only changes. actionlint 1.7.12 passed. |

The PDF checks measure extraction and order. Employer screening and application outcomes require their own evidence.

## Verification commands

Use the project's Python environment from the repository root. Full coverage requires Git, Bash, pdfLaTeX, and latexmk. [Setup](migration.md#setup)

```sh
python career.py validate
python -m unittest discover -s careerkit/tests -v
python career.py build
```

See `pdfChecks` in `build/review.json` for output counts. Run `python career.py validate --private` when the local supplement exists. On Windows, Git Bash needs permission to create MSYS process objects for the publication test.

The website check reads the compatible website checkout and supplies the generated JSON in memory. Install the website's dependencies before running it.

```sh
node careerkit/tools/check-site.mjs /path/to/My-Website build/website/content/resume.json
```

Local verification used Windows, Python 3.14.7, TeX Live 2026 with pdfTeX 1.40.29, latexmk 4.90, and Node 22.17.0. The locked dependencies passed `pip check`. The website contract check used Zod 4.6.7 and esbuild 0.28.2.
