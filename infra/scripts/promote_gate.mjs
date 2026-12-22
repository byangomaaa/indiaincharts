// Decides whether staging's /data may be copied to main by the robot. main is the owner's (CLAUDE.md §2):
// only the robot's own updates go through on their own, and only after their staging deploy succeeded.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

export function gate({ authors, robot, stagingSha, deploy }) {
  const problems = [];
  const others = [...new Set(authors.filter((a) => a && a !== robot))];
  if (others.length)
    problems.push({ code: "owner", text: `data on staging includes commits by ${others.join(", ")}: the owner merges those into main` });
  if (!deploy || deploy.headSha !== stagingSha || deploy.status !== "completed" || deploy.conclusion !== "success")
    problems.push({ code: "deploy", text: `the staging deploy of ${String(stagingSha).slice(0, 7)} has not succeeded (yet)` });
  return problems;
}

// node promote_gate.mjs ROBOT_NAME STAGING_SHA DEPLOY_JSON < authors (one per line)
// exit 0: promote · 3: needs the owner's merge · 4: wait for a green staging deploy
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [robot, stagingSha, deployJson] = process.argv.slice(2);
  const authors = readFileSync(0, "utf8").split("\n").map((s) => s.trim());
  const problems = gate({ authors, robot, stagingSha, deploy: JSON.parse(deployJson || "null") });
  for (const p of problems) console.log(`promote: ${p.text}`);
  process.exit(problems.some((p) => p.code === "owner") ? 3 : problems.length ? 4 : 0);
}
