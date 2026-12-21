#!/usr/bin/env bash
# Copy staging's /data to main through a data-only PR that merges itself once CI is green, but only for the
# robot's own updates after a green staging deploy (promote_gate.mjs). Anything else waits for the owner.
# Runs on a checkout of main with full history.   (env: GH_TOKEN, ACTIONS_TOKEN, ROBOT_NAME, OWNER_LOGIN)
set -euo pipefail
git fetch -q origin staging
if git diff --quiet origin/main origin/staging -- data; then echo "promote: data already equal"; exit 0; fi
if gh pr list --state open --base main --json headRefName --jq '.[].headRefName' | grep -q '^data/promote-'; then
  echo "promote: a promote PR is already open"; exit 0
fi
staging=$(git rev-parse origin/staging)
deploy=$(GH_TOKEN="$ACTIONS_TOKEN" gh run list --workflow deploy-staging.yml --branch staging --limit 1 \
  --json headSha,status,conclusion --jq '.[0] // {}')
set +e
git log --no-merges --format='%an' origin/main..origin/staging -- data | node infra/scripts/promote_gate.mjs "$ROBOT_NAME" "$staging" "$deploy"
verdict=$?
set -e
if [ "$verdict" -eq 3 ]; then
  title="📌 Data on staging waits for your merge into main"
  if ! gh issue list --state open --label reminder --limit 200 --json title --jq '.[].title' | grep -Fxq "$title"; then
    gh issue create --title "$title" --label reminder --assignee "$OWNER_LOGIN" --body "Staging has data that did not come from the data robot (a hand-loaded source or a hand-merged change). The robot only promotes its own updates, so robot updates to main also wait until you merge the staging → main pull request."
  fi
  exit 0
fi
if [ "$verdict" -ne 0 ]; then exit 0; fi
stamp=$(date -u +%Y-%m-%d-%H%M)
branch="data/promote-$stamp"
git switch -c "$branch" origin/main
git rm -r -q --ignore-unmatch data
git checkout origin/staging -- data
git add data
git commit -q -m "Promote data from staging ($stamp)"
git push -q origin "$branch"
url=$(gh pr create --base main --head "$branch" --title "Promote data $stamp" \
  --body "Copies /data from staging after its deploy and live check passed. Robot updates only (promote_gate). Data-only (checked by data-only).

🤖 Opened by the IndiCharts data robot.")
gh pr merge "$url" --auto --merge
echo "promote: $url"
