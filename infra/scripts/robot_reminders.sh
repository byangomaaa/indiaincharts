#!/usr/bin/env bash
# Open one issue per reminder; never a duplicate of an open issue with the same title.
# Usage: robot_reminders.sh REMINDERS_JSON   (env: GH_TOKEN, OWNER_LOGIN)
set -euo pipefail
n=$(jq length "$1")
for i in $(seq 0 $((n - 1))); do
  title=$(jq -r ".[$i].title" "$1"); body=$(jq -r ".[$i].body" "$1")
  if gh issue list --state open --label reminder --limit 200 --json title --jq '.[].title' | grep -Fxq "$title"; then
    echo "reminder already open: $title"; continue
  fi
  gh issue create --title "$title" --body "$body" --label reminder --assignee "$OWNER_LOGIN"
done
