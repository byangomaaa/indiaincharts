import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { assemble, ageDays, safeName, readLiveManifest, decideFirstDeploy } from "../scripts/media_assemble.mjs";

const TODAY = "2026-12-23";
const STATIC = fileURLToPath(new URL("../media/public/", import.meta.url));
const enc = new TextEncoder();

// A content-hashed name for bytes, as site/src/lib/media.ts hashName makes it.
const named = (prefix, id, ext, text) => {
  const bytes = enc.encode(text);
  return { name: `${prefix}/${id}.${createHash("sha256").update(bytes).digest("hex").slice(0, 8)}.${ext}`, bytes };
};

// A fresh media build: the given files plus manifest.json, all first served today.
function freshDir(files) {
  const dir = mkdtempSync(join(tmpdir(), "fresh-"));
  for (const f of files) {
    mkdirSync(dirname(join(dir, f.name)), { recursive: true });
    writeFileSync(join(dir, f.name), f.bytes);
  }
  mkdirSync(join(dir, "embed"), { recursive: true });
  writeFileSync(join(dir, "embed", "index.json"), "{}\n");
  const manifest = Object.fromEntries(files.map((f) => [f.name, { first_served: TODAY }]));
  writeFileSync(join(dir, "manifest.json"), JSON.stringify({ files: manifest }));
  return dir;
}

// A fake live media site: name -> bytes; records what was fetched.
function liveSite(files) {
  const fetched = [];
  const fetchFile = async (rel) => {
    fetched.push(rel);
    const f = files.find((x) => x.name === rel);
    if (!f) throw new Error(`404 ${rel}`);
    return f.bytes;
  };
  return { fetched, fetchFile };
}

const outDir = () => join(mkdtempSync(join(tmpdir(), "out-")), "out");
const manifestOf = (out) => JSON.parse(readFileSync(join(out, "manifest.json"), "utf8")).files;

const now = named("cards", "gsdp-goa", "png", "card today");
const month = named("cards", "gsdp-goa", "png", "card 30 days ago");
const old = named("csv", "gsdp-goa", "csv", "csv 120 days ago");

test("ageDays counts whole days between two dates", () => {
  assert.equal(ageDays("2026-11-23", TODAY), 30);
  assert.equal(ageDays(TODAY, TODAY), 0);
  assert.throws(() => ageDays("23-11-2026", TODAY), /served date/);
});

test("a live file last served 30 days ago is kept, one last served 120 days ago is dropped", async () => {
  const out = outDir();
  const live = { files: {
    [month.name]: { first_served: "2026-08-01", last_served: "2026-11-23" },
    [old.name]: { first_served: "2026-08-01", last_served: "2026-08-25" },
  } };
  const site = liveSite([month, old]);
  const r = await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: live, fetchFile: site.fetchFile, today: TODAY });
  assert.deepEqual(r, { kept: 1, added: 1 });
  assert.deepEqual(site.fetched, [month.name]);
  assert.deepEqual(readFileSync(join(out, month.name)), Buffer.from(month.bytes));
  assert.ok(!existsSync(join(out, old.name)));
  assert.deepEqual(manifestOf(out), {   // month was current in the live deploy (newest last_served), so served until today
    [month.name]: { first_served: "2026-08-01", last_served: TODAY },
    [now.name]: { first_served: TODAY, last_served: TODAY, current: true },
  });
});

test("after a gap of more than 90 days between deploys, a file current until today is kept, an older one is not", async () => {
  const out = outDir();
  const gone = named("csv", "gsdp-bihar", "csv", "replaced before the last deploy");
  const live = { files: {   // the live deploy was 120 days ago: old was current in it, gone was already replaced
    [old.name]: { first_served: "2026-08-01", last_served: "2026-08-25" },
    [gone.name]: { first_served: "2026-05-01", last_served: "2026-07-01" },
  } };
  const site = liveSite([old, gone]);
  const r = await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: live, fetchFile: site.fetchFile, today: TODAY });
  assert.deepEqual(r, { kept: 1, added: 1 });
  assert.deepEqual(site.fetched, [old.name]);
  assert.deepEqual(readFileSync(join(out, old.name)), Buffer.from(old.bytes));
  assert.deepEqual(manifestOf(out)[old.name], { first_served: "2026-08-01", last_served: TODAY });
  assert.ok(!existsSync(join(out, gone.name)));
});

test("a file first served 120 days ago, current in yesterday's deploy, is kept and last served today", async () => {
  const out = outDir();
  const live = { files: { [old.name]: { first_served: "2026-08-25", last_served: "2026-12-22" } } };
  const site = liveSite([old]);
  const r = await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: live, fetchFile: site.fetchFile, today: TODAY });
  assert.deepEqual(r, { kept: 1, added: 1 });
  assert.deepEqual(readFileSync(join(out, old.name)), Buffer.from(old.bytes));
  assert.deepEqual(manifestOf(out)[old.name], { first_served: "2026-08-25", last_served: TODAY });
});

test("a live entry without last_served (older manifest) is kept by its first_served", async () => {
  const out = outDir();
  const live = { files: { [month.name]: { first_served: "2026-11-23" }, [old.name]: { first_served: "2026-08-25" } } };
  const site = liveSite([month, old]);
  assert.deepEqual(await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: live, fetchFile: site.fetchFile, today: TODAY }), { kept: 1, added: 1 });
  assert.deepEqual(site.fetched, [month.name]);
  assert.deepEqual(manifestOf(out)[month.name], { first_served: "2026-11-23" });
});

test("a fresh file that is already live keeps its earlier first_served, is last served today and is not fetched", async () => {
  const out = outDir();
  const live = { files: { [now.name]: { first_served: "2026-10-01", last_served: "2026-12-01" } } };
  const site = liveSite([]);
  const r = await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: live, fetchFile: site.fetchFile, today: TODAY });
  assert.deepEqual(r, { kept: 0, added: 0 });
  assert.deepEqual(site.fetched, []);
  assert.deepEqual(manifestOf(out), { [now.name]: { first_served: "2026-10-01", last_served: TODAY, current: true } });
  assert.deepEqual(readFileSync(join(out, now.name)), Buffer.from(now.bytes));
});

test("no live manifest without firstDeploy refuses; with firstDeploy the fresh build alone is assembled", async () => {
  const args = { fresh: freshDir([now]), staticDir: STATIC, liveManifest: null, fetchFile: liveSite([]).fetchFile, today: TODAY };
  await assert.rejects(assemble({ ...args, out: outDir() }), { message: "live manifest missing: refusing to drop old media files" });
  const out = outDir();
  assert.deepEqual(await assemble({ ...args, out, firstDeploy: true }), { kept: 0, added: 1 });
  assert.deepEqual(manifestOf(out), { [now.name]: { first_served: TODAY, last_served: TODAY, current: true } });
});

test("_headers and healthcheck.txt are always in out, byte for byte from the static folder", async () => {
  for (const liveManifest of [null, { files: {} }]) {
    const out = outDir();
    await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest, firstDeploy: true, fetchFile: liveSite([]).fetchFile, today: TODAY });
    for (const f of ["_headers", "healthcheck.txt"]) assert.deepEqual(readFileSync(join(out, f)), readFileSync(join(STATIC, f)), f);
    assert.ok(existsSync(join(out, "embed", "index.json")));
  }
});

test("out is emptied first: nothing from an earlier assembly survives", async () => {
  const out = outDir();
  mkdirSync(join(out, "cards"), { recursive: true });
  writeFileSync(join(out, "cards", "stale.00000000.png"), "x");
  await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: { files: {} }, fetchFile: liveSite([]).fetchFile, today: TODAY });
  assert.ok(!existsSync(join(out, "cards", "stale.00000000.png")));
});

test("a live manifest entry that could leave out/ is refused before anything is fetched", async () => {
  for (const bad of ["../x.png", "/etc/passwd", "cards\\x.png", "cards/../../x.png", ""]) {
    const site = liveSite([]);
    const live = { files: { [bad]: { first_served: TODAY } } };
    await assert.rejects(
      assemble({ fresh: freshDir([now]), staticDir: STATIC, out: outDir(), liveManifest: live, fetchFile: site.fetchFile, today: TODAY }),
      /unsafe media file name/, JSON.stringify(bad));
    assert.deepEqual(site.fetched, []);
  }
  assert.equal(safeName("cards/gsdp-goa.1234abcd.png"), "cards/gsdp-goa.1234abcd.png");
});

test("fetched bytes must match the hash in their name", async () => {
  const live = { files: { [month.name]: { first_served: "2026-11-23" } } };
  const wrong = { name: month.name, bytes: enc.encode("an error page") };
  await assert.rejects(
    assemble({ fresh: freshDir([now]), staticDir: STATIC, out: outDir(), liveManifest: live, fetchFile: liveSite([wrong]).fetchFile, today: TODAY }),
    /does not match its name/);
});

test("a failed fetch of a kept file fails the assembly", async () => {
  const live = { files: { [month.name]: { first_served: "2026-11-23" } } };
  await assert.rejects(
    assemble({ fresh: freshDir([now]), staticDir: STATIC, out: outDir(), liveManifest: live, fetchFile: liveSite([]).fetchFile, today: TODAY }),
    /404/);
});

// A fake fetch answering the manifest request with one status and body.
const answer = (status, body = "") => async (url, opts) => {
  assert.equal(url, "https://media.indicharts.com/manifest.json");
  assert.match(opts.headers["user-agent"], /^IndiCharts-deploy \(\+https:\/\/indicharts\.com\)$/);
  assert.ok(opts.signal, "a timeout signal");
  return new Response(body, { status });
};

test("decideFirstDeploy: 404 is a first deploy only with the flag; the flag with a live manifest is refused", () => {
  assert.equal(decideFirstDeploy({ status: 200, flag: false }), false);
  assert.equal(decideFirstDeploy({ status: 404, flag: true }), true);
  assert.throws(() => decideFirstDeploy({ status: 404, flag: false }), /404.*set the repository variable MEDIA_FIRST_DEPLOY=1/);
  assert.throws(() => decideFirstDeploy({ status: 200, flag: true }), /live manifest exists.*remove the repository variable MEDIA_FIRST_DEPLOY/);
  for (const status of [301, 403, 500, 503]) for (const flag of [true, false])
    assert.throws(() => decideFirstDeploy({ status, flag }), new RegExp(`HTTP ${status}`));
});

test("readLiveManifest: 200 gives the manifest; 404 is a first deploy only with MEDIA_FIRST_DEPLOY=1", async () => {
  const live = { files: { [now.name]: { first_served: TODAY } } };
  assert.deepEqual(await readLiveManifest(answer(200, JSON.stringify(live)), {}), { liveManifest: live, firstDeploy: false });
  assert.deepEqual(await readLiveManifest(answer(404), { MEDIA_FIRST_DEPLOY: "1" }), { liveManifest: null, firstDeploy: true });
  await assert.rejects(readLiveManifest(answer(404), {}), /404.*MEDIA_FIRST_DEPLOY=1/);
  await assert.rejects(readLiveManifest(answer(404), { MEDIA_FIRST_DEPLOY: "true" }), /404/);
  await assert.rejects(readLiveManifest(answer(500), { MEDIA_FIRST_DEPLOY: "1" }), /500/);
  await assert.rejects(readLiveManifest(answer(200, JSON.stringify(live)), { MEDIA_FIRST_DEPLOY: "1" }), /remove the repository variable MEDIA_FIRST_DEPLOY/);
  await assert.rejects(readLiveManifest(answer(200, "<html>"), {}), /manifest/);
  await assert.rejects(readLiveManifest(answer(200, "{}"), {}), /manifest/);
  await assert.rejects(readLiveManifest(async () => { throw new Error("network down"); }, { MEDIA_FIRST_DEPLOY: "1" }), /network down/);
});

// Chains assemble() over several deploys: each deploy reads the manifest and files the previous one wrote.
const dayN = (n) => new Date(Date.UTC(2026, 0, 1) + n * 86400000).toISOString().slice(0, 10);
async function chain(plan) {
  let live = null, prev = null;
  const results = [];
  for (const [day, files] of plan) {
    const out = outDir();
    const fetchFile = async (rel) => new Uint8Array(readFileSync(join(prev, rel)));
    await assemble({ fresh: freshDir(files), staticDir: STATIC, out, liveManifest: live, firstDeploy: live === null, fetchFile, today: dayN(day) });
    live = { files: manifestOf(out) };
    prev = out;
    results.push({ day, out, files: live.files });
  }
  return results;
}

test("a file replaced on day 1 is kept until 90 days after day 1, then dropped, however many deploys follow", async () => {
  const a = named("cards", "gsdp-goa", "png", "card A");
  const b = named("cards", "gsdp-goa", "png", "card B");
  const r = await chain([[0, [a]], [1, [b]], [30, [b]], [91, [b]], [95, [b]], [200, [b]]]);
  const at = (day) => r.find((x) => x.day === day);
  assert.equal(at(1).files[a.name].last_served, dayN(1));
  assert.equal(at(30).files[a.name].last_served, dayN(1));   // not re-stamped by later deploys
  assert.ok(existsSync(join(at(91).out, a.name)));           // exactly 90 days after day 1: kept
  assert.ok(!(a.name in at(95).files) && !existsSync(join(at(95).out, a.name)));
  assert.ok(!(a.name in at(200).files));
  assert.deepEqual(at(200).files[b.name], { first_served: at(1).files[b.name].first_served, last_served: dayN(200), current: true });
  assert.equal(at(30).files[a.name].current, undefined);   // kept entries are written without current
});

test("after a 120-day gap, a file current until the previous deploy and replaced today is kept, last served today", async () => {
  const a = named("cards", "gsdp-goa", "png", "card A");
  const b = named("cards", "gsdp-goa", "png", "card B");
  const r = await chain([[0, [a]], [120, [b]], [200, [b]], [211, [b]]]);
  assert.equal(r[1].files[a.name].last_served, dayN(120));
  assert.ok(a.name in r[2].files);                            // 80 days after day 120
  assert.ok(!(a.name in r[3].files));                         // 91 days after day 120
});

test("a live manifest from before `current` falls back to the newest-last_served rule only when no entry has current", async () => {
  const out = outDir();
  const live = { files: {
    [month.name]: { first_served: "2026-08-01", last_served: "2026-12-22", current: true },
    [old.name]: { first_served: "2026-08-01", last_served: "2026-12-22" },   // equals the newest, but a manifest with current ignores that rule
  } };
  await assemble({ fresh: freshDir([now]), staticDir: STATIC, out, liveManifest: live, fetchFile: liveSite([month, old]).fetchFile, today: TODAY });
  assert.deepEqual(manifestOf(out)[month.name], { first_served: "2026-08-01", last_served: TODAY });
  assert.deepEqual(manifestOf(out)[old.name], { first_served: "2026-08-01", last_served: "2026-12-22" });
});
