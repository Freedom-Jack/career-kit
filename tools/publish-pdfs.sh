#!/usr/bin/env bash
# Run in a disposable checkout after the manual publication gate.
set -euo pipefail
: "${GITHUB_SHA:?Missing reviewed source commit}" "${RUNNER_TEMP:?Missing workflow artifact directory}"
test -s "$RUNNER_TEMP/reviewed-pdfs/resume.pdf"
test -s "$RUNNER_TEMP/reviewed-pdfs/resume-static.pdf"
ref=refs/heads/resume-pdf
branch=$(git ls-remote --heads origin "$ref")
if [[ -n "$branch" ]]; then
  git fetch --depth=1 origin "$ref"
  git switch --detach FETCH_HEAD
else
  git switch --orphan resume-pdf
fi

cp "$RUNNER_TEMP/reviewed-pdfs/resume.pdf" QijinXu_Resume.pdf
cp "$RUNNER_TEMP/reviewed-pdfs/resume-static.pdf" QijinXu_Resume_Static.pdf
git add --force -- QijinXu_Resume.pdf QijinXu_Resume_Static.pdf
main=$(git ls-remote --heads origin refs/heads/main)
if [[ "${main%%[[:space:]]*}" != "$GITHUB_SHA" ]]; then
  echo "main changed since review. Run the workflow again on the reviewed revision."
  exit 1
fi
if git diff --cached --quiet; then exit 0; fi

git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
git commit -m "Update reviewed résumé PDFs"
git push origin "HEAD:$ref"
