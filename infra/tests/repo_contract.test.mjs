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

// Workflow text -> [{name, text, steps: [step text]}], one entry per job (two-space job keys under "jobs:", steps
// starting at "      - ").
const WORKFLOWS = ["ci", "deploy-staging", "deploy-production", "data-refresh", "data-promote", "live-check", "rollback"];
const workflow = (name) => read(`.github/workflows/${name}.yml`);
function jobs(text) {
  const body = text.slice(text.indexOf("\njobs:\n") + "\njobs:\n".length);
  return body.split(/^(?=  [\w-]+:\s*$)/m).filter((j) => j.trim()).map((j) => {
    const name = /^  ([\w-]+):/.exec(j)[1];
    const at = j.search(/^    steps:$/m);
    return { name, text: j, head: j.slice(0, at), steps: j.slice(at).split(/^(?=      - )/m).slice(1) };
  });
}
const FACTS = "uv run indicharts-pipeline facts --out ../site/.facts";

test("every workflow that runs npm run build sets INDICHARTS_ENV on it and runs the facts step first", () => {
  let builds = 0;
  for (const wf of WORKFLOWS) {
    for (const job of jobs(workflow(wf))) {
      job.steps.forEach((step, i) => {
        if (!/npm run build/.test(step)) return;
        builds++;
        const where = `${wf} / ${job.name}`;
        assert.match(step, /INDICHARTS_ENV: \$\{\{ matrix\.env \}\}|INDICHARTS_ENV: (staging|production)\b/, `${where}: build step sets INDICHARTS_ENV`);
        const facts = job.steps.findIndex((s) => s.includes(FACTS));
        assert.ok(facts >= 0 && facts < i, `${where}: facts step comes before the build`);
        assert.match(job.steps[facts], /working-directory: pipeline/, `${where}: facts runs in pipeline/`);
        assert.match(job.steps[facts], /uv sync --locked/, `${where}: facts runs after uv sync --locked`);
        assert.ok(job.steps.slice(0, facts).some((s) => /astral-sh\/setup-uv@/.test(s)), `${where}: setup-uv before facts`);
      });
    }
  }
  assert.equal(builds, 4, "ci build (matrix), ci pages, deploy-staging, deploy-production");
});

test("ci: each build job runs page checks after finalize, then the env-gated Node tests for its environment", () => {
  const build = jobs(workflow("ci")).find((j) => j.name === "build");
  const at = (re) => build.steps.findIndex((s) => re.test(s));
  const finalize = at(/finalize\.mjs site\/dist \$\{\{ matrix\.env \}\}/);
  const checks = at(/node infra\/scripts\/page_checks\.mjs site\/dist site\/\.media \$\{\{ matrix\.env \}\}/);
  const tests = at(/INDICHARTS_ENV=\$\{\{ matrix\.env \}\} node --test site\/tests\/ infra\/tests\//);
  assert.ok(finalize > at(/npm run build/) && checks > finalize && tests > finalize, `${finalize} ${checks} ${tests}`);
});

test("ci has a pages job: staging build, browser checks, report uploaded even when a check fails", () => {
  const pages = jobs(workflow("ci")).find((j) => j.name === "pages");
  assert.ok(pages, "ci.yml has a job named pages");
  assert.match(pages.head, /runs-on: ubuntu-24\.04/);
  const s = pages.steps.join("");
  const order = [/INDICHARTS_ENV: staging/, /finalize\.mjs site\/dist staging/, /npx playwright install --with-deps chromium/,
    /npm run check:browser/, /actions\/upload-artifact@/];
  let last = -1;
  for (const re of order) {
    const i = s.search(re);
    assert.ok(i > last, `${re} in order`);
    last = i;
  }
  const upload = pages.steps.find((x) => /actions\/upload-artifact@/.test(x));
  assert.match(upload, /if: always\(\)/);
  assert.match(upload, /path: site\/browser-report\//);
});

test("deploy-production: checks, then media_assemble, then the media deploy, then the page deploy", () => {
  const steps = jobs(workflow("deploy-production"))[0].steps;
  const at = (re) => steps.findIndex((s) => re.test(s));
  const order = [
    at(/npm run build/), at(/finalize\.mjs site\/dist production/), at(/env_guard\.mjs build site\/dist production/),
    at(/budget\.mjs site\/dist/), at(/page_checks\.mjs site\/dist site\/\.media production/),
    at(/media_assemble\.mjs site\/\.media infra\/media\/public infra\/media\/out/),
    at(/wrangler deploy -c \.\.\/infra\/wrangler\.media\.json/), at(/wrangler deploy -c \.\.\/infra\/wrangler\.production\.json/),
  ];
  assert.ok(order.every((v, i) => v >= 0 && (i === 0 || v > order[i - 1])), order.join(" "));
  // No step may carry on after a failure (pages must never point at media that did not deploy), except the two IndexNow
  // steps: a search engine that does not answer never stops a release.
  assert.doesNotMatch(workflow("deploy-production"), /if: always\(\)/);
  assert.deepEqual(steps.flatMap((s, i) => (/continue-on-error/.test(s) ? [i] : [])), [at(/indexnow\.mjs before/), at(/indexnow\.mjs announce/)]);
  assert.match(steps[at(/media_assemble/)], /MEDIA_FIRST_DEPLOY: \$\{\{ vars\.MEDIA_FIRST_DEPLOY \}\}/);
});

test("deploy-staging: checks before the deploy", () => {
  const steps = jobs(workflow("deploy-staging"))[0].steps;
  const at = (re) => steps.findIndex((s) => re.test(s));
  const order = [at(/npm run build/), at(/finalize\.mjs site\/dist staging/), at(/env_guard\.mjs build site\/dist staging/),
    at(/budget\.mjs site\/dist/), at(/page_checks\.mjs site\/dist site\/\.media staging/), at(/wrangler deploy -c \.\.\/infra\/wrangler\.staging\.json/)];
  assert.ok(order.every((v, i) => v >= 0 && (i === 0 || v > order[i - 1])), order.join(" "));
});

test("the media Worker serves the assembled folder, which git ignores", () => {
  assert.equal(JSON.parse(read("infra/wrangler.media.json")).assets.directory, "./media/out");
  assert.match(read(".gitignore"), /^infra\/media\/out\/$/m);
});

test("every action in every workflow is pinned to a full commit SHA", () => {
  for (const wf of WORKFLOWS) {
    const uses = workflow(wf).match(/^\s+(?:- )?uses: .*$/gm) ?? [];
    assert.ok(uses.length, wf);
    for (const u of uses) assert.match(u, /uses: [\w.-]+\/[\w.\/-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$/, `${wf}: ${u.trim()}`);
  }
});

test("every job that runs the site tests installs the site packages first (npm ci in site/, npm cache keyed on its lock)", () => {
  let runs = 0;
  for (const wf of WORKFLOWS) {
    for (const job of jobs(workflow(wf))) {
      const i = job.steps.findIndex((s) => /node --test [^\n]*site\/tests\//.test(s));
      if (i < 0) continue;
      runs++;
      const where = `${wf} / ${job.name}`;
      const ci = job.steps.findIndex((s) => /npm ci/.test(s) && /working-directory: site\s*$/m.test(s));
      assert.ok(ci >= 0 && ci < i, `${where}: npm ci in site/ before the site tests`);
      const node = job.steps.find((s) => /actions\/setup-node@/.test(s));
      assert.match(node, /cache: npm, cache-dependency-path: site\/package-lock\.json/, `${where}: npm cache`);
    }
  }
  assert.ok(runs >= 2, "ci tests and ci build run the site tests");
});

test("rollback: the media Worker rolls back only with a typed confirmation, checked before the rollback step", () => {
  const wf = workflow("rollback");
  assert.match(wf, /description: "[^"]*indicharts-media[^"]*404[^"]*"/, "worker description warns about media");
  const steps = jobs(wf)[0].steps;
  const guard = steps.findIndex((s) => /if: inputs\.worker == 'indicharts-media' && inputs\.confirm_media != 'indicharts-media'/.test(s));
  const roll = steps.findIndex((s) => /wrangler rollback/.test(s));
  assert.ok(guard >= 0 && guard < roll && /exit 1/.test(steps[guard]), `${guard} ${roll}`);
});
