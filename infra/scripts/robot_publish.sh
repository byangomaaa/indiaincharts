#!/usr/bin/env bash
# After `indicharts-pipeline refresh`: upload snapshots, open the data PR, then auto-merge (pass) or hold.
# Usage: robot_publish.sh OUTCOME_JSON SNAPSHOT_DIR   (env: GH_TOKEN, OWNER_LOGIN)
set -euo pipefail
out="$1"; snaps="$2"
status=$(jq -r .status "$out")
if [ "$status" = "unchanged" ]; then echo "data: no source changed"; exit 0; fi
held=$(gh pr list --state open --base staging --label needs-review --json number --jq '.[0].number // empty')
if [ -n "$held" ]; then
  echo "data: held PR #$held is still open; no new data PR until the owner merges or closes it"; exit 0
fi
stamp=$(date -u +%Y-%m-%d-%H%M)
for f in $(jq -r '.snapshots[]' "$out"); do
  tag="${f%.json}"
  gh release create "$tag" "$snaps/$f" --title "$tag" --latest=false \
    --notes "Raw MoSPI eSankhyiki answer, fetched by the IndiCharts data robot. Source: MoSPI (eSankhyiki)."
done
branch="data/refresh-$stamp"
git switch -c "$branch"
git add data
git commit -q -m "Data refresh $stamp ($status)"
git push -q origin "$branch"
jq -r .summary "$out" > "$RUNNER_TEMP/body.md"
printf '\n🤖 Opened by the IndiCharts data robot.\n' >> "$RUNNER_TEMP/body.md"
url=$(gh pr create --base staging --head "$branch" --title "Data refresh $stamp ($status)" --body-file "$RUNNER_TEMP/body.md")
if [ "$status" = "pass" ]; then
  gh pr merge "$url" --auto --merge
else
  gh pr edit "$url" --add-label needs-review --add-assignee "$OWNER_LOGIN"
fi
echo "data: $status → $url"
