// Reads the built site/dist (staging build) and the facts it was built from. Expected strings come from the facts,
// never literal figures: the data robot changes the numbers (Ruling P6). Structural checks stay literal.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync, mkdtempSync, cpSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { CALC } from "../src/strings/en.ts";

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const facts = (id: string) => JSON.parse(readFileSync(new URL(`../.facts/${id}.json`, import.meta.url), "utf8"));
const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const re = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

const on = process.env.INDICHARTS_ENV === "staging"
  ? {} : { skip: "INDICHARTS_ENV is not staging: these tests read a staging build of site/dist" };

const content = () => JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8"))
  .pages.filter((p: { kind: string }) => p.kind !== "site") as { kind: string; page_id: string; path: string }[];

// The first release has 35 content pages, then the two state-wise tables; the income pages come in batches (pipeline income.RELEASED).
const income = () => content().filter((p) => p.kind === "income").length;

test("every content page exists", on, () => {
  const pages = content();
  assert.equal(pages.length, 38 + income());
  for (const p of pages) assert.ok(existsSync(new URL(p.path.slice(1) + "index.html", dist)), p.path);
});

test("Maharashtra answer, figure and red state", on, () => {
  const h = page("/economy/gsdp/maharashtra/");
  const f = facts("gsdp-maharashtra");
  assert.match(h, /<h1[^>]*>GDP of Maharashtra<\/h1>/);
  assert.match(h, new RegExp(`<strong>${re(esc(f.answer.figure))}</strong>`));
  const svg = h.match(/<svg[^>]*class="indiamap[\s\S]*?<\/svg>/)![0];
  const mine = f.map.units.find((u: { mine: boolean }) => u.mine);
  assert.ok(svg.includes(`<g class="st mine"><title>${esc(mine.title)}</title>`), "own unit drawn red inside the map");
  assert.doesNotMatch(h, /\sstyle="/);
});

test("Assam credits RBI with its publication date and the note", on, () => {
  const h = page("/economy/gsdp/assam/");
  const f = facts("gsdp-assam");
  const rbi = f.sources.find((s: string) => s.includes("RBI, Handbook of Statistics on Indian States"));
  assert.ok(rbi, "the facts name the RBI source");
  assert.match(rbi, /\(tables? [\d, and]+\), published \d{1,2} \w+ \d{4}/);
  assert.ok(h.includes(esc(rbi)), rbi);
  for (const n of f.notes) assert.ok(h.includes(esc("Note: " + n)), n);
  assert.doesNotMatch(h, /href="https?:\/\/[^"]*rbi\.org\.in/);
});

test("Haryana and Jammu and Kashmir show their facts notes", on, () => {
  for (const id of ["gsdp-haryana", "gsdp-jammu-and-kashmir"]) {
    const f = facts(id);
    assert.ok(f.notes.length > 0, `${id} has notes`);
    const h = page(f.path);
    for (const n of f.notes) assert.ok(h.includes(esc("Note: " + n)), n);
  }
});

// Map labels: on a state page the own unit's label sits on the red fill (class hl); on a ranking page the leader's.
const labelRe = (t: { x: number; y: number; text: string }, cls: string) =>
  new RegExp(`<text class="${cls}" x="${t.x}" y="${t.y}">${re(esc(t.text))}</text>`);
test("state map: the own state's label is hl, the national leader's is not", on, () => {
  const f = facts("gsdp-arunachal-pradesh");
  const h = page(f.path);
  const l = f.map.layers[0];
  const mine = f.map.units.find((u: { mine: boolean }) => u.mine).geo;
  assert.notEqual(l.lead, mine);
  assert.ok(l.labels[mine], "Arunachal has a label");
  assert.match(h, labelRe(l.labels[mine], "hl"));
  assert.ok(l.labels[l.lead], "the leader has a label");
  assert.doesNotMatch(h, labelRe(l.labels[l.lead], "hl"));
  assert.match(h, labelRe(l.labels[l.lead], `b${l.bins[l.lead]}`));
  assert.equal((h.match(/<text class="hl"/g) ?? []).length, 1);
});
test("ranking map: each measure's leader label is hl", on, () => {
  const f = facts("richest-state");
  const h = page(f.path);
  for (const l of f.map.layers) if (l.labels[l.lead]) assert.match(h, labelRe(l.labels[l.lead], "hl"), l.key);
});

test("staging shows ad boxes, two on a state page (the first in-content space and the sidebar carry the Pulse promo)", on, () => {
  // Classes as share.js reads them (.ad.in; the promo .promo.in) so its menu avoids the boxes (tests/promo.test.ts).
  const n = (p: string) => (page(p).match(/class="ad in"/g) ?? []).length;
  assert.equal(n("/economy/gsdp/goa/"), 2);
  assert.equal(n("/economy/richest-state/"), 1);
  assert.equal(n("/economy/poorest-state/"), 1);
  assert.equal(n("/tools/inflation-calculator/"), 0);
  assert.match(page("/economy/gsdp/goa/"), /<div class="promo side"/);
  assert.doesNotMatch(page("/economy/gsdp/goa/"), /ad-in|ad-side|class="ad side"/);
});

test("calculator works without script: default result in HTML", on, () => {
  const h = page("/tools/inflation-calculator/");
  assert.match(h, /<output[^>]*>₹[\d,]+\.\d\d<\/output>/);
  assert.ok(h.includes(`>${esc(facts("inflation-calculator").default.value_str)}</output>`));
  assert.ok(h.includes(`<p class="cerr" role="alert" data-load="${esc(CALC.loadErr)}" hidden></p>`), "load error label");
});

test("the map is never cropped: all units and disputed areas are drawn, one SVG per page", on, () => {
  for (const id of ["gsdp-maharashtra", "richest-state", "poorest-state"]) {
    const f = facts(id);
    const h = page(f.path);
    const n = f.map.units.length + f.map.disputed.length;
    assert.equal((h.match(/<svg[^>]*class="indiamap/g) ?? []).length, 1, id);
    assert.equal((h.match(/<(g|a href="[^"]+") class="st[ "]/g) ?? []).length, n, id);   // a unit with a page is a link (Task 19)
    for (const u of f.map.units) assert.ok(h.includes(`<title>${esc(u.title)}</title>`), u.title);
  }
});

test("content pages keep the security policy: no style attribute, no inline script but JSON-LD, no on* handler", on, () => {
  for (const p of content()) {
    const h = page(p.path);
    assert.doesNotMatch(h, /\sstyle="/, p.path);
    assert.doesNotMatch(h, /\son[a-z]+=/i, p.path);
    for (const m of h.matchAll(/<script\b([^>]*)>/g)) assert.match(m[1], /\bsrc="|type="application\/ld\+json"/, p.path);
  }
});

test("each page loads only its own scripts (promo.js where the Pulse promo shows)", on, () => {
  const js = (h: string) => [...h.matchAll(/<script[^>]*src="([^"]+)"/g)].map((m) => m[1]).sort();
  assert.deepEqual(js(page("/economy/gsdp/goa/")), ["/js/promo.js", "/js/share.js", "/js/sort.js", "/js/theme.js"]);
  assert.deepEqual(js(page("/economy/poorest-state/")), ["/js/promo.js", "/js/share.js", "/js/sort.js", "/js/theme.js"]);
  assert.deepEqual(js(page("/tools/inflation-calculator/")), ["/js/calc.js", "/js/promo.js", "/js/share.js", "/js/sort.js", "/js/theme.js"]);
  assert.deepEqual(js(page("/privacy/")), ["/js/theme.js"]);
  assert.ok(existsSync(new URL("tools/inflation-calculator/cpi.json", dist)));
});

test("ranking pages render the texts legend of each measure", on, () => {
  const f = facts("richest-state");
  const h = page(f.path);
  for (const m of f.measures) {
    const lg = f.texts.legend[m.key];
    assert.ok(h.includes(`<p>${esc(lg.h)}</p>`), lg.h);
    for (const it of lg.items) assert.ok(h.includes(esc(it)), it);
  }
});

// ---------- home, site pages and the embed page (Task 11) ----------
const SITE_PAGES = ["/about/", "/contact/", "/methodology/", "/corrections/", "/privacy/", "/terms/"];
const siteFacts = () => JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8"));
const visible = (h: string) => h.replace(/<(script|style|svg)\b[\s\S]*?<\/\1>/g, " ").replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, " ");
const ld = (h: string) => [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((m) => JSON.parse(m[1]));
const types = (h: string) => ld(h).flatMap((o) => (o["@graph"] ?? [o]).map((n: { "@type": string }) => n["@type"])).sort();

test("home: H1, three answers, calculator link, links to every GDP, ranking and calculator page", on, () => {
  const h = page("/");
  const s = siteFacts();
  assert.match(h, /<h1[^>]*>Indian state statistics, charted<\/h1>/);
  for (const a of s.home.answers) {
    assert.ok(h.includes(esc(a.figure)), a.figure);
    assert.ok(h.includes(esc(a.name)), a.name);
    assert.ok(h.includes(`href="${a.path}"`), a.path);
  }
  const hrefs = new Set([...h.matchAll(/href="([^"]+)"/g)].map((m) => m[1]));
  for (const p of content()) if (p.kind !== "income") assert.ok(hrefs.has(p.path), `home links ${p.path}`);  // income pages: from their GDP page
  assert.ok(hrefs.has("/tools/inflation-calculator/"));
});

test("home map: all units and disputed areas drawn, a link on each unit that has a page, none on the others", on, () => {
  const h = page("/");
  const m = siteFacts().home.map;
  const svg = h.match(/<svg[^>]*class="indiamap[\s\S]*?<\/svg>/)![0];
  assert.equal(m.units.length, 36);
  assert.equal((svg.match(/<g class="st[ "]/g) ?? []).length, m.units.length + m.disputed.length);
  const linked = m.units.filter((u: { path: string | null }) => u.path);
  assert.equal(linked.length, 32);
  assert.equal(new Set([...svg.matchAll(/<a href="([^"]+)"/g)].map((a) => a[1])).size, linked.length);
  assert.doesNotMatch(svg, /<a href="[^"]*"><g class="st \w+"><title>(Ladakh|Nagaland|Lakshadweep|Dadra and Nagar Haveli and Daman and Diu)<\/title>/);
  for (const u of m.units) {
    if (u.path) assert.ok(svg.includes(`<a href="${u.path}"`), u.name);
    assert.ok(svg.includes(`<title>${esc(u.name)}</title>`), u.name);
  }
  assert.equal((h.match(/<ul class="plist">[\s\S]*?<\/ul>/)![0].match(/<a href=/g) ?? []).length, 32);
  assert.doesNotMatch(svg, /\sstyle=/);
});

test("ad slots: none on home (its one space carries the Pulse promo), none on any site page", on, () => {
  assert.equal((page("/").match(/class="ad in"/g) ?? []).length, 0);
  for (const p of SITE_PAGES) assert.doesNotMatch(page(p), /class="ad[ "]/, p);
});

test("About, Contact, Corrections wording", on, () => {
  assert.match(visible(page("/about/")), /IndiCharts is an independent project by Byangomaaa\. It turns published Indian government statistics into charts, tables and short summaries, with the source of every figure\./);
  assert.ok(page("/about/").includes('href="/methodology/"'));
  const c = page("/contact/");
  assert.ok(c.includes('<a href="mailto:contact@indicharts.com">contact@indicharts.com</a>'));
  assert.match(visible(c), /Email: contact@indicharts\.com/);
  assert.match(visible(c), /Report a data error: GitHub issue form/);
  const issue = "https://github.com/byangomaaa/indiaincharts/issues/new?template=data-error.yml";
  assert.ok(c.includes(`href="${issue}"`));
  const k = page("/corrections/");
  if (siteFacts().corrections.length === 0) assert.match(k, /No corrections so far\./);
  assert.ok(k.includes(`href="${issue}"`) && k.includes('href="mailto:contact@indicharts.com"'));
});

test("the word official appears on no built page, in text or in meta tags", on, () => {
  for (const p of ["/", ...SITE_PAGES, ...content().map((c) => c.path), "/embed/"])
    assert.doesNotMatch(readFileSync(new URL(p.slice(1) + "index.html", dist), "utf8"), /\bofficial\b/i, p);
});

test("home figures carry their credit and the count comes from the facts", on, () => {
  const h = visible(page("/"));
  const home = siteFacts().home;
  for (const a of home.answers) assert.ok(h.includes(a.caption), a.caption);
  assert.equal(home.state_count, 32);
  assert.ok(h.includes(`${home.state_count} states and union territories`));
  assert.doesNotMatch(h, /each state and union territory/);
  assert.ok(page("/").includes(`for ${home.state_count} states and union territories`), "meta and JSON-LD");
});

test("Privacy heading", on, () => assert.match(visible(page("/privacy/")), /Email sent to IndiCharts/));

test("About lists one line per source, in display order", on, () => {
  const h = visible(page("/about/"));
  const mospi = facts("richest-state").sources[0], rbi = facts("gsdp-assam").sources[0];
  const niti = facts("poorest-state").sources.find((x: string) => x.includes("NITI")), cpi = facts("inflation-calculator").sources[0];
  const at = [mospi, rbi, niti, cpi].map((x) => h.indexOf(x));
  assert.ok(at.every((i) => i >= 0), String(at));
  assert.deepEqual([...at].sort((a, b) => a - b), at);
  for (const x of [mospi, rbi, niti, cpi]) assert.equal(h.split(x).length - 1, 1, x);
  assert.equal((page("/about/").match(/<li>Source/g) ?? []).length, 4 + facts("gdp-base-year").sources.filter((s: string) => s.includes("(2022-23 base)")).length);
});

test("Methodology prints the MoSPI line and says the maps are drawn from Survey of India boundaries", on, () => {
  const h = visible(page("/methodology/"));
  assert.ok(h.includes(facts("richest-state").sources[0]));
  assert.match(h, /drawn from Survey of India boundaries/);
});

test("Privacy and Terms carry their required sections", on, () => {
  const p = visible(page("/privacy/"));
  assert.match(p, /Email sent to IndiCharts/);
  // the Pulse promo (2026-12-26): the house promotion is described; Google's cookies are still to come
  assert.ok(p.includes("IndiCharts shows promotions for Pulse, an app by the same maker. They are plain links and pictures served from this site: no advertising cookies, no tracking and no third-party advertising code. This section will describe Google's advertising cookies before any Google advertisement appears."));
  assert.doesNotMatch(p, /Advertising is not yet shown/);
  // visits are counted since launch (2026-12-26): the page names the cookieless tool and what it records
  assert.ok(p.includes("Visits are counted with Cloudflare Web Analytics, which sets no cookies and does not follow visitors across sites."));
  assert.doesNotMatch(p, /not counted yet/);
  const t = visible(page("/terms/"));
  for (const w of ["CC BY 4.0", "without warranty", "not endorsed", "emblems"]) assert.ok(t.toLowerCase().includes(w.toLowerCase()), w);
  // the store badges in the Pulse promo: the trademark lines from Apple's and Google's badge guidelines
  assert.ok(t.includes("App Store and the Apple logo are trademarks of Apple Inc. Google Play and the Google Play logo are trademarks of Google LLC."));
});

test("Methodology takes its figures from the facts", on, () => {
  const h = visible(page("/methodology/"));
  const calc = facts("inflation-calculator");
  assert.ok(h.includes(calc.sources[0]), "CPI source line with the link factor");
  const base = calc.method.find((r: string[]) => r[0] === "Base")[1];
  assert.ok(h.includes(base), "CPI base row");
  const assam = facts("gsdp-assam");
  assert.ok(h.includes(assam.sources[0]), "RBI source line with table numbers");
  assert.ok(h.includes(assam.method.find((r: string[]) => r[0] === "Base year")[1]));
  const niti = facts("poorest-state").sources.find((s: string) => s.includes("NITI"));
  assert.ok(h.includes(niti));
  assert.ok(h.includes("Boundaries: Survey of India"));
  assert.doesNotMatch(page("/methodology/"), /href="https?:\/\/[^"]*rbi\.org\.in/);
});

test("JSON-LD: site pages BreadcrumbList only; home adds Organization and WebSite", on, () => {
  for (const p of SITE_PAGES) assert.deepEqual(types(page(p)), ["BreadcrumbList"], p);
  assert.deepEqual(types(page("/")), ["Organization", "WebSite"]);
  const g = ld(page("/"))[0]["@graph"];
  const org = g.find((n: { "@type": string }) => n["@type"] === "Organization"), web = g.find((n: { "@type": string }) => n["@type"] === "WebSite");
  assert.ok(org["@id"]);
  assert.deepEqual(web.publisher, { "@id": org["@id"] });
  assert.ok(!("logo" in org));
});

test("every site page and the home page pass the text standard", on, () => {
  const banned: string[] = JSON.parse(readFileSync(new URL("../.facts/text-standard.json", import.meta.url), "utf8")).banned;
  for (const p of ["/", ...SITE_PAGES, "/embed/"]) {
    const html = page(p);
    const meta = [...html.matchAll(/<meta (?:name|property)="(?:description|og:description|og:title)" content="([^"]*)"/g)].map((m) => m[1]).join(" ");
    const t = visible(html) + " " + meta.replace(/&#39;|&quot;/g, "'");
    for (const w of banned) assert.doesNotMatch(t, new RegExp(`(^|[^\\w'’])${re(w)}($|[^\\w'’])`, "i"), `${p}: ${w}`);
    assert.ok(!t.includes("?"), `${p}: question mark`);
    assert.doesNotMatch(html, /\sstyle="|\son[a-z]+=/i, p);
  }
});

test("home and site pages share the brand card as og:image", on, () => {
  const media = JSON.parse(readFileSync(new URL("../.facts/media.json", import.meta.url), "utf8"));
  for (const p of ["/", "/about/"]) {
    const h = page(p);
    assert.ok(h.includes(`<meta property="og:image" content="https://staging.indicharts.com/media/${media.site.card}">`), p);
    assert.match(h, /<meta name="twitter:card" content="summary_large_image">/, p);
  }
});

test("embed page: noindex, its script, no masthead, no ad, chart and not-found targets", on, () => {
  const h = readFileSync(new URL("embed/index.html", dist), "utf8");
  assert.match(h, /<meta name="robots" content="noindex">/);
  assert.match(h, /<script src="\/js\/embed\.js"/);
  assert.match(h, /id="chart"/);
  assert.doesNotMatch(h, /<header|<footer|class="ad[ "]/);
  assert.doesNotMatch(h, /\sstyle="|\son[a-z]+=/i);
  assert.match(h, /data-media="\/media"/);
  assert.ok(visible(h).includes("Chart not found."));
});

test("data-error issue form has its three fields and label", () => {
  const y = readFileSync(new URL("../../.github/ISSUE_TEMPLATE/data-error.yml", import.meta.url), "utf8");
  assert.match(y, /labels:\s*\n?\s*-?\s*\[?\s*"?data-error/);
  for (const id of ["page_address", "what_looks_wrong", "source_checked"]) assert.ok(y.includes(`id: ${id}`), id);
});

test("embed page: fixed labels for not found and load failure, and the font face", on, () => {
  const h = readFileSync(new URL("embed/index.html", dist), "utf8");
  assert.match(h, /data-failed="The chart could not be loaded\."/);
  assert.doesNotMatch(h, /data-missing|data-home/);
  const css = [...h.matchAll(/href="([^"]+\.css)"/g)].map((m) => readFileSync(new URL(m[1].slice(1), dist), "utf8")).join("");
  assert.match(css, /@font-face\{font-family:['"]?Anek Latin/);
});

test("Corrections renders its rows from the facts", on, () => {
  const tmp = mkdtempSync(join(tmpdir(), "ic-corr-"));
  try {
    const src = fileURLToPath(new URL("../.facts/", import.meta.url));
    cpSync(src, join(tmp, "facts"), { recursive: true });
    const sf = join(tmp, "facts", "site.json");
    const site = JSON.parse(readFileSync(sf, "utf8"));
    site.corrections = [{ date: "2027-01-05", page: "/economy/richest-state/", what_changed: "Fixed a figure <b>x</b>", reason: "Typo in the source" }];
    writeFileSync(sf, JSON.stringify(site));
    execFileSync("npx", ["astro", "build"], { cwd: fileURLToPath(new URL("..", import.meta.url)), stdio: "pipe",
      env: { ...process.env, INDICHARTS_ENV: "staging", INDICHARTS_FACTS: join(tmp, "facts"), INDICHARTS_OUT: join(tmp, "dist") } });
    const h = readFileSync(join(tmp, "dist", "corrections", "index.html"), "utf8");
    assert.doesNotMatch(h, /No corrections so far/);
    assert.match(h, /<td>2027-01-05<\/td><td>\/economy\/richest-state\/<\/td><td>Fixed a figure &lt;b&gt;x&lt;\/b&gt;<\/td><td>Typo in the source<\/td>/);
    for (const c of ["Date", "Page", "What changed", "Reason"]) assert.ok(h.includes(`<th scope="col">${c}</th>`), c);
  } finally { rmSync(tmp, { recursive: true, force: true }); }
});

const mediaJson = () => JSON.parse(readFileSync(new URL("../.facts/media.json", import.meta.url), "utf8"));
const MEDIA_OUT = new URL("../.media/", import.meta.url);
const nulls = (o: unknown, at = "$"): string[] => o === null ? [at]
  : typeof o === "object" ? Object.entries(o as object).flatMap(([k, v]) => nulls(v, `${at}.${k}`)) : [];

test("content pages: og:image is the page card, JSON-LD names the CSV and the card, no null in JSON-LD", on, () => {
  const media = mediaJson();
  for (const p of content()) {
    const h = page(p.path), m = media[p.page_id];
    const card = `https://staging.indicharts.com/media/${m.card}`, csv = `https://staging.indicharts.com/media/${m.csv}`;
    assert.ok(h.includes(`<meta property="og:image" content="${card}">`), p.path);
    assert.match(h, /<meta name="twitter:card" content="summary_large_image">/, p.path);
    const blocks = ld(h);
    for (const b of blocks) assert.deepEqual(nulls(b), [], p.path);
    const ds = blocks.flatMap((o) => o["@graph"] ?? [o]).find((n: { "@type": string }) => n["@type"] === "Dataset");
    assert.equal(ds.distribution.contentUrl, csv, p.path);
    assert.equal(ds.image, card, p.path);
    for (const rel of [m.card, m.csv]) assert.ok(existsSync(new URL(rel, MEDIA_OUT)), rel);
  }
});

test("the CSV is no longer inline: the share data names the hashed CSV under the media address", on, () => {
  const media = mediaJson();
  for (const p of content()) {
    const h = page(p.path);
    assert.doesNotMatch(h, /data-csv="/, p.path);
    assert.ok(h.includes(`data-csv-url="/media/${media[p.page_id].csv}"`), p.path);
  }
});

test("state pages hand share.js the built card", on, () => {
  const media = mediaJson();
  assert.ok(page("/economy/gsdp/maharashtra/").includes(`data-card="${media["gsdp-maharashtra"].card}"`));
});

test("staging serves the media build under /media/ after finalize", on, () => {
  const d = mkdtempSync(join(tmpdir(), "fin-"));
  cpSync(fileURLToPath(dist), d, { recursive: true });
  for (const f of ["_headers", "_redirects"]) rmSync(join(d, f), { force: true });
  execFileSync(process.execPath, [fileURLToPath(new URL("../../infra/scripts/finalize.mjs", import.meta.url)), d, "staging"]);
  const media = mediaJson();
  for (const rel of [media["gsdp-goa"].card, media["gsdp-goa"].csv, media["gsdp-goa"].embed, "embed/index.json"])
    assert.ok(existsSync(join(d, "media", rel)), rel);
});

const xml = (f: string) => readFileSync(new URL(f, dist), "utf8");
const locs = (x: string) => [...x.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);

test("sitemaps: content (all but the calculator), tools 1, site 7, absolute, each with the page's lastmod; the embed page in none", on, () => {
  const pages = JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8")).pages as { kind: string; path: string; last_updated: string }[];
  assert.deepEqual(locs(xml("sitemap-index.xml")), ["content", "tools", "site"].map((n) => `https://indicharts.com/sitemap-${n}.xml`));
  const c = xml("sitemap-content.xml");
  assert.equal(locs(c).length, 37 + income());
  for (const p of pages.filter((q) => q.kind !== "calc"))
    assert.ok(c.includes(`<url><loc>https://indicharts.com${p.path}</loc><lastmod>${p.last_updated}</lastmod></url>`), p.path);
  assert.deepEqual(locs(xml("sitemap-tools.xml")), ["https://indicharts.com/tools/inflation-calculator/"]);
  assert.equal(locs(xml("sitemap-site.xml")).length, 7);
  for (const f of ["sitemap-index.xml", "sitemap-content.xml", "sitemap-tools.xml", "sitemap-site.xml"]) {
    assert.equal((xml(f).match(/<loc>/g) ?? []).length, (xml(f).match(/<lastmod>\d{4}-\d{2}-\d{2}<\/lastmod>/g) ?? []).length, f);
    assert.doesNotMatch(xml(f), /\/embed\//, f);
  }
});

test("llms.txt lists every content page under Economy and Tools", on, () => {
  const t = xml("llms.txt");
  const [, economy, tools] = t.split(/\n## /);
  assert.ok(economy.startsWith("Economy\n") && tools.startsWith("Tools\n"));
  assert.equal((economy.match(/^- \[/gm) ?? []).length, 37 + income());
  assert.equal((tools.match(/^- \[/gm) ?? []).length, 1);
  for (const p of content()) assert.ok(t.includes(`](https://indicharts.com${p.path}): `), p.path);
});
