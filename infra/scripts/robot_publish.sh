#!/usr/bin/env bash
# After `indicharts-pipeline refresh`: upload snapshots, open the data PR, then auto-merge (pass) or hold.
# Usage: robot_publish.sh OUTCOME_JSON SNAPSHOT_DIR   (env: GH_TOKEN, OWNER_LOGIN)
set -euo pipefail
out="$1"; snaps="$2"
status=$(jq -r .status "$out")
if [ "$status" = "unchanged" ]; then echo "data: no source changed"; exit 0; fi
open=$(gh pr list --state open --base staging --json number,headRefName \
  --jq '[.[] | select(.headRefName | startswith("data/refresh-"))][0].number // empty')
if [ -n "$open" ]; then
  echo "data: robot PR #$open is still open; no new data PR until it merges or is closed"; exit 0
fi
stamp=$(date -u +%Y-%m-%d-%H%M)
branch="data/refresh-$stamp"
git switch -c "$branch"
git add data
git commit -q -m "Data refresh $stamp ($status)"
git push -q origin "$branch"
jq -r .summary "$out" > "$RUNNER_TEMP/body.md"
printf '\n🤖 Opened by the IndiCharts data robot.\n' >> "$RUNNER_TEMP/body.md"
url=$(gh pr create --base staging --head "$branch" --title "Data refresh $stamp ($status)" --body-file "$RUNNER_TEMP/body.md")
# Snapshots after the PR exists (a failure leaves one open PR, which stops tomorrow's duplicate), never twice.
for f in $(jq -r '.snapshots[]' "$out"); do
  tag="${f%.json}"
  gh release view "$tag" >/dev/null 2>&1 || gh release create "$tag" "$snaps/$f" --title "$tag" --latest=false \
    --notes "Raw MoSPI eSankhyiki answer, fetched by the IndiCharts data robot. Source: MoSPI (eSankhyiki)."
done
if [ "$status" = "pass" ]; then
  gh pr merge "$url" --auto --merge
else
  gh pr edit "$url" --add-label needs-review --add-assignee "$OWNER_LOGIN"
fi
echo "data: $status → $url"
