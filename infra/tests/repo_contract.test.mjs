// Contract tests for files that drive deploys: workflows, Dependabot, media healthcheck, Astro config.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { MARKER } from "../scripts/live_check.mjs";

const read = (p) => readFileSync(new URL(`../../${p}`, import.meta.url), "utf8");

test("media healthcheck carries the build marker, so a live media workers.dev address is caught", () => {
  assert.ok(read("infra/media/public/healthcheck.txt").includes(MARKER));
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
