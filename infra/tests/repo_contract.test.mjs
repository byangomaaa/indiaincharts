// Contract tests for files that drive deploys: workflows, Dependabot, media healthcheck, Astro config.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { MARKER } from "../scripts/live_check.mjs";

const read = (p) => readFileSync(new URL(`../../${p}`, import.meta.url), "utf8");

test("media healthcheck carries the build marker, so a live media workers.dev address is caught", () => {
  assert.ok(read("infra/media/public/healthcheck.txt").includes(MARKER));
});

// The media host's rule blocks: { "/*": [...], "/embed/index.json": [...] }.
const mediaHeaders = () => {
  const out = {};
  let cur = null;
  for (const line of read("infra/media/public/_headers").split("\n")) {
    if (!line.trim()) continue;
    if (!/^\s/.test(line)) out[(cur = line)] = [];
    else out[cur].push(line.trim());
  }
  return out;
};

test("media files may be fetched from any origin (site, embed page)", () => {
  assert.ok(mediaHeaders()["/*"].includes("Access-Control-Allow-Origin: *"));
});

test("the unhashed media files (embed index, manifest) get a short cache instead of immutable", () => {
  const h = mediaHeaders();
  assert.ok(h["/*"].includes("Cache-Control: public, max-age=31536000, immutable"));
  for (const f of ["/embed/index.json", "/manifest.json"]) {
    const b = h[f];
    assert.ok(b, f);
    const detach = b.indexOf("! Cache-Control");
    assert.ok(detach >= 0 && b.indexOf("Cache-Control: public, max-age=300") > detach, f);
  }
});

test("data-only diff ignores renames and runs under bash pipefail", () => {
  const ci = read(".github/workflows/ci.yml");
  assert.match(ci, /git diff --name-only --no-renames /);
  const job = ci.slice(ci.indexOf("data-only:"));
  assert.match(job, /shell: bash/);
});

test("deploys and rollback read secrets only through branch-restricted environments", () => {
  assert.match(read(".github/workflows/deploy-staging.yml"), /^\s+environment: staging$/m);
  assert.match(read(".github/workflows/deploy-production.yml"), /^\s+environment: production$/m);
  assert.match(read(".github/workflows/rollback.yml"), /^\s+environment: production$/m);
  assert.doesNotMatch(read(".github/workflows/ci.yml"), /secrets\./);
});

test("Dependabot targets staging for every ecosystem", () => {
  const d = read(".github/dependabot.yml");
  const ecosystems = d.match(/package-ecosystem:/g).length;
  assert.equal((d.match(/target-branch: staging/g) || []).length, ecosystems);
});

test("Astro never inlines stylesheets (CSP allows only 'self' styles)", () => {
  assert.match(read("site/astro.config.mjs"), /inlineStylesheets: "never"/);
});

test("data robot workflows: app token, data-robot environment, pinned actions, refresh from staging", () => {
  const refresh = read(".github/workflows/data-refresh.yml");
  const promote = read(".github/workflows/data-promote.yml");
  for (const wf of [refresh, promote]) {
    assert.match(wf, /environment: data-robot/);
    assert.match(wf, /actions\/create-github-app-token@acaece7d8da19e4b5d04e168913c70a76932682e/);
    assert.doesNotMatch(wf, /uses: [^@\n]+@v\d/);          // every action pinned by SHA
  }
  assert.match(refresh, /cron: "0 1 \* \* \*"/);
  assert.match(refresh, /ref: \$\{\{ inputs.ref \|\| 'staging' \}\}/);
  assert.match(promote, /workflows: \[live-check\]/);
});

test("robot scripts only ever create data/ branches", () => {
  for (const f of ["robot_publish.sh", "robot_promote.sh"]) {
    const s = read(`infra/scripts/${f}`);
    assert.match(s, /branch="data\//);
    assert.doesNotMatch(s, /git add (?!data)/);
  }
});

test("robot publish: one open refresh PR at a time; Releases only after the PR, never twice", () => {
  const s = read("infra/scripts/robot_publish.sh");
  const at = (t) => s.indexOf(t);
  assert.ok(at('startswith("data/refresh-")') > 0 && at('startswith("data/refresh-")') < at("git push"));
  assert.ok(at("gh pr create") < at("gh release create") && at("gh release create") < at("gh pr merge"));
  assert.match(s, /gh release view "\$tag" >\/dev\/null 2>&1 \|\| gh release create/);
  assert.match(read(".github/workflows/data-refresh.yml"), /- name: Reminders\n\s+if: always\(\) && steps.app.outcome == 'success'/);
});

test("robot promote: the gate runs before anything is pushed, with Actions read access for the deploy check", () => {
  const s = read("infra/scripts/robot_promote.sh");
  assert.ok(s.indexOf("promote_gate.mjs") > 0 && s.indexOf("promote_gate.mjs") < s.indexOf("git push"));
  const wf = read(".github/workflows/data-promote.yml");
  assert.match(wf, /actions: read/);
  assert.match(wf, /ACTIONS_TOKEN: \$\{\{ github.token \}\}/);
  assert.match(wf, /actions\/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce/);
});
