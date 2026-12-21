#!/usr/bin/env bash
# Copy staging's /data to main through a data-only PR that merges itself once CI is green.
# Runs on a checkout of main with full history.   (env: GH_TOKEN)
set -euo pipefail
git fetch -q origin staging
if git diff --quiet origin/main origin/staging -- data; then echo "promote: data already equal"; exit 0; fi
stamp=$(date -u +%Y-%m-%d-%H%M)
branch="data/promote-$stamp"
git switch -c "$branch" origin/main
git rm -r -q --ignore-unmatch data
git checkout origin/staging -- data
git add data
git commit -q -m "Promote data from staging ($stamp)"
git push -q origin "$branch"
url=$(gh pr create --base main --head "$branch" --title "Promote data $stamp" \
  --body "Copies /data from staging after its deploy and live check passed. Data-only (checked by data-only).

🤖 Opened by the IndiCharts data robot.")
gh pr merge "$url" --auto --merge
echo "promote: $url"
