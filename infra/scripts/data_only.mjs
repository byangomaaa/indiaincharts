// Robot pull requests (branches named data/*) may change files under data/ only.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

export function checkDataOnly(branch, files) {
  if (!branch.startsWith("data/")) return [];
  if (files.length === 0) return ["robot branch changes no files"];
  return files
    .filter((f) => !/^data\/(?!.*(?:^|\/)\.\.(?:\/|$))/.test(f))
    .map((f) => `robot branch may change data/ only, but changes ${f}`);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const branch = process.argv[2] ?? "";
  const files = readFileSync(0, "utf8").split("\n").map((s) => s.trim()).filter(Boolean);
  const problems = checkDataOnly(branch, files);
  for (const p of problems) console.error(`data-only: ${p}`);
  if (problems.length) process.exit(1);
  console.log(`data-only: OK (${branch})`);
}
