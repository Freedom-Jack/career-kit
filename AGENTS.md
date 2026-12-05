# Career Repository

Keep the regular résumé PDF link prominent on the README. Put maintainer instructions in its collapsible section. Store public career facts and channel permissions in the root `career.json`.

## Update career data

- Check `git status`, sources, and record status first. Preserve existing changes, stable IDs, actual job titles, dates, and metric qualifiers such as targets and estimates.
- Import original PDFs, TeX, and LinkedIn exports or pasted content into the ignored `private/` directory. Keep the source for conflicts and pending facts. Use the website for layout and compatibility. Use temporary directories and `dataset: example` for test data. [Import workflow](careerkit/docs/migration.md#import-more-material)
- Edit `statement` or `metrics` for factual changes and grant explicit channel permissions in `allowlist` for new entries. Save approved edition-specific wording in `profileWording`. The regular and static PDFs share `general`. `architect` emphasizes hands-on design and implementation, and `director` generates the Engineering Leadership edition. [Content selection](careerkit/docs/architecture.md#content-selection)

## Build and review

Run these commands from the repository root using the Python virtual environment. [Setup](careerkit/docs/migration.md#setup)

```sh
python career.py validate
python -m unittest discover -s careerkit/tests -v
python career.py build
```

- Check the four PDFs for page count, extractable text, reading order, and links. Visually inspect each PDF after template changes. Use `validate --private` when `private/records.json` exists. Verify changes to website fields against the site's own schema and consumer. [Verification commands](careerkit/docs/verification.md#verification-commands)
- With a model configured, the build reviews changed public copy in one batch. To use your current AI session, run `python career.py review --prepare`, use the changes in `build/ats/request.json`, and return up to three suggestions using the response schema. Import the reply with `review --import-result`. Apply wording only after the owner approves the specific suggestion. [Review workflow](careerkit/docs/migration.md#resume-review) · [Response schema](careerkit/schemas/review-response.schema.json)

## Publish

Follow the owner's authorization for source pushes, website changes, and LinkedIn updates. Source branches ignore `manual/`, `build/`, `private/`, and the generated root PDF. Manual publication from `main` updates the regular PDF and `website/resume.json` on `resume-pdf`. [Publishing workflow](careerkit/docs/migration.md#publishing-on-github)

## Git attribution

Omit automatic AI co-author trailers, attribution footers, and session links from commit messages and pull request titles or descriptions. Preserve existing authorship and human co-author credits.
