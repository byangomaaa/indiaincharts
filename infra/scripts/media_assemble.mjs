// Assembles the folder the media Worker deploys (infra/wrangler.media.json assets.directory), so that a production
// deploy never drops a file that a page, a share or an embed pointed at in the last 90 days.
//
//   node infra/scripts/media_assemble.mjs <fresh media build> <static folder> <out>
//   (deploy-production: site/.media infra/media/public infra/media/out)
//
// out = the fresh build (site/scripts/media.ts) + every file of the live manifest that the fresh build no longer has
// and that was last served at most KEEP_DAYS days ago (fetched from the live media site) + the static folder
// (_headers, healthcheck.txt; copied last, so they are always exactly those files) + manifest.json for both.
// Manifest entries: {first_served, last_served, current}. A fresh file is current, last served today and keeps its live
// first_served; a kept file is written without `current` and keeps both dates, except that one marked current in the
// live manifest (it was current until this deploy) is last served today. An entry without last_served (a manifest from before this field) counts by first_served.
// The live manifest is https://media.indicharts.com/manifest.json. A 404 means a first deploy only when the owner has
// set MEDIA_FIRST_DEPLOY=1 by hand; the flag with a live manifest, or any other failure, exits 1, so old files are
// never dropped by accident (a forgotten flag plus a later 404, say after a media rollback, would drop them all).
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

export const MEDIA_HOST = "https://media.indicharts.com";
export const KEEP_DAYS = 90;
export const USER_AGENT = "IndiCharts-deploy (+https://indicharts.com)";
export const TIMEOUT_MS = 30000;
const DAY = /^\d{4}-\d{2}-\d{2}$/;

// Whole days from a YYYY-MM-DD date to another.
export function ageDays(from, to) {
  for (const d of [from, to]) if (!DAY.test(d ?? "") || Number.isNaN(Date.parse(`${d}T00:00:00Z`))) throw new Error(`not a served date (YYYY-MM-DD): "${d}"`);
  return Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / 86400000);
}

// A manifest name that stays inside out/: relative, forward slashes, no "..", "." or empty parts.
export function safeName(name) {
  const parts = typeof name === "string" ? name.split("/") : [];
  if (!parts.length || name.includes("\\") || name.startsWith("/") || parts.some((p) => p === "" || p === "." || p === ".."))
    throw new Error(`unsafe media file name in the live manifest: ${JSON.stringify(name)}`);
  return name;
}

// Hashed names ({prefix}/{id}.{h8}.{ext}) must carry the first 8 hex characters of their bytes' SHA-256.
function checkHash(name, bytes) {
  const m = /\.([0-9a-f]{8})\.[a-z0-9]+$/.exec(name);
  if (m && createHash("sha256").update(bytes).digest("hex").slice(0, 8) !== m[1])
    throw new Error(`fetched ${name} does not match its name (wrong bytes from the live media site)`);
}

const manifestFiles = (m, where) => {
  if (!m || typeof m.files !== "object" || m.files === null || Array.isArray(m.files)) throw new Error(`${where}: not a media manifest ({"files": {...}})`);
  return m.files;
};

export async function assemble({ fresh, staticDir, out, liveManifest, fetchFile, today, keepDays = KEEP_DAYS, firstDeploy = false }) {
  if (liveManifest === null && !firstDeploy) throw new Error("live manifest missing: refusing to drop old media files");
  const freshFiles = manifestFiles(JSON.parse(readFileSync(join(fresh, "manifest.json"), "utf8")), `${fresh}/manifest.json`);
  const liveFiles = liveManifest === null ? {} : manifestFiles(liveManifest, "live manifest");
  // Every live name is checked before anything is written or fetched.
  // A live file missing from the fresh build was current until today if the live manifest marks it `current: true`
  // (every fresh entry is written with it): it is last served today, so a gap of more than keepDays between deploys
  // drops nothing that pages pointed at until now. Any other live file keeps its last_served and is never re-stamped,
  // so a replaced file expires keepDays after the deploy that replaced it. A live manifest from before `current`
  // (no entry has it) falls back to the old rule: entries whose last_served is the newest are the current ones.
  const entries = Object.values(liveFiles);
  const legacy = !entries.some((v) => v?.current === true);
  const newest = legacy ? entries.map((v) => v?.last_served).filter(Boolean).sort().at(-1) : undefined;
  if (newest) ageDays(newest, today);   // a malformed newest date fails here, as any other would
  const wasCurrent = (v) => v?.current === true || (legacy && newest !== undefined && v?.last_served === newest);
  const old = Object.entries(liveFiles).filter(([name]) => !(safeName(name) in freshFiles))
    .map(([name, v]) => [name, wasCurrent(v) ? { ...v, last_served: today } : v]);
  const keep = old.filter(([, v]) => ageDays(v?.last_served ?? v?.first_served, today) <= keepDays);

  rmSync(out, { recursive: true, force: true });
  mkdirSync(out, { recursive: true });
  cpSync(fresh, out, { recursive: true });
  const manifest = {};
  for (const [name, v] of Object.entries(freshFiles))
    manifest[name] = { first_served: liveFiles[name]?.first_served ?? v.first_served, last_served: today, current: true };
  for (const [name, v] of keep) {
    const bytes = await fetchFile(name);
    checkHash(name, bytes);
    mkdirSync(dirname(join(out, name)), { recursive: true });
    writeFileSync(join(out, name), bytes);
    manifest[name] = v.last_served ? { first_served: v.first_served, last_served: v.last_served } : { first_served: v.first_served };
  }
  cpSync(staticDir, out, { recursive: true });
  const sorted = Object.fromEntries(Object.keys(manifest).sort().map((n) => [n, manifest[n]]));
  writeFileSync(join(out, "manifest.json"), JSON.stringify({ files: sorted }, null, 1) + "\n");
  return { kept: keep.length, added: Object.keys(freshFiles).filter((n) => !(n in liveFiles)).length };
}

const request = (fetchImpl, url) =>
  fetchImpl(url, { headers: { "user-agent": USER_AGENT }, signal: AbortSignal.timeout(TIMEOUT_MS), redirect: "error" });

// Whether a deploy is the first one, from the live manifest's HTTP status and the hand-set flag. Only a 404 with the
// flag is; a 200 without the flag is a normal deploy; everything else stops the deploy.
export function decideFirstDeploy({ status, flag }) {
  const url = `${MEDIA_HOST}/manifest.json`;
  if (status === 404 && flag) return true;
  if (status === 404) throw new Error(`${url}: 404. If this is the first media deploy, set the repository variable MEDIA_FIRST_DEPLOY=1 for it (then remove it)`);
  if (status === 200 && flag)
    throw new Error(`${url}: the live manifest exists, so this is not a first deploy: remove the repository variable MEDIA_FIRST_DEPLOY, then run the deploy again`);
  if (status === 200) return false;
  throw new Error(`${url}: HTTP ${status}`);
}

// The live manifest, or null on a first deploy (decideFirstDeploy). Anything else that is not a manifest throws.
export async function readLiveManifest(fetchImpl = fetch, env = process.env) {
  const url = `${MEDIA_HOST}/manifest.json`;
  const r = await request(fetchImpl, url);
  if (decideFirstDeploy({ status: r.status, flag: env.MEDIA_FIRST_DEPLOY === "1" })) return { liveManifest: null, firstDeploy: true };
  let m;
  try {
    m = JSON.parse(await r.text());
  } catch {
    throw new Error(`${url}: not JSON, so not a media manifest`);
  }
  manifestFiles(m, url);
  return { liveManifest: m, firstDeploy: false };
}

export async function fetchLive(name, fetchImpl = fetch) {
  const url = `${MEDIA_HOST}/${safeName(name)}`;
  const r = await request(fetchImpl, url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return new Uint8Array(await r.arrayBuffer());
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [fresh, staticDir, out] = process.argv.slice(2);
  if (!out) {
    console.error("usage: node infra/scripts/media_assemble.mjs <fresh media build> <static folder> <out>");
    process.exit(2);
  }
  try {
    for (const d of [fresh, staticDir]) if (!existsSync(d)) throw new Error(`${d} not found`);
    const { liveManifest, firstDeploy } = await readLiveManifest();
    const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());
    const r = await assemble({ fresh, staticDir, out, liveManifest, firstDeploy, fetchFile: (n) => fetchLive(n), today });
    console.log(`media_assemble: ${out} has the fresh build (${r.added} new files), ${r.kept} kept from the live site` +
      (firstDeploy ? " (first deploy: no live manifest)" : ""));
  } catch (e) {
    console.error(`media_assemble: ${e.message}`);
    process.exit(1);
  }
}
