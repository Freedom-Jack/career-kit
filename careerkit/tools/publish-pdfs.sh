#!/usr/bin/env bash
# Run in a disposable checkout after the manual publication gate.
set -euo pipefail
: "${GITHUB_SHA:?Missing reviewed source commit}" "${RUNNER_TEMP:?Missing workflow artifact directory}"
artifacts="$RUNNER_TEMP/reviewed-career"
test -s "$artifacts/QijinXu_Resume.pdf"
test -s "$artifacts/website/resume.json"
ref=refs/heads/resume-pdf
branch=$(git ls-remote --heads origin "$ref")
if [[ -n "$branch" ]]; then
  git fetch --depth=1 origin "$ref"
  git switch --detach FETCH_HEAD
else
  git switch --orphan resume-pdf
fi

mkdir -p website
cp "$artifacts/QijinXu_Resume.pdf" QijinXu_Resume.pdf
cp "$artifacts/website/resume.json" website/resume.json
# The previous version also published the static PDF on this dedicated branch.
git rm -q --ignore-unmatch -- QijinXu_Resume_Static.pdf
git add --force -- QijinXu_Resume.pdf website/resume.json
if [[ "$(git ls-files)" != $'QijinXu_Resume.pdf\nwebsite/resume.json' ]]; then
  echo "Unexpected file on the publication branch. Review its contents before publishing."
  exit 1
fi
main=$(git ls-remote --heads origin refs/heads/main)
if [[ "${main%%[[:space:]]*}" != "$GITHUB_SHA" ]]; then
  echo "main changed since review. Run the workflow again on the reviewed revision."
  exit 1
fi
if git diff --cached --quiet; then exit 0; fi

git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
git commit -m "Update the regular résumé and website feed"
git push origin "HEAD:$ref"
