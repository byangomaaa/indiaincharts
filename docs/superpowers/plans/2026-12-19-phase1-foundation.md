# Phase 1, part 1: Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prove that code goes from GitHub to three locked or static Cloudflare Workers projects at `indicharts.com`, and only after every check passes.

**Architecture:**
- Three static-assets-only Workers projects: `indicharts`, `indicharts-staging`, `indicharts-media`. None runs Worker code. They are deployed only by GitHub Actions with Wrangler.
- Small dependency-free Node scripts in `/infra/scripts` do the checking:
  - `finalize` writes the per-environment `_headers` and `robots.txt`;
  - `env_guard`, `budget` and `data_only` check builds and pull requests;
  - `live_check` checks the live addresses.
  Each script has `node:test` unit tests.
- `/site` is an Astro skeleton with one placeholder page.
- `/pipeline` is an empty uv-managed Python package with one test.

**Tech Stack:**
- Node 26 (LTS) with `node:test` and built-in `fetch`;
- Astro (static output) and Wrangler, both pinned exactly;
- Python 3.14 with uv, pytest and ruff;
- GitHub Actions, with actions pinned by commit SHA;
- Cloudflare Workers static assets, Access, and a Single Redirect rule.

**Spec:** `docs/superpowers/specs/2026-12-19-phase1-foundation-design.md` (approved 2026-12-19)

## Global Constraints

- Hosting: Cloudflare **Workers with static assets**. Project names: `indicharts` (production, `indicharts.com`), `indicharts-staging` (`staging.indicharts.com`), `indicharts-media` (`media.indicharts.com`).
- Every Wrangler config: `"workers_dev": false`, `"preview_urls": false`. No Worker script (assets only). Deploy with `wrangler deploy` only; never `versions upload`.
- Staging: `X-Robots-Tag: noindex` on every response, and `robots.txt` is `User-agent: *` / `Disallow: /`.
- Production build must contain no `noindex` and no `staging.indicharts.com` address.
- Budget: every page under **100,000 bytes** of HTML+CSS, and under **50,000 bytes** of scripts.
- Headers (staging and production):
  - `Content-Security-Policy: default-src 'self'; img-src 'self' https://media.indicharts.com data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'`
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`
- Media: `Cache-Control: public, max-age=31536000, immutable`; `X-Robots-Tag: noindex` on `*.csv` and `*.json`.
- `www.indicharts.com` → 301 → `https://indicharts.com/` (path kept).
- Secrets: only `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, in GitHub Actions secrets. The owner creates and pastes them; Claude never sees the token.
- Branches: `feature/*` → PR into `staging` → PR `staging` → `main`. Data robot branches are `data/*` and may change only files under `/data`.
- Exact versions: `.python-version` = `3.14`, `.nvmrc` = `26`; npm with `--save-exact` and a committed lockfile; `uv.lock` committed; GitHub Actions pinned to full commit SHAs.
- Nothing paid. If any Cloudflare or GitHub screen asks for payment, stop and ask the owner.
- Never print, log or commit the API token. Never commit Survey of India geo data, `data/raw/`, or `pipeline/manual/**` data files.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Pull request bodies end with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`. Prefix `gh` with `GH_TOKEN=$(gh auth token -u byangomaaa)`.

## Rulings made while planning (owner to confirm with the plan)

1. **Python prototype tests stay local-only.** The 83 Python prototype tests read git-ignored data: MoSPI and CPI raw snapshots, the NITI CSV, and the Survey of India boundaries, which must never be committed. CI runs the 6 calculator tests, which use only tracked files. The Python tests keep running on the Mac before every prototype change. Part 3 replaces the prototype with Astro templates that have CI tests.
2. **No required review count on branch protection.** The owner and Claude both act through the one account `byangomaaa`, and GitHub does not let a PR's author approve their own PR, so a required approval would block every PR. "Owner approval" means the owner presses Merge. Claude never merges PRs into `staging` or `main`.
3. **The owner does the Cloudflare dashboard settings** (Access apps, the `www` DNS record and redirect rule, zone settings) from a step-by-step guide. This keeps the CI token limited to Workers. It changes spec §7, which had Claude doing these.
4. **Secret scanning is proven by its settings, not by pushing a secret.** We confirm through the GitHub API that secret scanning and push protection are on. We never push a real-looking credential.
5. **Custom domains may need one more token permission.** Wrangler attaches the custom domains declared in `routes`. If the first deploy fails for lack of permission, the owner adds the single permission Wrangler's error names, scoped to `indicharts.com` only. That goes in `docs/decisions.md`.
6. **Part 2 must not open robot PRs with `GITHUB_TOKEN`.** PRs opened with it do not trigger workflows, so the required checks would never run. Part 2 uses a GitHub App or fine-grained token. Foundation only sets up the `data-only` rule.

## Review Focus

1. **A deploy that skips the checks.** The deploy workflows must re-run `finalize`, `env_guard` and `budget` on the exact files they upload, not trust the PR's earlier run. A pull request merged while checks were pending must still not deploy an unchecked build. (Task 7 test: the deploy workflow runs `env_guard` before `wrangler deploy`, proven by the Task 9 failure run.)
2. **Text in the page body contains "noindex" or a staging address in production.** `env_guard` scans every text file in the production build, including HTML, CSS, JS, XML, TXT and JSON, not just `_headers`. (Task 3 test: `production build with staging URL inside a .js file fails`.)
3. **Wrangler configs edited by hand drop `workers_dev: false` or `preview_urls: false`.** A missing key counts as a failure, just like `true`. (Task 3 test: `config missing preview_urls fails`.)
4. **A robot branch with no changed files, or a robot PR touching `data` look-alikes such as `data-notes.md` or `/site/data/`.** Only paths starting `data/` pass, and an empty list fails. (Task 5 tests.)
5. **The live check sees a Cloudflare error page, or a DNS failure, for a `workers.dev` address.** Both count as "not serving our content". But a 200 response carrying our build marker fails. (Task 6 tests.)

---

## File structure

```
.nvmrc                              Node 26
.python-version                     3.14
.github/workflows/ci.yml            PR checks: tests, build (staging|production), data-only
.github/workflows/deploy-staging.yml    push to staging → check → deploy indicharts-staging
.github/workflows/deploy-production.yml push to main → check → deploy indicharts + indicharts-media
.github/workflows/live-check.yml    after each deploy + daily + manual
.github/dependabot.yml              npm, uv (pip), github-actions; weekly, grouped
.github/pull_request_template.md
infra/wrangler.production.json
infra/wrangler.staging.json
infra/wrangler.media.json
infra/media/public/_headers
infra/media/public/healthcheck.txt
infra/scripts/finalize.mjs          writes _headers + robots.txt for an environment
infra/scripts/env_guard.mjs         checks a build + the Wrangler configs
infra/scripts/budget.mjs            per-page byte budget
infra/scripts/data_only.mjs         robot-PR path rule
infra/scripts/live_check.mjs        live address checks
infra/tests/*.test.mjs              node:test for each script
site/package.json, site/package-lock.json, site/astro.config.mjs
site/src/pages/index.astro          placeholder page carrying the build marker
pipeline/pyproject.toml, pipeline/uv.lock
pipeline/src/indicharts_pipeline/__init__.py
pipeline/tests/test_smoke.py
```

The existing `pipeline/discovery/`, `pipeline/geo/` and `site/prototype/` stay as they are.

---

### Task 1: Tool versions, pipeline package, Astro skeleton

**Files:**
- Create: `.nvmrc`, `.python-version`, `pipeline/pyproject.toml`, `pipeline/src/indicharts_pipeline/__init__.py`, `pipeline/tests/test_smoke.py`, `site/package.json`, `site/astro.config.mjs`, `site/src/pages/index.astro`
- Modify: `.gitignore` (add `pipeline/.venv/`)

**Interfaces:**
- Produces:
  - `site/dist/` after `npm run build` (run in `site/`);
  - the build marker `<meta name="indicharts-build" content="indicharts">` in every page;
  - `uv run pytest` passing (run in `pipeline/`).

- [ ] **Step 1: Install uv if missing** (free, Homebrew)

Run: `command -v uv || brew install uv` then `uv --version`
Expected: a version line.

- [ ] **Step 2: Write version files**

`.nvmrc`:
```
26
```
`.python-version`:
```
3.14
```

- [ ] **Step 3: Write the failing pipeline test**

`pipeline/tests/test_smoke.py`:
```python
import indicharts_pipeline


def test_package_version():
    assert indicharts_pipeline.__version__ == "0.1.0"
```

- [ ] **Step 4: Create the package and see the test fail, then pass**

`pipeline/pyproject.toml`:
```toml
[project]
name = "indicharts-pipeline"
version = "0.1.0"
requires-python = "==3.14.*"
dependencies = []

[dependency-groups]
dev = ["pytest", "ruff"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/indicharts_pipeline"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 110
```
Run: `cd pipeline && uv sync && uv run pytest`
Expected: FAIL (`ModuleNotFoundError` or `AttributeError`), because the module file doesn't exist yet.

`pipeline/src/indicharts_pipeline/__init__.py`:
```python
"""IndiCharts data pipeline (filled in Phase 1, part 2)."""

__version__ = "0.1.0"
```
Run: `cd pipeline && uv sync && uv run pytest && uv run ruff check src tests`
Expected: `1 passed`, then `All checks passed!`.

Then pin the dev tools exactly:
- run `cd pipeline && uv tree --depth 1 --only-dev` and note the resolved pytest and ruff versions;
- edit `pyproject.toml` to `dev = ["pytest==<that version>", "ruff==<that version>"]`, with the two numbers written literally;
- run `uv lock && uv sync --locked`.

Expected: no errors. `grep -c "==" pyproject.toml` shows at least 3 (the Python pin and two dev tools).

- [ ] **Step 5: Astro skeleton**

`site/package.json` (create, then install):
```json
{
  "name": "indicharts-site",
  "private": true,
  "type": "module",
  "scripts": {
    "build": "astro build"
  }
}
```
Run: `cd site && npm install --save-exact astro@latest && npm install --save-exact --save-dev wrangler@latest`
Expected: `package.json` gets exact versions with no `^`, and a `package-lock.json` is created.

Check: `cd site && npx wrangler --version` prints 4.135.0 or newer. That is the floor for `preview_urls`, per the spec's Cloudflare facts. If it's older, stop and ask.

`site/astro.config.mjs`:
```js
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://indicharts.com",
  output: "static",
  build: { format: "directory" },
  srcDir: "./src",
  publicDir: "./public",
  outDir: "./dist",
});
```

`site/src/pages/index.astro`:
```astro
---
---
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="indicharts-build" content="indicharts" />
    <title>IndiCharts</title>
  </head>
  <body>
    <main><h1>IndiCharts</h1><p>Indian government statistics, as charts. Coming soon.</p></main>
  </body>
</html>
```
Run: `cd site && npm run build && ls dist && grep -c 'name="indicharts-build"' dist/index.html`
Expected: `dist/index.html` exists; the count is `1`.

The `site/prototype/` folder sits outside `src/` and `public/`, so Astro ignores it. Check: `ls site/dist` shows no `prototype`.

- [ ] **Step 6: Ignore the venv and commit**

Append to `.gitignore`:
```
pipeline/.venv/
```
```bash
git add .nvmrc .python-version .gitignore pipeline/pyproject.toml pipeline/uv.lock pipeline/src pipeline/tests site/package.json site/package-lock.json site/astro.config.mjs site/src
git commit -m "Foundation: tool versions, pipeline package, Astro skeleton"
```

---

### Task 2: `finalize`: per-environment `_headers` and `robots.txt`

**Files:**
- Create: `infra/scripts/finalize.mjs`, `infra/tests/finalize.test.mjs`

**Interfaces:**
- Produces:
  - `headersFor(env: "staging"|"production"): string`
  - `robotsFor(env): string`
  - `finalize(distDir: string, env): void`
  - CLI: `node infra/scripts/finalize.mjs <distDir> <env>`
  - exported `CSP: string`

- [ ] **Step 1: Write the failing tests**

`infra/tests/finalize.test.mjs`:
```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { headersFor, robotsFor, finalize, CSP } from "../scripts/finalize.mjs";

test("staging headers carry noindex and every security header", () => {
  const h = headersFor("staging");
  assert.match(h, /^\/\*\n/);
  assert.match(h, /X-Robots-Tag: noindex/);
  assert.match(h, new RegExp(`Content-Security-Policy: ${CSP.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}`));
  assert.match(h, /Strict-Transport-Security: max-age=31536000; includeSubDomains/);
  assert.match(h, /X-Content-Type-Options: nosniff/);
  assert.match(h, /Referrer-Policy: strict-origin-when-cross-origin/);
  assert.match(h, /Permissions-Policy: camera=\(\), microphone=\(\), geolocation=\(\), payment=\(\), usb=\(\)/);
});

test("production headers have no noindex", () => {
  assert.doesNotMatch(headersFor("production"), /noindex/);
  assert.match(headersFor("production"), /Content-Security-Policy:/);
});

test("robots: staging blocks all, production allows", () => {
  assert.equal(robotsFor("staging"), "User-agent: *\nDisallow: /\n");
  assert.equal(robotsFor("production"), "User-agent: *\nAllow: /\n");
});

test("unknown environment is refused", () => {
  assert.throws(() => headersFor("prod"), /unknown environment/);
  assert.throws(() => robotsFor(""), /unknown environment/);
});

test("finalize writes both files into dist", () => {
  const dir = mkdtempSync(join(tmpdir(), "fin-"));
  finalize(dir, "staging");
  assert.equal(readFileSync(join(dir, "_headers"), "utf8"), headersFor("staging"));
  assert.equal(readFileSync(join(dir, "robots.txt"), "utf8"), robotsFor("staging"));
});
```

- [ ] **Step 2: Run them and see them fail**

Run: `node --test infra/tests/finalize.test.mjs`
Expected: FAIL, because `finalize.mjs` doesn't exist.

- [ ] **Step 3: Implement**

`infra/scripts/finalize.mjs`:
```js
// Writes the environment's _headers and robots.txt into a built site directory.
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

export const ENVS = ["staging", "production"];
export const CSP =
  "default-src 'self'; img-src 'self' https://media.indicharts.com data:; style-src 'self'; " +
  "script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'";
const COMMON = [
  `Content-Security-Policy: ${CSP}`,
  "Strict-Transport-Security: max-age=31536000; includeSubDomains",
  "X-Content-Type-Options: nosniff",
  "Referrer-Policy: strict-origin-when-cross-origin",
  "Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()",
];

function check(env) {
  if (!ENVS.includes(env)) throw new Error(`unknown environment: "${env}"`);
}

export function headersFor(env) {
  check(env);
  const lines = ["/*", ...COMMON.map((h) => `  ${h}`)];
  if (env === "staging") lines.push("  X-Robots-Tag: noindex");
  return lines.join("\n") + "\n";
}

export function robotsFor(env) {
  check(env);
  return env === "staging" ? "User-agent: *\nDisallow: /\n" : "User-agent: *\nAllow: /\n";
}

export function finalize(distDir, env) {
  writeFileSync(join(distDir, "_headers"), headersFor(env));
  writeFileSync(join(distDir, "robots.txt"), robotsFor(env));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [distDir, env] = process.argv.slice(2);
  finalize(distDir, env);
  console.log(`finalize: wrote _headers and robots.txt for ${env} into ${distDir}`);
}
```

- [ ] **Step 4: Run them and see them pass**

Run: `node --test infra/tests/finalize.test.mjs`
Expected: 5 pass, 0 fail.

- [ ] **Step 5: Commit**

```bash
git add infra/scripts/finalize.mjs infra/tests/finalize.test.mjs
git commit -m "Foundation: finalize writes per-environment headers and robots.txt"
```

---

### Task 3: `env_guard`: build and Wrangler-config checks

**Files:**
- Create: `infra/scripts/env_guard.mjs`, `infra/tests/env_guard.test.mjs`

**Interfaces:**
- Consumes: `finalize(distDir, env)` from Task 2 (tests build fixtures with it)
- Produces:
  - `checkBuild(distDir, env): string[]` (problems; empty when clean)
  - `checkConfigs(paths: string[]): string[]`
  - CLI `node infra/scripts/env_guard.mjs build <distDir> <env>`, which exits 1 on any problem
  - CLI `node infra/scripts/env_guard.mjs configs <file...>`, which exits 1 on any problem

- [ ] **Step 1: Write the failing tests**

`infra/tests/env_guard.test.mjs`:
```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { finalize } from "../scripts/finalize.mjs";
import { checkBuild, checkConfigs } from "../scripts/env_guard.mjs";

function site(env, files = {}) {
  const d = mkdtempSync(join(tmpdir(), "eg-"));
  writeFileSync(join(d, "index.html"), '<html><head><meta name="indicharts-build" content="indicharts"></head></html>');
  for (const [p, body] of Object.entries(files)) {
    mkdirSync(join(d, p, ".."), { recursive: true });
    writeFileSync(join(d, p), body);
  }
  if (env) finalize(d, env);
  return d;
}

test("clean staging and production builds pass", () => {
  assert.deepEqual(checkBuild(site("staging"), "staging"), []);
  assert.deepEqual(checkBuild(site("production"), "production"), []);
});

test("staging build without noindex header fails", () => {
  const d = site("staging");
  writeFileSync(join(d, "_headers"), "/*\n  X-Content-Type-Options: nosniff\n");
  assert.ok(checkBuild(d, "staging").some((p) => /noindex/.test(p)));
});

test("staging build without Disallow robots fails", () => {
  const d = site("staging");
  writeFileSync(join(d, "robots.txt"), "User-agent: *\nAllow: /\n");
  assert.ok(checkBuild(d, "staging").some((p) => /robots/.test(p)));
});

test("missing _headers or robots.txt fails", () => {
  const d = site(null);
  const problems = checkBuild(d, "production");
  assert.ok(problems.some((p) => /_headers/.test(p)));
  assert.ok(problems.some((p) => /robots/.test(p)));
});

test("production build with noindex anywhere fails", () => {
  const d = site("production", { "a/index.html": '<meta name="robots" content="noindex">' });
  assert.ok(checkBuild(d, "production").some((p) => /noindex/.test(p) && /a\/index.html/.test(p)));
});

test("production build with staging URL inside a .js file fails", () => {
  const d = site("production", { "js/app.js": 'fetch("https://staging.indicharts.com/x")' });
  assert.ok(checkBuild(d, "production").some((p) => /staging\.indicharts\.com/.test(p)));
});

test("production robots that block everything fails", () => {
  const d = site("production");
  writeFileSync(join(d, "robots.txt"), "User-agent: *\nDisallow: /\n");
  assert.ok(checkBuild(d, "production").some((p) => /robots/.test(p)));
});

test("binary files are not scanned", () => {
  const d = site("production", { "img/x.png": Buffer.from("noindex staging.indicharts.com") });
  assert.deepEqual(checkBuild(d, "production"), []);
});

test("unknown environment fails", () => {
  assert.throws(() => checkBuild(site("staging"), "prod"), /unknown environment/);
});

function cfg(obj) {
  const d = mkdtempSync(join(tmpdir(), "cfg-"));
  const p = join(d, "wrangler.test.json");
  writeFileSync(p, JSON.stringify(obj));
  return p;
}

test("config with workers_dev and preview_urls false passes", () => {
  assert.deepEqual(checkConfigs([cfg({ name: "x", workers_dev: false, preview_urls: false, assets: { directory: "d" } })]), []);
});

test("config with workers_dev true fails", () => {
  assert.equal(checkConfigs([cfg({ name: "x", workers_dev: true, preview_urls: false, assets: { directory: "d" } })]).length, 1);
});

test("config missing preview_urls fails", () => {
  assert.ok(checkConfigs([cfg({ name: "x", workers_dev: false, assets: { directory: "d" } })])[0].includes("preview_urls"));
});

test("config with a Worker script (main) fails", () => {
  assert.ok(checkConfigs([cfg({ name: "x", main: "w.js", workers_dev: false, preview_urls: false, assets: { directory: "d" } })])
    .some((p) => /main/.test(p)));
});
```

- [ ] **Step 2: Run them and see them fail**

Run: `node --test infra/tests/env_guard.test.mjs`
Expected: FAIL, because `env_guard.mjs` doesn't exist.

- [ ] **Step 3: Implement**

`infra/scripts/env_guard.mjs`:
```js
// Checks a built site for its environment's rules, and the Wrangler configs for disabled spare addresses.
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { join, relative, extname } from "node:path";
import { fileURLToPath } from "node:url";
import { ENVS } from "./finalize.mjs";

const TEXT = new Set([".html", ".css", ".js", ".mjs", ".json", ".xml", ".txt", ".svg", ".webmanifest", ""]);

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else yield p;
  }
}

export function checkBuild(distDir, env) {
  if (!ENVS.includes(env)) throw new Error(`unknown environment: "${env}"`);
  const problems = [];
  const headersPath = join(distDir, "_headers");
  const robotsPath = join(distDir, "robots.txt");
  const headers = existsSync(headersPath) ? readFileSync(headersPath, "utf8") : null;
  const robots = existsSync(robotsPath) ? readFileSync(robotsPath, "utf8") : null;
  if (headers === null) problems.push("_headers is missing");
  if (robots === null) problems.push("robots.txt is missing");

  if (env === "staging") {
    if (headers !== null && !/^\/\*\n(?:[ \t].*\n)*?[ \t]+X-Robots-Tag: noindex$/m.test(headers))
      problems.push("_headers: staging must send 'X-Robots-Tag: noindex' on /*");
    if (robots !== null && !/^Disallow: \/\s*$/m.test(robots)) problems.push("robots.txt: staging must 'Disallow: /'");
  } else {
    if (robots !== null && /^Disallow: \/\s*$/m.test(robots)) problems.push("robots.txt: production must not 'Disallow: /'");
    for (const file of walk(distDir)) {
      if (!TEXT.has(extname(file))) continue;
      const body = readFileSync(file, "utf8");
      const rel = relative(distDir, file);
      if (/noindex/i.test(body)) problems.push(`${rel}: production contains 'noindex'`);
      if (/staging\.indicharts\.com/i.test(body)) problems.push(`${rel}: production contains 'staging.indicharts.com'`);
    }
  }
  return problems;
}

export function checkConfigs(paths) {
  const problems = [];
  for (const p of paths) {
    const c = JSON.parse(readFileSync(p, "utf8"));
    if (c.workers_dev !== false) problems.push(`${p}: workers_dev must be false`);
    if (c.preview_urls !== false) problems.push(`${p}: preview_urls must be false`);
    if ("main" in c) problems.push(`${p}: no Worker script allowed (remove "main")`);
    if (!c.assets || !c.assets.directory) problems.push(`${p}: assets.directory is required`);
  }
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [mode, ...args] = process.argv.slice(2);
  const problems = mode === "build" ? checkBuild(args[0], args[1]) : mode === "configs" ? checkConfigs(args) : [`unknown mode: ${mode}`];
  for (const p of problems) console.error(`env-guard: ${p}`);
  if (problems.length) process.exit(1);
  console.log(`env-guard: ${mode} OK`);
}
```

- [ ] **Step 4: Run them and see them pass**

Run: `node --test infra/tests/`
Expected: every test passes (Task 2 + Task 3), 0 fail.

- [ ] **Step 5: Commit**

```bash
git add infra/scripts/env_guard.mjs infra/tests/env_guard.test.mjs
git commit -m "Foundation: env-guard checks builds and Wrangler configs"
```

---

### Task 4: `budget`: per-page byte budget

**Files:**
- Create: `infra/scripts/budget.mjs`, `infra/tests/budget.test.mjs`

**Interfaces:**
- Produces:
  - `pageWeights(distDir): {page, htmlCss, scripts}[]`
  - `checkBudget(distDir, {htmlCss = 100000, scripts = 50000} = {}): string[]`
  - CLI `node infra/scripts/budget.mjs <distDir>`, which exits 1 when over budget

Counting rules:
- **HTML+CSS** = the HTML file's bytes + the bytes of each local stylesheet linked with `<link rel="stylesheet" href="/…">`.
- **Scripts** = the bytes of each local `<script src="/…">` + the bytes of inline `<script>` bodies. Inline scripts are already inside the HTML bytes, so they count towards both limits.
- External addresses (`http…`, `//…`) are not counted; ads are judged in part 4.
- A linked local file that's missing is reported as a problem.

- [ ] **Step 1: Write the failing tests**

`infra/tests/budget.test.mjs`:
```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, mkdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pageWeights, checkBudget } from "../scripts/budget.mjs";

function site(files) {
  const d = mkdtempSync(join(tmpdir(), "bud-"));
  for (const [p, body] of Object.entries(files)) {
    mkdirSync(join(d, p, ".."), { recursive: true });
    writeFileSync(join(d, p), body);
  }
  return d;
}

test("counts html, linked css and scripts per page", () => {
  const html = '<link rel="stylesheet" href="/s.css"><script src="/a.js"></script><script>xx</script>';
  const d = site({ "index.html": html, "s.css": "c".repeat(10), "a.js": "j".repeat(7) });
  const [w] = pageWeights(d);
  assert.equal(w.page, "index.html");
  assert.equal(w.htmlCss, Buffer.byteLength(html) + 10);
  assert.equal(w.scripts, 7 + 2);
});

test("page over 100,000 bytes of HTML+CSS fails; 99,999 passes", () => {
  assert.deepEqual(checkBudget(site({ "index.html": "a".repeat(99999) })), []);
  assert.equal(checkBudget(site({ "index.html": "a".repeat(100000) })).length, 1);
});

test("scripts over 50,000 bytes fail", () => {
  const d = site({ "p/index.html": '<script src="/big.js"></script>', "big.js": "j".repeat(50000) });
  assert.ok(checkBudget(d).some((p) => /p\/index.html/.test(p) && /scripts/.test(p)));
});

test("external scripts and styles are not counted", () => {
  const d = site({ "index.html": '<script src="https://x.example/a.js"></script><link rel="stylesheet" href="//x.example/s.css">' });
  assert.equal(pageWeights(d)[0].scripts, 0);
});

test("a missing local stylesheet is a problem", () => {
  assert.ok(checkBudget(site({ "index.html": '<link rel="stylesheet" href="/gone.css">' })).some((p) => /gone\.css/.test(p)));
});
```

- [ ] **Step 2: Run them and see them fail**

Run: `node --test infra/tests/budget.test.mjs`
Expected: FAIL, because `budget.mjs` doesn't exist.

- [ ] **Step 3: Implement**

`infra/scripts/budget.mjs`:
```js
// Per-page byte budget: HTML+CSS < 100,000 bytes and scripts < 50,000 bytes (CLAUDE.md §4).
import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

function* htmlFiles(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* htmlFiles(p);
    else if (p.endsWith(".html")) yield p;
  }
}

const isLocal = (href) => href.startsWith("/") && !href.startsWith("//");

export function pageWeights(distDir) {
  const out = [];
  for (const file of htmlFiles(distDir)) {
    const html = readFileSync(file, "utf8");
    const missing = [];
    const size = (href) => {
      const p = join(distDir, href.split(/[?#]/)[0]);
      if (!existsSync(p)) { missing.push(href); return 0; }
      return statSync(p).size;
    };
    let htmlCss = Buffer.byteLength(html);
    for (const m of html.matchAll(/<link\b[^>]*rel=["']?stylesheet["']?[^>]*>/gi)) {
      const href = /href=["']([^"']+)["']/i.exec(m[0])?.[1];
      if (href && isLocal(href)) htmlCss += size(href);
    }
    let scripts = 0;
    for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
      const src = /src=["']([^"']+)["']/i.exec(m[1])?.[1];
      if (src) { if (isLocal(src)) scripts += size(src); }
      else scripts += Buffer.byteLength(m[2]);
    }
    out.push({ page: relative(distDir, file), htmlCss, scripts, missing });
  }
  return out;
}

export function checkBudget(distDir, { htmlCss = 100000, scripts = 50000 } = {}) {
  const problems = [];
  for (const w of pageWeights(distDir)) {
    if (w.htmlCss >= htmlCss) problems.push(`${w.page}: HTML+CSS ${w.htmlCss} bytes (limit under ${htmlCss})`);
    if (w.scripts >= scripts) problems.push(`${w.page}: scripts ${w.scripts} bytes (limit under ${scripts})`);
    for (const m of w.missing) problems.push(`${w.page}: linked file ${m} is missing`);
  }
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const dir = process.argv[2];
  for (const w of pageWeights(dir)) console.log(`budget: ${w.page} html+css=${w.htmlCss} scripts=${w.scripts}`);
  const problems = checkBudget(dir);
  for (const p of problems) console.error(`budget: ${p}`);
  if (problems.length) process.exit(1);
}
```

- [ ] **Step 4: Run them and see them pass**

Run: `node --test infra/tests/budget.test.mjs`
Expected: 5 pass.

Then run it on the real skeleton: `cd site && npm run build && node ../infra/scripts/budget.mjs dist`
Expected: one line for `index.html` and exit 0.

- [ ] **Step 5: Commit**

```bash
git add infra/scripts/budget.mjs infra/tests/budget.test.mjs
git commit -m "Foundation: per-page byte budget check"
```

---

### Task 5: `data_only`: the robot-PR path rule

**Files:**
- Create: `infra/scripts/data_only.mjs`, `infra/tests/data_only.test.mjs`

**Interfaces:**
- Produces:
  - `checkDataOnly(branch: string, files: string[]): string[]`
  - CLI `git diff --name-only BASE...HEAD | node infra/scripts/data_only.mjs <branch>`, which exits 1 on any problem

- [ ] **Step 1: Write the failing tests**

`infra/tests/data_only.test.mjs`:
```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { checkDataOnly } from "../scripts/data_only.mjs";

test("human branches always pass", () => {
  assert.deepEqual(checkDataOnly("feature/x", ["site/a.astro", "README.md"]), []);
  assert.deepEqual(checkDataOnly("staging", []), []);
});

test("robot branch changing only data/ passes", () => {
  assert.deepEqual(checkDataOnly("data/2026-12-20-mospi", ["data/gsdp/observations.csv", "data/releases.json"]), []);
});

test("robot branch touching anything else fails, naming the file", () => {
  const p = checkDataOnly("data/x", ["data/a.csv", "site/src/pages/index.astro"]);
  assert.equal(p.length, 1);
  assert.match(p[0], /site\/src\/pages\/index\.astro/);
});

test("look-alike paths are not data", () => {
  assert.equal(checkDataOnly("data/x", ["data-notes.md"]).length, 1);
  assert.equal(checkDataOnly("data/x", ["site/data/x.json"]).length, 1);
  assert.equal(checkDataOnly("data/x", ["./data/../site/x"]).length, 1);
});

test("robot branch with no changed files fails", () => {
  assert.equal(checkDataOnly("data/x", []).length, 1);
});
```

- [ ] **Step 2: Run them and see them fail**

Run: `node --test infra/tests/data_only.test.mjs`
Expected: FAIL, because `data_only.mjs` doesn't exist.

- [ ] **Step 3: Implement**

`infra/scripts/data_only.mjs`:
```js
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
```

- [ ] **Step 4: Run them and see them pass**

Run: `node --test infra/tests/data_only.test.mjs`
Expected: 5 pass.

- [ ] **Step 5: Commit**

```bash
git add infra/scripts/data_only.mjs infra/tests/data_only.test.mjs
git commit -m "Foundation: data-only rule for robot pull requests"
```

---

### Task 6: `live_check`: live address checks

**Files:**
- Create: `infra/scripts/live_check.mjs`, `infra/tests/live_check.test.mjs`

**Interfaces:**
- Produces:
  - `checkLocked(url, f)`, `checkOpen(url, f)`, `checkNotOurs(url, f)`, `checkRedirect(url, target, f)`, `checkMedia(url, f)`. Each returns `Promise<string|null>`: null means OK, a string is the problem.
  - `checksFor({ productionLocked: boolean, workersSubdomain: string })`, returning `[name, url, extra?][]`
  - `runChecks(list, f): Promise<string[]>`
  - CLI env vars: `PRODUCTION_LOCKED` (`"true"`/`"false"`, required) and `WORKERS_SUBDOMAIN` (required)
  - `MARKER = 'name="indicharts-build"'`

- [ ] **Step 1: Write the failing tests**

`infra/tests/live_check.test.mjs`:
```js
import { test } from "node:test";
import assert from "node:assert/strict";
import { checkLocked, checkOpen, checkNotOurs, checkRedirect, checkMedia, checksFor, runChecks, MARKER } from "../scripts/live_check.mjs";

const res = (status, headers = {}, body = "") => async () => ({ status, headers: new Headers(headers), text: async () => body });
const boom = async () => { throw new TypeError("fetch failed"); };

test("locked: Access redirect passes; page or other redirect fails", async () => {
  assert.equal(await checkLocked("https://s/", res(302, { location: "https://team.cloudflareaccess.com/cdn-cgi/access/login/s" })), null);
  assert.match(await checkLocked("https://s/", res(200, {}, `<meta ${MARKER}>`)), /Access/);
  assert.match(await checkLocked("https://s/", res(302, { location: "https://evil.example/" })), /Access/);
  assert.match(await checkLocked("https://s/", res(302, { location: "https://x.cloudflareaccess.com.evil.example/" })), /Access/);
});

test("open: 200 without noindex passes; noindex header or meta fails", async () => {
  assert.equal(await checkOpen("https://p/", res(200, {}, "<html></html>")), null);
  assert.match(await checkOpen("https://p/", res(200, { "x-robots-tag": "noindex" })), /noindex/);
  assert.match(await checkOpen("https://p/", res(200, {}, '<meta name="robots" content="noindex">')), /noindex/);
  assert.match(await checkOpen("https://p/", res(302, { location: "https://t.cloudflareaccess.com/" })), /200/);
});

test("notOurs: network error, error page or 404 pass; our marker fails", async () => {
  assert.equal(await checkNotOurs("https://w/", boom), null);
  assert.equal(await checkNotOurs("https://w/", res(404, {}, "error code: 1042")), null);
  assert.equal(await checkNotOurs("https://w/", res(200, {}, "There is nothing here yet")), null);
  assert.match(await checkNotOurs("https://w/", res(200, {}, `<meta ${MARKER} content="indicharts">`)), /serves our site/);
});

test("redirect: exact 301 target only", async () => {
  assert.equal(await checkRedirect("https://www/", "https://indicharts.com/", res(301, { location: "https://indicharts.com/" })), null);
  assert.match(await checkRedirect("https://www/", "https://indicharts.com/", res(302, { location: "https://indicharts.com/" })), /301/);
  assert.match(await checkRedirect("https://www/", "https://indicharts.com/", res(301, { location: "http://indicharts.com/" })), /301/);
});

test("media: needs 200 and the immutable one-year header", async () => {
  assert.equal(await checkMedia("https://m/h", res(200, { "cache-control": "public, max-age=31536000, immutable" })), null);
  assert.match(await checkMedia("https://m/h", res(200, { "cache-control": "public, max-age=3600" })), /immutable/);
  assert.match(await checkMedia("https://m/h", res(404)), /immutable/);
});

test("checksFor switches production between locked and open, and covers every address", () => {
  const locked = checksFor({ productionLocked: true, workersSubdomain: "acct" });
  assert.deepEqual(locked.find(([, u]) => u === "https://indicharts.com/")[0], "locked");
  assert.deepEqual(checksFor({ productionLocked: false, workersSubdomain: "acct" }).find(([, u]) => u === "https://indicharts.com/")[0], "open");
  const urls = locked.map(([, u]) => u);
  for (const u of ["https://staging.indicharts.com/", "https://www.indicharts.com/", "https://media.indicharts.com/healthcheck.txt",
    "https://indicharts.acct.workers.dev/", "https://indicharts-staging.acct.workers.dev/", "https://indicharts-media.acct.workers.dev/healthcheck.txt"])
    assert.ok(urls.includes(u), u);
});

test("checksFor refuses a missing subdomain", () => {
  assert.throws(() => checksFor({ productionLocked: true, workersSubdomain: "" }), /WORKERS_SUBDOMAIN/);
});

test("runChecks collects every problem", async () => {
  const problems = await runChecks([["locked", "https://a/"], ["media", "https://b/"]], res(200, {}, "x"));
  assert.equal(problems.length, 2);
});
```

- [ ] **Step 2: Run them and see them fail**

Run: `node --test infra/tests/live_check.test.mjs`
Expected: FAIL, because `live_check.mjs` doesn't exist.

- [ ] **Step 3: Implement**

`infra/scripts/live_check.mjs`:
```js
// Live checks after each deploy: locks, spare addresses, www redirect, media cache headers.
import { fileURLToPath } from "node:url";

export const MARKER = 'name="indicharts-build"';
const get = (f, url) => f(url, { redirect: "manual", headers: { "user-agent": "indicharts-live-check" } });

export async function checkLocked(url, f) {
  const r = await get(f, url);
  const loc = r.headers.get("location") || "";
  let host = "";
  try { host = new URL(loc).hostname; } catch { /* not a URL */ }
  const ok = (r.status === 302 || r.status === 303) && host.endsWith(".cloudflareaccess.com");
  return ok ? null : `${url}: expected redirect to the Cloudflare Access login, got ${r.status} ${loc}`;
}

export async function checkOpen(url, f) {
  const r = await get(f, url);
  if (r.status !== 200) return `${url}: expected 200, got ${r.status}`;
  const body = await r.text();
  if ((r.headers.get("x-robots-tag") || "").toLowerCase().includes("noindex") || /<meta[^>]+noindex/i.test(body))
    return `${url}: production sends noindex`;
  return null;
}

export async function checkNotOurs(url, f) {
  let r;
  try { r = await get(f, url); } catch { return null; }
  if (r.status !== 200) return null;
  return (await r.text()).includes(MARKER) ? `${url}: serves our site (spare address must be off)` : null;
}

export async function checkRedirect(url, target, f) {
  const r = await get(f, url);
  const loc = r.headers.get("location");
  return r.status === 301 && loc === target ? null : `${url}: expected 301 to ${target}, got ${r.status} ${loc}`;
}

export async function checkMedia(url, f) {
  const r = await get(f, url);
  const cc = r.headers.get("cache-control") || "";
  const ok = r.status === 200 && cc.includes("max-age=31536000") && cc.includes("immutable");
  return ok ? null : `${url}: expected 200 with 'max-age=31536000, immutable', got ${r.status} '${cc}'`;
}

export function checksFor({ productionLocked, workersSubdomain }) {
  if (!workersSubdomain) throw new Error("WORKERS_SUBDOMAIN is required");
  const wd = (name, path = "/") => `https://${name}.${workersSubdomain}.workers.dev${path}`;
  return [
    ["locked", "https://staging.indicharts.com/"],
    [productionLocked ? "locked" : "open", "https://indicharts.com/"],
    ["redirect", "https://www.indicharts.com/", "https://indicharts.com/"],
    ["media", "https://media.indicharts.com/healthcheck.txt"],
    ["notOurs", wd("indicharts")],
    ["notOurs", wd("indicharts-staging")],
    ["notOurs", wd("indicharts-media", "/healthcheck.txt")],
  ];
}

const RUN = { locked: checkLocked, open: checkOpen, notOurs: checkNotOurs, media: checkMedia,
  redirect: (url, f, target) => checkRedirect(url, target, f) };

export async function runChecks(list, f) {
  const problems = [];
  for (const [name, url, extra] of list) {
    const p = await RUN[name](url, f, extra);
    console.log(`live-check: ${p ? "FAIL" : "ok  "} ${name} ${url}`);
    if (p) problems.push(p);
  }
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const locked = process.env.PRODUCTION_LOCKED;
  if (locked !== "true" && locked !== "false") { console.error("live-check: PRODUCTION_LOCKED must be 'true' or 'false'"); process.exit(1); }
  const problems = await runChecks(checksFor({ productionLocked: locked === "true", workersSubdomain: process.env.WORKERS_SUBDOMAIN }), fetch);
  for (const p of problems) console.error(`live-check: ${p}`);
  if (problems.length) process.exit(1);
}
```

Note on `notOurs` for media: the healthcheck file carries no marker. For the media project's `workers.dev` address, the check therefore treats a 200 with body `ok` as acceptable by design; turning the address off is guarded by `env_guard configs`. This is the one spare address the live check can't fully prove, and the config guard covers it.

- [ ] **Step 4: Run them and see them pass**

Run: `node --test infra/tests/`
Expected: every infra test passes, 0 fail.

- [ ] **Step 5: Commit**

```bash
git add infra/scripts/live_check.mjs infra/tests/live_check.test.mjs
git commit -m "Foundation: live checks for locks, spare addresses, www redirect, media headers"
```

---

### Task 7: Wrangler configs, media files, CI and deploy workflows, Dependabot, PR template

**Files:**
- Create: `infra/wrangler.production.json`, `infra/wrangler.staging.json`, `infra/wrangler.media.json`, `infra/media/public/_headers`, `infra/media/public/healthcheck.txt`, `.github/workflows/ci.yml`, `.github/workflows/deploy-staging.yml`, `.github/workflows/deploy-production.yml`, `.github/workflows/live-check.yml`, `.github/workflows/rollback.yml`, `.github/dependabot.yml`, `.github/pull_request_template.md`

**Interfaces:**
- Consumes: the CLIs from Tasks 2–6; `npm run build` from Task 1.
- Produces:
  - required check names `tests`, `build (staging)`, `build (production)`, `data-only` (used by Task 8's branch protection);
  - workflow names `deploy-staging` and `deploy-production` (watched by `live-check`).

- [ ] **Step 1: Wrangler configs**

Paths are relative to each config file. `compatibility_date` is the day this task runs.

`infra/wrangler.production.json`:
```json
{
  "name": "indicharts",
  "compatibility_date": "2026-12-19",
  "workers_dev": false,
  "preview_urls": false,
  "assets": { "directory": "../site/dist", "html_handling": "auto-trailing-slash", "not_found_handling": "404-page" },
  "routes": [{ "pattern": "indicharts.com", "custom_domain": true }]
}
```
`infra/wrangler.staging.json`:
```json
{
  "name": "indicharts-staging",
  "compatibility_date": "2026-12-19",
  "workers_dev": false,
  "preview_urls": false,
  "assets": { "directory": "../site/dist", "html_handling": "auto-trailing-slash", "not_found_handling": "404-page" },
  "routes": [{ "pattern": "staging.indicharts.com", "custom_domain": true }]
}
```
`infra/wrangler.media.json`:
```json
{
  "name": "indicharts-media",
  "compatibility_date": "2026-12-19",
  "workers_dev": false,
  "preview_urls": false,
  "assets": { "directory": "./media/public", "not_found_handling": "none" },
  "routes": [{ "pattern": "media.indicharts.com", "custom_domain": true }]
}
```
Run: `node infra/scripts/env_guard.mjs configs infra/wrangler.*.json`
Expected: `env-guard: configs OK`.

Run: `cd site && npx wrangler deploy --dry-run -c ../infra/wrangler.staging.json`
Expected: a dry-run summary with no "unknown key" warning for `preview_urls`. If Wrangler warns that `preview_urls` is unknown, stop: the spec's Cloudflare facts need re-checking.

- [ ] **Step 2: Media files**

`infra/media/public/_headers`:
```
/*
  Cache-Control: public, max-age=31536000, immutable
  X-Content-Type-Options: nosniff
/*.csv
  X-Robots-Tag: noindex
/*.json
  X-Robots-Tag: noindex
```
`infra/media/public/healthcheck.txt`:
```
ok
```

- [ ] **Step 3: Look up action SHAs**

For each action, run the command and use the SHA it prints. The tag is the latest release.
```bash
for a in actions/checkout actions/setup-node astral-sh/setup-uv; do
  t=$(GH_TOKEN=$(gh auth token -u byangomaaa) gh api repos/$a/releases/latest --jq .tag_name)
  s=$(git ls-remote https://github.com/$a "refs/tags/$t^{}" "refs/tags/$t" | head -1 | cut -f1)
  echo "$a@$s # $t"
done
```
Put the three `owner/repo@sha # tag` strings where the workflows below say `CHECKOUT`, `SETUP_NODE` and `SETUP_UV`. Write them literally, e.g. `uses: actions/checkout@<40-hex> # v6.0.1`. No unresolved names may remain. Check: `grep -nE "uses: [^@]+@(CHECKOUT|SETUP_NODE|SETUP_UV)" .github/workflows/*.yml` prints nothing.

- [ ] **Step 4: CI workflow**

`.github/workflows/ci.yml`:
```yaml
name: ci
on:
  pull_request:
    branches: [staging, main]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.event.pull_request.number }}
  cancel-in-progress: true
jobs:
  tests:
    runs-on: ubuntu-24.04
    steps:
      - uses: CHECKOUT
      - uses: SETUP_NODE
        with: { node-version-file: .nvmrc }
      - uses: SETUP_UV
      - name: Pipeline tests and lint
        working-directory: pipeline
        run: uv sync --locked && uv run ruff check src tests && uv run pytest
      - name: Infra script tests
        run: node --test infra/tests/
      - name: Calculator tests (prototype)
        run: node --test site/prototype/tests/calc.test.mjs
  build:
    runs-on: ubuntu-24.04
    strategy:
      matrix:
        env: [staging, production]
    steps:
      - uses: CHECKOUT
      - uses: SETUP_NODE
        with: { node-version-file: .nvmrc, cache: npm, cache-dependency-path: site/package-lock.json }
      - run: npm ci
        working-directory: site
      - run: npm run build
        working-directory: site
      - run: node infra/scripts/finalize.mjs site/dist ${{ matrix.env }}
      - run: node infra/scripts/env_guard.mjs build site/dist ${{ matrix.env }}
      - run: node infra/scripts/env_guard.mjs configs infra/wrangler.production.json infra/wrangler.staging.json infra/wrangler.media.json
      - run: node infra/scripts/budget.mjs site/dist
  data-only:
    runs-on: ubuntu-24.04
    steps:
      - uses: CHECKOUT
        with: { fetch-depth: 0 }
      - name: Robot PRs may change data/ only
        env:
          BASE: ${{ github.event.pull_request.base.sha }}
          HEAD: ${{ github.event.pull_request.head.sha }}
          BRANCH: ${{ github.event.pull_request.head.ref }}
        run: git diff --name-only "$BASE...$HEAD" | node infra/scripts/data_only.mjs "$BRANCH"
```

- [ ] **Step 5: Deploy workflows**

`.github/workflows/deploy-staging.yml`:
```yaml
name: deploy-staging
on:
  push:
    branches: [staging]
permissions:
  contents: read
concurrency:
  group: deploy-staging
  cancel-in-progress: false
jobs:
  deploy:
    runs-on: ubuntu-24.04
    steps:
      - uses: CHECKOUT
      - uses: SETUP_NODE
        with: { node-version-file: .nvmrc, cache: npm, cache-dependency-path: site/package-lock.json }
      - run: npm ci
        working-directory: site
      - run: npm run build
        working-directory: site
      - run: node infra/scripts/finalize.mjs site/dist staging
      - run: node infra/scripts/env_guard.mjs build site/dist staging
      - run: node infra/scripts/env_guard.mjs configs infra/wrangler.staging.json
      - run: node infra/scripts/budget.mjs site/dist
      - name: Deploy indicharts-staging
        working-directory: site
        env:
          CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          CLOUDFLARE_ACCOUNT_ID: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
        run: npx wrangler deploy -c ../infra/wrangler.staging.json
```

`.github/workflows/deploy-production.yml`:
```yaml
name: deploy-production
on:
  push:
    branches: [main]
permissions:
  contents: read
concurrency:
  group: deploy-production
  cancel-in-progress: false
jobs:
  deploy:
    runs-on: ubuntu-24.04
    steps:
      - uses: CHECKOUT
      - uses: SETUP_NODE
        with: { node-version-file: .nvmrc, cache: npm, cache-dependency-path: site/package-lock.json }
      - run: npm ci
        working-directory: site
      - run: npm run build
        working-directory: site
      - run: node infra/scripts/finalize.mjs site/dist production
      - run: node infra/scripts/env_guard.mjs build site/dist production
      - run: node infra/scripts/env_guard.mjs configs infra/wrangler.production.json infra/wrangler.media.json
      - run: node infra/scripts/budget.mjs site/dist
      - name: Deploy indicharts-media
        working-directory: site
        env:
          CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          CLOUDFLARE_ACCOUNT_ID: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
        run: npx wrangler deploy -c ../infra/wrangler.media.json
      - name: Deploy indicharts
        working-directory: site
        env:
          CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          CLOUDFLARE_ACCOUNT_ID: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
        run: npx wrangler deploy -c ../infra/wrangler.production.json
```

`.github/workflows/live-check.yml`:
```yaml
name: live-check
on:
  workflow_run:
    workflows: [deploy-staging, deploy-production]
    types: [completed]
  schedule:
    - cron: "17 3 * * *"
  workflow_dispatch:
    inputs:
      production_locked:
        description: "Expect production to be locked (true until Launch)"
        required: false
        default: ""
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-24.04
    steps:
      - uses: CHECKOUT
      - uses: SETUP_NODE
        with: { node-version-file: .nvmrc }
      - name: Live checks
        env:
          PRODUCTION_LOCKED: ${{ inputs.production_locked || vars.PRODUCTION_LOCKED }}
          WORKERS_SUBDOMAIN: ${{ vars.WORKERS_SUBDOMAIN }}
        run: node infra/scripts/live_check.mjs
```
`vars.PRODUCTION_LOCKED` (`true`) and `vars.WORKERS_SUBDOMAIN` are repository variables set in Task 8. They're not secrets.

`.github/workflows/rollback.yml`: manual only, using the same limited token, so no broad login on the Mac is needed.
```yaml
name: rollback
on:
  workflow_dispatch:
    inputs:
      worker:
        description: "Worker to roll back to its previous version"
        required: true
        type: choice
        options: [indicharts-staging, indicharts, indicharts-media]
      reason:
        description: "Why (kept in the Cloudflare deployment message)"
        required: true
permissions:
  contents: read
jobs:
  rollback:
    runs-on: ubuntu-24.04
    steps:
      - uses: CHECKOUT
      - uses: SETUP_NODE
        with: { node-version-file: .nvmrc, cache: npm, cache-dependency-path: site/package-lock.json }
      - run: npm ci
        working-directory: site
      - name: Roll back
        working-directory: site
        env:
          CLOUDFLARE_API_TOKEN: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          CLOUDFLARE_ACCOUNT_ID: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
          WORKER: ${{ inputs.worker }}
          REASON: ${{ inputs.reason }}
        run: npx wrangler rollback --name "$WORKER" --message "$REASON"
```
A rollback changes only what Cloudflare serves, not git. The fix-forward is always a normal PR.

- [ ] **Step 6: Dependabot and PR template**

`.github/dependabot.yml`:
```yaml
version: 2
updates:
  - package-ecosystem: npm
    directory: /site
    schedule: { interval: weekly }
    groups: { site: { patterns: ["*"] } }
  - package-ecosystem: uv
    directory: /pipeline
    schedule: { interval: weekly }
    groups: { pipeline: { patterns: ["*"] } }
  - package-ecosystem: github-actions
    directory: /
    schedule: { interval: weekly }
    groups: { actions: { patterns: ["*"] } }
```
`.github/pull_request_template.md`:
```markdown
## What changes

## How it was checked

- [ ] Tests run locally (`node --test infra/tests/`, pipeline `uv run pytest`; prototype Python tests if the prototype changed)
- [ ] No secrets, raw data, Survey of India files or `pipeline/manual/**` data files in the diff
```

- [ ] **Step 7: Lint the workflows locally and commit**

Run: `python3 -c "import yaml,glob; [yaml.safe_load(open(f)) for f in glob.glob('.github/**/*.yml', recursive=True)]; print('yaml ok')"`
Expected: `yaml ok`. If PyYAML is missing, run `uv run --with pyyaml python -c "…same…"`.

```bash
git add infra/wrangler.*.json infra/media .github
git commit -m "Foundation: Wrangler configs, media host files, CI, deploy and live-check workflows"
```

---

### Task 8: Owner setup on Cloudflare and GitHub, first deploys, branch protection

This task is mostly the owner's dashboard steps plus Claude's `gh` commands. It's tested by the deploys and the live check.

**Files:**
- Create: `docs/runbook.md` (the owner steps below, kept for the future)
- Modify: `docs/costs.md` (limits checked 2026-12-19 for Workers static assets)

**Interfaces:**
- Consumes: the workflows from Task 7.
- Produces:
  - secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`;
  - variables `PRODUCTION_LOCKED=true` and `WORKERS_SUBDOMAIN`;
  - protected `staging` and `main` branches.

- [ ] **Step 1: Write `docs/runbook.md` with these owner steps** (Claude also walks the owner through them in chat, one at a time)

1. **Two-factor login.**
   - Cloudflare: profile → Authentication → Two-factor.
   - GitHub: Settings → Password and authentication.
   - Save the backup codes somewhere outside this Mac.
2. **Zero Trust.** Cloudflare dashboard → Zero Trust → choose a team name (e.g. `indicharts`) → Free plan. If it asks for a card, stop and decide; the fallback is in the spec.
3. **Access applications.** Zero Trust → Access → Applications → Add → Self-hosted, twice:
   - `staging.indicharts.com`;
   - `indicharts.com`.

   Each gets the policy "Allow", Include → Emails → the owner's address, and session length 24 hours. The login method is the One-time PIN.
4. **`www` record and redirect.**
   - DNS → Add record: `AAAA`, name `www`, `100::`, Proxied.
   - Rules → Redirect Rules → Create:
     - when hostname equals `www.indicharts.com`;
     - dynamic target `concat("https://indicharts.com", http.request.uri.path)`;
     - status 301;
     - preserve query string on.
5. **Zone settings for indicharts.com.**
   - SSL/TLS → Edge Certificates → Always Use HTTPS on.
   - DNS → Settings → DNSSEC on (Cloudflare Registrar completes it automatically).
   - Security → Bots: Bot Fight Mode off, "Block AI bots" off, managed robots.txt off.
6. **API token.** My Profile → API Tokens → Create Token → Custom:
   - permissions: Account › Workers Scripts › Edit, and Zone › Workers Routes › Edit;
   - Account Resources: this account only;
   - Zone Resources: Specific zone › indicharts.com;
   - no IP filter, no expiry.

   Copy the token once.
7. **GitHub secrets.** Repo → Settings → Secrets and variables → Actions → New repository secret:
   - `CLOUDFLARE_API_TOKEN` (the token);
   - `CLOUDFLARE_ACCOUNT_ID` (Cloudflare dashboard → Account home → the account ID).
8. **Workers subdomain.** Workers & Pages → Overview → right panel "Subdomain" (the `*.workers.dev` name). Tell Claude this value; it isn't a secret.

- [ ] **Step 2: Claude sets the repository variables and safeguards** (after the owner's steps 1–8)

```bash
export GH_TOKEN=$(gh auth token -u byangomaaa); R=byangomaaa/indiaincharts
gh variable set PRODUCTION_LOCKED --repo $R --body true
gh variable set WORKERS_SUBDOMAIN --repo $R --body "<value the owner gave>"
gh api -X PUT repos/$R/vulnerability-alerts
gh api -X PUT repos/$R/automated-security-fixes
gh api -X PATCH repos/$R --input - <<'JSON'
{"allow_auto_merge": true, "delete_branch_on_merge": true,
 "security_and_analysis": {"secret_scanning": {"status": "enabled"}, "secret_scanning_push_protection": {"status": "enabled"}}}
JSON
gh api repos/$R --jq '.security_and_analysis'
```
Expected: the last command shows `secret_scanning` and `secret_scanning_push_protection` with `"status": "enabled"`. This is ruling 4's proof.

- [ ] **Step 3: First pull request → `staging`**

Push `feature/phase1-foundation` and open a PR into `staging`. Expected: `tests`, `build (staging)`, `build (production)` and `data-only` all go green. The owner merges.

Expected after the merge:
- `deploy-staging` succeeds;
- `live-check` runs and fails only on the production, `www` and media checks, because nothing is deployed there yet.

If `wrangler deploy` fails for lack of a permission, apply ruling 5: the owner adds the one permission named in the error, scoped to the `indicharts.com` zone, and Claude records it in `docs/decisions.md`. Then re-run the job.

- [ ] **Step 4: Promote to `main`**

Open the PR `staging` → `main`. The owner merges.

Expected:
- `deploy-production` deploys the media project and production;
- `live-check` passes all 7 checks: both sites locked, `www` 301, media immutable, three spare addresses not serving our content.

- [ ] **Step 5: Branch protection** (now that the check names exist)

```bash
export GH_TOKEN=$(gh auth token -u byangomaaa); R=byangomaaa/indiaincharts
for B in staging main; do
gh api -X PUT repos/$R/branches/$B/protection --input - <<'JSON'
{"required_status_checks": {"strict": true, "contexts": ["tests", "build (staging)", "build (production)", "data-only"]},
 "enforce_admins": true,
 "required_pull_request_reviews": null,
 "restrictions": null,
 "allow_force_pushes": false,
 "allow_deletions": false,
 "required_linear_history": false}
JSON
done
gh api repos/$R/branches/main/protection --jq '{checks: .required_status_checks.contexts, admins: .enforce_admins.enabled}'
```
Expected: the four checks are listed, and `admins: true`.

A pull request is still required, because GitHub's protection blocks direct pushes once status checks are required and admins are enforced. Step 6 of Task 9 proves it.

- [ ] **Step 6: Update `docs/costs.md` and commit**

In `docs/costs.md`, replace the Cloudflare Pages free-tier row with:
```markdown
| Cloudflare Workers static assets | Static asset requests free and unlimited; 20,000 files per Worker version; 25 MiB per file; 100 `_headers` rules; 2,000 + 100 redirects; Worker code (none used) 100,000 requests/day | File count as pages grow (media moves to R2 at ~15,000) | 3 projects, no Worker code |
| Cloudflare Zero Trust (Access) | Free for up to 50 users | More than 50 people needing staging | 1 user |
```
Update "Limits last checked" to `2026-12-19`.

```bash
git add docs/runbook.md docs/costs.md
git commit -m "Foundation: runbook for Cloudflare and GitHub set-up; free limits for Workers and Access"
```
These go in through the next PR, which follows the same route as Step 3.

---

### Task 9: Prove every check fails once, prove a rollback, update the records

**Files:**
- Modify: `CLAUDE.md` (§4 Hosting/Preview URLs lines, §11 table and CI-check line, Current status), `tasks/todo.md` (Foundation review section)

Each failure proof runs on a throwaway branch `proof/<check>`. A draft PR into `staging` shows the red check. Then the PR is closed and the branch deleted, and nothing is merged. Record each proof (check name, PR number, red run URL) in `tasks/todo.md`.

- [ ] **Step 1: `tests` fails.** On `proof/tests`, change `pipeline/tests/test_smoke.py` so it asserts `"0.0.0"`. Open a draft PR. Expected: `tests` is red.
- [ ] **Step 2: `build` fails.** On `proof/build`, add `---\nconst = ;\n---` at the top of `site/src/pages/index.astro`. Expected: both `build` jobs are red at `npm run build`.
- [ ] **Step 3: `env-guard` fails, in two ways.**
  - On `proof/env-guard`, add `<a href="https://staging.indicharts.com/">x</a>` to the page body. Expected: `build (production)` is red at `env_guard … build`, and `build (staging)` stays green.
  - On `proof/config`, set `"workers_dev": true` in `infra/wrangler.media.json`. Expected: both `build` jobs are red at `env_guard … configs`.
- [ ] **Step 4: `budget` fails.** On `proof/budget`, add `site/src/pages/big.astro` with a `<p>` holding 100,000 `x` characters, written as a single literal line. Expected: both `build` jobs are red at `budget`, naming `big/index.html`.
- [ ] **Step 5: `data-only` fails.** Create branch `data/proof` with a one-line change to `README.md`. Open a draft PR. Expected: `data-only` is red, naming `README.md`.
- [ ] **Step 6: Direct push refused.** Run `git push origin HEAD:staging` with any local commit. Expected: rejected with "protected branch". Do the same for `main`.
- [ ] **Step 7: `live-check` fails.** Run the workflow manually with `production_locked=false`:
  `GH_TOKEN=$(gh auth token -u byangomaaa) gh workflow run live-check --repo byangomaaa/indiaincharts -f production_locked=false`.
  Expected: red, with `indicharts.com/: expected 200, got 302`. The owner gets GitHub's failure email; ask them to confirm it arrived.
- [ ] **Step 8: Rollback.**
  1. On a feature branch, change the staging page's `<p>` text to `Rollback test`, and merge it through the normal PR into `staging`. The owner checks through Access that the text shows.
  2. Run `GH_TOKEN=$(gh auth token -u byangomaaa) gh workflow run rollback --repo byangomaaa/indiaincharts -f worker=indicharts-staging -f reason="Foundation rollback proof"`.
  3. Expected: the run is green, and the owner sees the previous text again.
  4. Revert the text change through a normal PR, so git and staging match again.
- [ ] **Step 9: Update the records**
  - **CLAUDE.md:**
    - §4 "Hosting" now reads: Cloudflare Workers static assets, three projects (`indicharts`, `indicharts-staging`, `indicharts-media`); GitHub Actions deploys after the checks pass; `workers.dev` and preview URLs off.
    - §4 "Preview URLs" becomes: spare addresses are off in config, guarded by `env-guard`, and confirmed daily by `live-check`.
    - §11:
      - staging and production URLs: `staging.indicharts.com` and `indicharts.com`;
      - production is locked with Access until Launch;
      - CI checks are the four required checks plus `live-check`;
      - the `pages.dev` lines are replaced by the `workers.dev` rule.
    - Current status: Foundation done, with date; next is part 2 (Data pipeline) spec.
  - **`tasks/todo.md`:** a "Phase 1 part 1 Foundation — review" section with the proof table from Steps 1–8.

```bash
git add CLAUDE.md tasks/todo.md
git commit -m "Foundation done: every check proven to fail once, rollback proven; records updated"
```
Open the PR into `staging`, then `staging` → `main`, and the owner merges both. After the merge into `main`, the post-deploy `live-check` must be green.

---

## Self-review against the spec

- **§1 Environments:**
  - three projects and their addresses: Task 7 Step 1;
  - `www` redirect: Task 8 Step 1.4, checked by `live_check`;
  - media headers: Task 7 Step 2, checked by `checkMedia`;
  - staging media behind the lock: the staging project serves `site/dist`, including a future `/media/`, under Access;
  - spare addresses: configs + `env_guard configs` + `checkNotOurs`.
- **§2 Code flow:**
  - branch protection: Task 8 Step 5;
  - data-only rule: Task 5 + ci.yml;
  - deploys only from Actions: Task 7, with no Cloudflare Git connection made anywhere;
  - rollback: Task 9 Step 8.
- **§3 Layout and tools:** Task 1, `/infra` for configs; pinned versions in Task 1 and Task 7 Step 3.
- **§4 CI checks:**
  - `tests`, `build`, `budget`, `env-guard` and `data-only` are in ci.yml;
  - `secrets` is the repository setting (Task 8 Step 2);
  - `live-check` is Task 6 + live-check.yml;
  - fail-once proofs are Task 9.
  - Deviation: the 83 Python prototype tests are not in CI (ruling 1).
- **§5 Security:** headers in Task 2; zone settings in Task 8 Step 1.5; token scope in Task 8 Step 1.6; Dependabot and secret scanning in Tasks 7 and 8.
- **§6 Alerts and cost:** GitHub failure email, proven in Task 9 Step 7; costs in Task 8 Step 6.
- **§7 Owner steps:** Task 8 Step 1. Deviation: dashboard settings are done by the owner (ruling 3).
- **§8 Done when:** covered by Task 8 Steps 3–5 and Task 9.
