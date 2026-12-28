// Checks every built page: required sections, the text standard, no inline code, links and JSON-LD.
// CLI: node infra/scripts/page_checks.mjs <dist> <mediaDir> <staging|production> [textStandardJson]
// The banned-word list is the pipeline's site/.facts/text-standard.json: by default found next to the dist
// directory (<dist>/../.facts/text-standard.json), or given as the optional 4th argument.
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { join, relative, resolve, dirname, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { ENVS } from "./finalize.mjs";

const MEDIA_PREFIXES = ["https://media.indicharts.com/", "https://staging.indicharts.com/media/"];
// Pages that need no inbound link: the embed page is reached from share codes, /404 by the host, /admin/ is the
// staging-only owner page and is deliberately unlinked.
const NO_INBOUND = new Set(["/embed/", "/404", "/admin/"]);

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else yield p;
  }
}

// "economy/gsdp/assam/index.html" -> "/economy/gsdp/assam/"; "404.html" -> "/404".
export function urlOf(rel) {
  const u = "/" + rel.split(sep).join("/");
  if (u.endsWith("/index.html")) return u.slice(0, -"index.html".length);
  return u.replace(/\.html$/, "");
}

// The page kind comes from the path alone.
export function kindOf(url) {
  if (/^\/economy\/(gsdp|per-capita-income)\/[^/]+\/$/.test(url) || url === "/economy/gdp-base-year/" || url === "/economy/richest-state/" || url === "/economy/poorest-state/") return "content";
  if (url === "/tools/inflation-calculator/") return "calculator";
  return "other";
}

export function sections(html, kind) {
  if (kind !== "content" && kind !== "calculator") return [];
  const problems = [];
  const need = (ok, what) => { if (!ok) problems.push(`missing ${what}`); };
  // ALLOWANCE (controller to decide): the calculator has no .answer element; its answer is the live result in #c-result.
  need(kind === "calculator" ? /\bid="c-result"/.test(html) : /class="[^"]*\banswer\b[^"]*"/.test(html), kind === "calculator" ? "#c-result (its answer)" : ".answer");
  need(/<figure\b/.test(html), "a map or chart figure");
  need(/<table\b/.test(html), "a table");
  if (kind === "content") need(/<section\b[^>]*class="[^"]*\bsummary\b[^"]*"/.test(html), "section.summary");
  need(/\bid="method"/.test(html), "#method");
  const h1 = (html.match(/<h1\b/g) ?? []).length;
  if (h1 !== 1) problems.push(`needs exactly one <h1>, found ${h1}`);
  return problems;
}

const ENTITIES = { "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&#39;": "'", "&#x27;": "'", "&apos;": "'", "&nbsp;": " " };

// Visible text: scripts, styles and the hidden embed <pre> (code, not prose) removed. Pass extra tags to drop too.
export function visibleText(html, drop = []) {
  const tags = ["script", "style", "pre", ...drop].join("|");
  return html
    .replace(new RegExp(`<(${tags})\\b[\\s\\S]*?<\\/\\1>`, "gi"), " ")
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<[^>]*>/g, " ")
    .replace(/&(?:amp|lt|gt|quot|#39|#x27|apos|nbsp);/g, (m) => ENTITIES[m])
    .replace(/\s+/g, " ");
}

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

// Banned words apply to all visible text, <summary> and <label> included; only the "?" rule exempts those two.
// Apostrophes are not word characters, so "We're" matches "we".
export function textStandard(html, banned) {
  const text = visibleText(html);
  const problems = [];
  for (const w of banned) {
    const m = new RegExp(`(?<![\\p{L}\\p{N}])${esc(w)}(?![\\p{L}\\p{N}])`, "iu").exec(text);
    if (m) problems.push(`banned word "${w}": "…${text.slice(Math.max(0, m.index - 25), m.index + w.length + 25).trim()}…"`);
  }
  if (visibleText(html, ["summary", "label"]).includes("?")) problems.push("a question mark in visible text outside <summary> and <label>");
  return problems;
}

export function inlineCode(html) {
  const problems = [];
  if (/\sstyle="/.test(html)) problems.push('inline style=" attribute');
  for (const m of html.matchAll(/<script\b([^>]*)>/gi))
    if (!/\ssrc=/i.test(m[1]) && !/type=["']application\/ld\+json["']/i.test(m[1])) problems.push("inline <script> without src");
  if (/\son[a-z]+=/i.test(html.replace(/<script\b[^>]*type="application\/ld\+json"[^>]*>[\s\S]*?<\/script>/gi, ""))) problems.push("inline event handler (on…=)");
  return problems;
}

function resolveLocal(distDir, href) {
  const path = decodeURI(href.split(/[?#]/)[0]);
  const p = join(distDir, path);
  if (path.endsWith("/")) return existsSync(join(p, "index.html")) ? join(p, "index.html") : null;
  if (existsSync(p) && statSync(p).isFile()) return p;
  return existsSync(join(p, "index.html")) ? join(p, "index.html") : null;
}

// An address in the media build -> its path inside mediaDir (null when it is not a media address).
function mediaPath(addr) {
  const prefix = [...MEDIA_PREFIXES, "/media/"].find((p) => addr.startsWith(p));
  return prefix === undefined ? null : decodeURI(addr.slice(prefix.length).split(/[?#]/)[0]);
}

const SCHEME = /^[a-z][a-z\d+.-]*:/i;  // mailto:, https:, data: ... (not a file of the site)
const ids = (html) => new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));

// pages: Map url -> html. Returns Map url -> problems.
export function links(distDir, mediaDir, pages) {
  const out = new Map();
  const add = (url, msg) => out.set(url, [...(out.get(url) ?? []), msg]);
  const checkMedia = (url, shown, addr) => {
    const rel = mediaPath(addr);
    if (rel !== null && !existsSync(join(mediaDir, rel))) add(url, `${shown}: not in the media build`);
  };
  const inbound = new Set();
  const idCache = new Map();
  const idsOf = (file, html) => idCache.get(file) ?? idCache.set(file, ids(html ?? readFileSync(file, "utf8"))).get(file);
  for (const [url, html] of pages) {
    for (const m of html.matchAll(/\s(href|src)="([^"]*)"/g)) {
      const [, attr, v] = m;
      if (v.startsWith("#")) {
        if (v.length > 1 && !idsOf(url, html).has(v.slice(1))) add(url, `${attr}="${v}": no element has that id`);
      } else if ((v.startsWith("/") && !v.startsWith("//")) || (v && !v.startsWith("//") && !SCHEME.test(v))) {
        // a site address, absolute ("/economy/gsdp/goa/") or relative to the page's own directory ("../goa/")
        const at = v.startsWith("/") ? v : (({ pathname, hash }) => pathname + hash)(new URL(v, `http://site${url}`));
        const file = resolveLocal(distDir, at);
        if (!file) { add(url, `${attr}="${v}": no such file`); continue; }
        const frag = at.split("#")[1];
        if (frag && file.endsWith(".html") && !idsOf(file, undefined).has(frag)) add(url, `${attr}="${v}": no element has id "${frag}"`);
        if (attr === "href" && file.endsWith(".html")) {
          const target = urlOf(relative(distDir, file));
          if (target !== url) inbound.add(target);
        }
      }
    }
    // Data attributes read by the share script: data-csv-url is an address; data-card is relative to the element's
    // data-media base, or else the page's first data-media.
    const pageBase = /\sdata-media="([^"]*)"/.exec(html)?.[1];
    for (const m of html.matchAll(/\sdata-csv-url="([^"]*)"/g)) checkMedia(url, m[1], m[1]);
    for (const tag of html.matchAll(/<[a-z][^>]*\sdata-card="([^"]*)"[^>]*>/g)) {
      const base = /\sdata-media="([^"]*)"/.exec(tag[0])?.[1] ?? pageBase;
      if (base === undefined) add(url, `data-card="${tag[1]}": no data-media base`);
      else checkMedia(url, `data-card="${tag[1]}"`, `${base.replace(/\/$/, "")}/${tag[1]}`);
    }
    for (const m of html.matchAll(/https:\/\/(?:media\.indicharts\.com\/|staging\.indicharts\.com\/media\/)[^"'\s<>)\\]+/g)) {
      const prefix = MEDIA_PREFIXES.find((p) => m[0].startsWith(p));
      const f = join(mediaDir, decodeURI(m[0].slice(prefix.length).split(/[?#]/)[0]));
      if (!existsSync(f)) add(url, `${m[0]}: not in the media build`);
    }
  }
  for (const url of pages.keys())
    if (!NO_INBOUND.has(url) && !inbound.has(url)) add(url, "no other page links to this page");
  return out;
}

function* jsonldBlocks(html) {
  for (const m of html.matchAll(/<script\b[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi)) yield m[1];
}

export function jsonld(html) {
  const problems = [];
  const nodes = [];
  for (const raw of jsonldBlocks(html)) {
    let data;
    try { data = JSON.parse(raw); } catch (e) { problems.push(`JSON-LD does not parse: ${e.message}`); continue; }
    const stack = [data];
    while (stack.length) {
      const n = stack.pop();
      if (Array.isArray(n)) stack.push(...n);
      else if (n && typeof n === "object") { nodes.push(n); if (n["@graph"]) stack.push(n["@graph"]); }
    }
  }
  const has = (v) => v !== undefined && v !== null && v !== "" && !(Array.isArray(v) && !v.length);
  for (const n of nodes) {
    const types = [].concat(n["@type"] ?? []);
    if (types.includes("Dataset")) {
      for (const k of ["name", "description", "creator", "temporalCoverage", "spatialCoverage", "license"])
        if (!has(n[k])) problems.push(`Dataset needs ${k}`);
      const d = [].concat(n.distribution ?? []);
      if (!d.some((x) => x && has(x.contentUrl))) problems.push("Dataset needs distribution.contentUrl");
    }
    if (types.includes("BreadcrumbList") && !(Array.isArray(n.itemListElement) && n.itemListElement.length >= 2))
      problems.push("BreadcrumbList needs itemListElement of 2 or more");
    if (types.includes("Organization")) for (const k of ["name", "url"]) if (!has(n[k])) problems.push(`Organization needs ${k}`);
  }
  return problems;
}

export function bannedWords(factsPath) {
  if (!existsSync(factsPath)) throw new Error(`text standard not found at ${factsPath} (run the pipeline facts step)`);
  return JSON.parse(readFileSync(factsPath, "utf8")).banned;
}

// Returns problem strings, each prefixed with the page's address.
export function checkSite(distDir, mediaDir, env, factsPath = join(dirname(resolve(distDir)), ".facts", "text-standard.json")) {
  if (!ENVS.includes(env)) throw new Error(`unknown environment: "${env}"`);
  const banned = bannedWords(factsPath);
  const pages = new Map();
  for (const f of walk(distDir)) if (f.endsWith(".html")) pages.set(urlOf(relative(distDir, f)), readFileSync(f, "utf8"));
  const problems = [];
  for (const [url, html] of pages)
    for (const p of [...sections(html, kindOf(url)), ...textStandard(html, banned), ...inlineCode(html), ...jsonld(html)])
      problems.push(`${url}: ${p}`);
  for (const [url, ps] of links(distDir, mediaDir, pages)) for (const p of ps) problems.push(`${url}: ${p}`);
  checkSite.lastCount = pages.size;
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [dist, media, env, facts] = process.argv.slice(2);
  const problems = facts ? checkSite(dist, media, env, facts) : checkSite(dist, media, env);
  for (const p of problems) console.error(`page_checks: ${p}`);
  console.log(`page_checks: ${checkSite.lastCount} pages, ${problems.length} problems`);
  if (problems.length) process.exit(1);
}
