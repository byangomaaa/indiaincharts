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
    let p;
    try { p = await RUN[name](url, f, extra); }
    catch (e) { p = `${url}: request failed (${e.cause?.code || e.message})`; }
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
