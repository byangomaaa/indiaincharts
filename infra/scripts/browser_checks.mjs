// Browser checks of the built staging site (Task 15): Playwright for layout, the live security policy and the share
// menu; Lighthouse for LCP and CLS.
//
//   node infra/scripts/browser_checks.mjs site/dist [report folder, default browser-report]
//   (cd site && npm run check:browser)
//
// Serves {dist} on 127.0.0.1:4173 with the headers from {dist}/_headers (so the CSP is tested live) and /media/ from
// {dist}/media (finalize.mjs copies the media build there for staging). On each page in PAGES:
//   - at 360 x 740, 390 x 844 and 1280 x 800: no sideways scroll (document and every table);
//   - state pages at 390 x 844 and 360 x 740: the red state (.indiamap .mine) ends above the 84 px anchor ad band;
//   - no console error, failed request or CSP violation during load, one click on a share button (download) and one
//     on the download menu item that draws the 1080 x 1350 image (it must arrive as a download);
//   - at 1280: a click on the theme switch flips <html data-theme> and keeps it in localStorage across a reload;
//   - full page height and a full-page screenshot.
// At 1280, home and /about/ (no rail) make <main> the full content column, starting at the content pages' left edge;
// ranking pages keep the stand within HERO_GAP_MAX of the answer; the home map is shaded (five fills or more) and its
// brightest state fill is not lighter than the page text in dark mode (system setting and switch). On the ranking
// pages at both phone widths every bar value stays on one line inside its row. Any failed request is an error,
// /favicon.ico included (owner review 2026-12-23).
// Internal links (Task 19, LINK_CHECKS): at 1280 a link's text colour (a map unit: its outline) changes on hover and
// a click opens the linked page; on a touch phone (390) a first tap on a map state shows its figure and keeps the
// page, a second tap on the same state opens its page. Keyboard focus on a map state (home, no share.js; Maharashtra,
// share.js) shows a ring: the browser's outline, or the ring share.js draws.
// Lighthouse runs RUNS times per page (mobile preset, simulated throttling, performance only); the best LCP and the
// best CLS must be under LIMITS. Report folder: {page}-{width}.png, heights.json, lighthouse.json (each run with its
// LCP element and a summary of the request chain, so a miss can be diagnosed).
// Design polish (2026-12-24, moreChecks): on the ranking pages (MORE_PAGES) at 390 and 1280 the table lists MORE_ROWS
// rows and a visible "Show all {n} states and UTs" button (n: the table's rows), from the first paint: measured right
// at DOMContentLoaded, and with sort.js blocked (the clipping is HTML and CSS); a click shows every row with
// aria-expanded=true and "Show fewer"; a column sort while expanded keeps every row; a second click goes back to 10
// rows. With JavaScript off every row shows and the button does not. The year table on YEAR_PAGE keeps every row
// under YEAR_ROW_MAX at 1280 (growth beside the value) and does not scroll sideways at YEAR_WIDTHS.
// Share pictures (fix round 1, pictureChecks): on PICTURE_PAGES every picture share.js draws (each figure, each measure,
// each of PICTURE_SIZES) is drawn through the download menu with the canvas calls recorded (DRAW_PROBE): no two text
// lines overlap, no rule (a fill 3 px thin or less) or chart image crosses a text line, a chart image has a height,
// and no text leaves the image.
// Pulse promo (2026-12-26, promoChecks): on PROMO_PAGES at PROMO_WIDTHS, in light and dark, every visible promo box
// has its reserved size (promoSize: in-content 300 px high below 640 px, 280 px from 640; sidebar 300 x 600), no line
// of its wording is wider than its line or ends past the box, nothing ends below or right of the box, and the page
// does not scroll sideways. The sizes are minimums (fix round 2): on PROMO_FIT_PAGES at PROMO_FIT (320 px, and 360 px
// with 115 % text), on a touch screen of no known store (both badges) and on a desktop, the box may grow but its call
// to action stays inside it. On a state page each of STORE_DEVICES shows only its call to action, in the in-content
// promo and, where the rail shows (desktop, iPad at 1180 px), in the sidebar promo: a desktop the website button, an
// iPhone or iPad the App Store badge, an Android phone the Google Play badge; with the promo scrolled into view no
// layout shift is recorded (hiding a badge must not move anything).
// Exit 1 on any failure, after the reports are written.
import { createRequire } from "node:module";
import { createServer } from "node:net";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { serve } from "./static_server.mjs";
import { builtName } from "./design_shots.mjs";
import { S, showAll } from "../../site/src/strings/en.ts";

export const PORT = 4173;
export const PAGES = [
  { path: "/economy/gsdp/maharashtra/", state: true, share: true },
  { path: "/economy/gsdp/assam/", state: true, share: true },
  { path: "/economy/per-capita-income/bihar/", state: true, share: true },
  { path: "/economy/richest-state/", state: false, share: true },
  { path: "/economy/poorest-state/", state: false, share: true },
  { path: "/economy/gsdp/ranking/", state: false, share: true },
  { path: "/economy/per-capita-income/ranking/", state: false, share: true },
  { path: "/economy/gdp-base-year/", state: false, share: true },
  { path: "/tools/inflation-calculator/", state: false, share: true },
  { path: "/", state: false, share: false },
];
// Pages without a rail: at 1280 their <main> must be the full content column (one column from 1000 px).
export const LAYOUT = ["/", "/about/"];
export const WIDTHS = [
  { width: 360, height: 740 },
  { width: 390, height: 844 },
  { width: 1280, height: 800 },
];
export const PHONES = [
  { width: 390, height: 844 },
  { width: 360, height: 740 },
];
export const DESKTOP = 1280;
export const SHARE_WIDTH = 390;
export const ANCHOR_BAND = 84;
export const HERO_GAP_MAX = 32;  // the hero's row gap (28 px) and rounding
export const RANKING = ["/economy/richest-state/", "/economy/poorest-state/"];
export const LIMITS = { lcp: 1800, cls: 0.05 };
export const MORE_PAGES = RANKING;
export const MORE_ROWS = 10;
export const YEAR_PAGE = "/economy/gsdp/maharashtra/";
export const YEAR_ROW_MAX = 50;  // tallest year-table row at 1280: 46.1 px on one line; 66.2 px stacked (before 2026-12-24)
export const YEAR_WIDTHS = [640, 768, 1024];
// The longest credits (MoSPI and RBI on the state pages; two sources on the ranking pages) and both ranking measures.
export const PICTURE_PAGES = [
  { path: "/economy/gsdp/maharashtra/" }, { path: "/economy/gsdp/assam/" }, { path: "/economy/per-capita-income/bihar/" },
  { path: "/economy/richest-state/" }, { path: "/economy/poorest-state/" },
  { path: "/economy/gsdp/ranking/" }, { path: "/economy/per-capita-income/ranking/" }, { path: "/economy/gdp-base-year/" },
];
export const PICTURE_SIZES = ["1200x675", "1080x1350", "1080x1920"];
export const RUNS = 3;

// Pulse promo checks (promoChecks).
export const PROMO_PAGES = ["/economy/gsdp/maharashtra/", "/economy/richest-state/", "/"];
export const PROMO_WIDTHS = [360, 390, 1280];
export const PROMO_SCHEMES = ["light", "dark"];
export const promoSize = (kind, width) => (kind === "side" ? { h: 600, w: 300 } : { h: width < 640 ? 300 : 280 });
// Fix round 2: the reserved heights are minimums; these widths and text sizes may grow a box, never cut its content.
export const PROMO_FIT = [{ width: 320, text: 1 }, { width: 360, text: 1.15 }];
export const PROMO_FIT_PAGES = ["/economy/gsdp/andaman-and-nicobar-islands/", "/economy/gsdp/maharashtra/", "/economy/richest-state/"];
// The staging-only preview of every variant in both kinds: each at its reserved size on a desktop and on a touch
// screen with both badges (the tallest sidebar call to action).
export const PROMO_PREVIEW = "/admin/promo/";
// m: one promo box as promoBoxes measures it ({kind, v, h, w, right, bottom, contentBottom, contentRight, lines:
// [{text, sw, cw, right}]}); grow: the box may be taller than its reserved height (PROMO_FIT), not shorter.
export function promoProblems(label, width, m, { grow = false } = {}) {
  const out = [], want = promoSize(m.kind, width), l = `${label}: ${m.kind} promo ${m.v}`;
  if (grow ? m.h < want.h : m.h !== want.h) out.push(`${l} is ${m.h} px high, ${grow ? "under" : "not"} ${want.h}`);
  if (want.w && m.w !== want.w) out.push(`${l} is ${m.w} px wide, not ${want.w}`);
  for (const x of m.lines) {
    if (x.sw > x.cw) out.push(`${l}: "${x.text}" overflows its line (${x.sw} > ${x.cw})`);
    if (x.right > m.right) out.push(`${l}: "${x.text}" ends at ${x.right}, past the box (${m.right})`);
  }
  if (m.contentBottom > m.bottom) out.push(`${l}: content ends at ${m.contentBottom}, below the box (${m.bottom})`);
  if (m.contentRight > m.right) out.push(`${l}: content ends at ${m.contentRight}, right of the box (${m.right})`);
  return out;
}
// Devices for the call to action (Playwright device descriptors; null: a desktop browser, mouse and no touch).
export const STORE_DEVICES = [
  { name: "desktop", device: null, want: { web: true, ios: false, play: false } },
  { name: "iPhone", device: "iPhone 13", want: { web: false, ios: true, play: false } },
  { name: "Android", device: "Pixel 7", want: { web: false, ios: false, play: true } },
  // fix round 2: an iPad in landscape shows the rail; its sidebar promo shows the App Store badge too
  { name: "iPad", side: true, want: { web: false, ios: true, play: false }, device: {
    viewport: { width: 1180, height: 820 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2,
    userAgent: "Mozilla/5.0 (iPad; CPU OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1" } },
];
// A touch screen of no known store (neither Apple nor Android): both badges, the widest call to action.
const TOUCH_UNKNOWN = { hasTouch: true, isMobile: true, userAgent: "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36" };
const CTA = { web: "website button", ios: "App Store badge", play: "Google Play badge" };
export function storeProblems(label, device, seen) {
  const want = STORE_DEVICES.find((d) => d.name === device).want;
  return Object.keys(CTA).filter((k) => seen[k] !== want[k]).map((k) => `${label} (${device}): the ${CTA[k]} ${seen[k] ? "shows" : "does not show"}`);
}

// One check per kind of new link: a map unit on a state page, a state name in the ranking table.
export const LINK_CHECKS = [
  { path: "/economy/gsdp/maharashtra/", what: "map state", sel: ".indiamap a.st[href]", touch: true },
  { path: "/economy/richest-state/", what: "table name", sel: "#data-table tbody th a[href]", touch: false },
];

export const navProblem = (label, want, got) => {
  const at = new URL(got).pathname;
  return at === want ? null : `${label}: opened ${at}, not ${want}`;
};

// rest, hover: {color, line} (computed color and text-decoration-line) of one link; link: the computed --link.
export function hoverProblem(label, rest, hover, link) {
  if (!/underline/.test(rest.line)) return `${label}: no underline at rest (phones have no hover)`;
  if (rest.color === hover.color) return `${label}: the same colour at rest and on hover (${rest.color})`;
  if (link && hover.color !== link) return `${label}: hover colour ${hover.color} is not --link (${link})`;
  return null;
}

// f: the focused map state's computed outline style and width, and whether share.js drew its ring (.hov).
export function focusProblem(label, f) {
  if (f.drawn || (f.outline !== "none" && parseFloat(f.width) > 0)) return null;
  return `${label}: no visible focus ring on a keyboard-focused map state`;
}
export const FOCUS_PAGES = ["/", "/economy/gsdp/maharashtra/"];

// s: {rows, visible, button: {visible, text, expanded}} of the ranking table; phase: collapsed, expanded or nojs.
export function moreProblems(label, phase, s) {
  const out = [], l = `${label} (${phase})`, rows = phase === "collapsed" ? MORE_ROWS : s.rows;
  if (s.visible !== rows) out.push(`${l}: ${s.visible} rows visible, not ${rows}`);
  if (phase === "nojs") {
    if (s.button.visible) out.push(`${l}: the button shows without JavaScript`);
    return out;
  }
  if (!s.button.visible) out.push(`${l}: the Show all button is not visible`);
  const text = phase === "collapsed" ? showAll(s.rows) : S.showFewer, expanded = phase === "collapsed" ? "false" : "true";
  if (s.button.text !== text) out.push(`${l}: button reads "${s.button.text}", not "${text}"`);
  if (s.button.expanded !== expanded) out.push(`${l}: aria-expanded is ${s.button.expanded}, not ${expanded}`);
  return out;
}

export const yearRowProblem = (label, h) =>
  h > YEAR_ROW_MAX ? `${label}: the year table's tallest row is ${h} px (at most ${YEAR_ROW_MAX})` : null;

// items: [{kind: "text" | "rule" | "image", t, l, r, top, bottom}] drawn on one W x H picture. An overlap must exceed 1 px both ways.
export function overlapProblems(label, items, W, H) {
  const out = [], hit = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
  const texts = items.filter((i) => i.kind === "text"), rules = items.filter((i) => i.kind === "rule");
  for (const a of texts) if (a.l < -1 || a.top < -1 || a.r > W + 1 || a.bottom > H + 1) out.push(`${label}: "${a.t}" leaves the ${W} x ${H} image`);
  texts.forEach((a, i) => texts.slice(i + 1).forEach((b) => { if (hit(a, b)) out.push(`${label}: "${a.t}" overlaps "${b.t}"`); }));
  for (const r of rules) for (const a of texts) if (hit(r, a)) out.push(`${label}: a rule at y=${Math.round(r.top)} crosses "${a.t}"`);
  for (const g of items.filter((i) => i.kind === "image")) {
    if (g.bottom - g.top < 1) out.push(`${label}: the chart image has no height (${Math.round(g.bottom - g.top)} px)`);
    else for (const a of texts) if (hit(g, a)) out.push(`${label}: the chart image covers "${a.t}"`);
  }
  return out;
}

// Records every fillText (its ink box, from measureText), every thin fillRect and every drawn chart image (drawImage
// with a box) on each canvas, as window.__draws.
const DRAW_PROBE = () => {
  window.__draws = [];
  const P = CanvasRenderingContext2D.prototype, ft = P.fillText, fr = P.fillRect, di = P.drawImage;
  P.drawImage = function (img, x, y, w, h) {
    if (arguments.length === 5) window.__draws.push({ c: this.canvas, kind: "image", t: "image", l: x, r: x + w, top: y, bottom: y + h });
    return di.apply(this, arguments);
  };
  P.fillText = function (t, x, y) {
    const m = this.measureText(t);
    window.__draws.push({ c: this.canvas, kind: "text", t: String(t), l: x - m.actualBoundingBoxLeft, r: x + m.actualBoundingBoxRight,
      top: y - m.actualBoundingBoxAscent, bottom: y + m.actualBoundingBoxDescent });
    return ft.apply(this, arguments);
  };
  P.fillRect = function (x, y, w, h) {
    if (Math.min(Math.abs(w), Math.abs(h)) <= 3) window.__draws.push({ c: this.canvas, kind: "rule", t: "rule", l: x, r: x + w, top: y, bottom: y + h });
    return fr.apply(this, arguments);
  };
};

export const reportName = (path, width) => `${builtName(path)}-${width}.png`;

// Cloudflare _headers text -> [{pattern, headers: {lower-case name: value}, detach: [lower-case names]}].
// A line starting at column 0 opens a rule; indented lines are "Name: value" or "! Name" (detach).
export function parseHeaders(text) {
  const rules = [];
  for (const line of text.split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith("#")) continue;
    if (!/^\s/.test(line)) {
      rules.push({ pattern: t, headers: {}, detach: [] });
      continue;
    }
    const rule = rules.at(-1);
    if (!rule) throw new Error(`_headers: "${t}" comes before any rule`);
    if (t.startsWith("!")) {
      rule.detach.push(t.slice(1).trim().toLowerCase());
      continue;
    }
    const i = t.indexOf(":");
    if (i < 1) throw new Error(`_headers: "${t}" is not "Name: value"`);
    const name = t.slice(0, i).trim().toLowerCase(), value = t.slice(i + 1).trim();
    rule.headers[name] = name in rule.headers ? `${rule.headers[name]}, ${value}` : value;
  }
  return rules;
}

// "*" matches anything (also "/"), ":name" one path part.
const patternRe = (pattern) =>
  new RegExp("^" + pattern.replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*").replace(/:[A-Za-z]\w*/g, "[^/]+") + "$");

// The headers Cloudflare sends for a path: every matching rule in order; "! Name" drops what earlier rules set, and
// a header set again is joined with ", ".
export function headersForPath(rules, path) {
  const p = path.split(/[?#]/)[0], out = {};
  for (const r of rules) {
    if (!patternRe(r.pattern).test(p)) continue;
    for (const d of r.detach) delete out[d];
    for (const [k, v] of Object.entries(r.headers)) out[k] = k in out ? `${out[k]}, ${v}` : v;
  }
  return out;
}

// Diagnosis for each Lighthouse run, so a miss in CI can be read from lighthouse.json. Lighthouse 13 replaced
// largest-contentful-paint-element with lcp-breakdown-insight and critical-request-chains with
// network-dependency-tree-insight; the old name is read first. Subparts and chain times are the observed (unthrottled)
// load, not the simulated LCP.
const detailItems = (audit) => (audit?.details?.type === "list" ? audit.details.items ?? [] : []);
const kb = (bytes) => Math.round((bytes / 1024) * 10) / 10;

export function lcpElement(audits) {
  const items = detailItems(audits["largest-contentful-paint-element"] ?? audits["lcp-breakdown-insight"]);
  const tables = items.filter((i) => i.type === "table");
  const n = items.find((i) => i.type === "node") ?? tables.flatMap((t) => t.items ?? []).find((r) => r.node?.type === "node")?.node;
  if (!n) return null;
  const subparts_ms = {};
  for (const r of tables.flatMap((t) => t.items ?? [])) if (r.subpart) subparts_ms[r.subpart] = Math.round(r.duration);
  return { selector: n.selector, snippet: n.snippet, label: n.nodeLabel, subparts_ms };
}

// Request count and bytes in the tree, plus the longest chain (the isLongest path), addresses without `origin`.
export function requestChain(audits, origin) {
  const tree = detailItems(audits["network-dependency-tree-insight"]).find((i) => i.value?.type === "network-tree")?.value;
  if (!tree) return null;
  let requests = 0, bytes = 0;
  const walk = (chains) => {
    for (const c of Object.values(chains ?? {})) { requests++; bytes += c.transferSize ?? 0; walk(c.children); }
  };
  walk(tree.chains);
  const longest = [];
  for (let level = tree.chains, c; (c = Object.values(level ?? {}).find((x) => x.isLongest)); level = c.children)
    longest.push({ url: c.url.startsWith(origin) ? c.url.slice(origin.length) : c.url, end_ms: c.navStartToEndTime, kb: kb(c.transferSize ?? 0) });
  return { requests, kb: kb(bytes), longest_ms: tree.longestChain?.duration ?? null, longest };
}

export const best = (runs) => ({ lcp: Math.min(...runs.map((r) => r.lcp)), cls: Math.min(...runs.map((r) => r.cls)) });

// WCAG relative luminance of a computed colour, "rgb(r, g, b)" or "rgba(r, g, b, a)", four decimals.
export function luminance(css) {
  const m = /^rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)/.exec(css);
  if (!m) throw new Error(`not an rgb colour: "${css}"`);
  const [r, g, b] = m.slice(1, 4).map((v) => {
    const c = Number(v) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return Math.round((0.2126 * r + 0.7152 * g + 0.0722 * b) * 10000) / 10000;
}

const freePort = () =>
  new Promise((ok, fail) => {
    const s = createServer();
    s.once("error", fail);
    s.listen(0, "127.0.0.1", () => {
      const { port } = s.address();
      s.close(() => ok(port));
    });
  });

// Collects CSP violations from the first byte of the document (init scripts run outside the page's policy).
const CSP_PROBE = () => {
  window.__csp = [];
  document.addEventListener("securitypolicyviolation", (e) =>
    window.__csp.push(`${e.violatedDirective} blocked ${e.blockedURI || "inline"} (${e.sourceFile || "?"}:${e.lineNumber})`));
};

async function openPage(browser, url, viewport, colorScheme = "light", extra = {}) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: 1, colorScheme, acceptDownloads: true, ...extra });
  await context.addInitScript(CSP_PROBE);
  const page = await context.newPage();
  const problems = [];
  page.on("console", (m) => {
    if (m.type() !== "error") return;
    const at = m.location().url;
    problems.push(`console error: ${m.text()}${at ? ` (${at})` : ""}`);
  });
  page.on("pageerror", (e) => problems.push(`page error: ${e.message}`));
  page.on("requestfailed", (r) => problems.push(`request failed: ${r.url()}`));
  page.on("response", (r) => { if (r.status() >= 400) problems.push(`${r.status()}: ${r.url()}`); });
  await page.goto(url, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  const finish = async () => {
    for (const v of await page.evaluate(() => window.__csp)) problems.push(`CSP violation: ${v}`);
    await context.close();
    return problems;
  };
  return { page, finish };
}

// A table scrolls sideways if it overflows itself, or if the nearest ancestor that scrolls
// horizontally (its wrapper) overflows, or the table pokes out past the wrapper's right edge (1 px rounding).
// wide: a state-by-year table (table.wide), which scrolls inside its frame by design; the frame must fit the window.
export function tableScroll(m) {
  if (m.wide) return m.wright > m.inner ? { sw: Math.round(m.wright), cw: m.inner } : null;
  if (m.sw > m.cw) return { sw: m.sw, cw: m.cw };
  if (m.wsw > m.wcw) return { sw: m.wsw, cw: m.wcw };
  if (m.right > m.wright + 1) return { sw: Math.round(m.right), cw: Math.round(m.wright) };
  return null;
}

const overflow = async (page) => {
  const o = await page.evaluate(() => ({
    doc: document.documentElement.scrollWidth,
    inner: innerWidth,
    tables: [...document.querySelectorAll("table")].map((t) => {
      let w = t.parentElement;
      while (w && w.tagName !== "MAIN" && !["auto", "scroll"].includes(getComputedStyle(w).overflowX)) w = w.parentElement;
      w ??= document.documentElement;
      return { wide: t.classList.contains("wide"), inner: innerWidth, sw: t.scrollWidth, cw: t.clientWidth, wsw: w.scrollWidth, wcw: w.clientWidth, right: t.getBoundingClientRect().right, wright: w.getBoundingClientRect().right };
    }),
  }));
  o.tables = o.tables.map((m, i) => ({ i, ...tableScroll(m) })).filter((t) => t.sw !== undefined);
  return o;
};

const mineBottom = (page) =>
  page.evaluate(() => {
    scrollTo(0, 0);
    const el = document.querySelector(".indiamap .mine");
    return el ? { bottom: el.getBoundingClientRect().bottom, limit: innerHeight } : null;
  });

// <main>'s box and the content box of .page (inside its padding) at the current width.
const mainBox = (page) =>
  page.evaluate(() => {
    const r = document.querySelector("main").getBoundingClientRect(), pg = document.querySelector(".page"), cs = getComputedStyle(pg);
    return { left: Math.round(r.left), width: Math.round(r.width), pageLeft: Math.round(pg.getBoundingClientRect().left + parseFloat(cs.paddingLeft)),
      content: Math.round(pg.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)) };
  });

// {path: mainBox at 1280} -> problems: content pages agree on main's left edge; each page in `layout` (no rail) has
// <main> as the full content column from that edge.
export function layoutProblems(mains, layout) {
  const out = [], content = Object.entries(mains).filter(([p]) => !layout.includes(p)).map(([, m]) => m);
  const left = content[0].left;
  if (content.some((m) => m.left !== left)) out.push(`content pages disagree on main's left edge at 1280: ${content.map((m) => m.left).join(", ")}`);
  for (const path of layout) {
    const m = mains[path];
    if (m.left !== left) out.push(`${path} at 1280: main starts at x=${m.left}, not at the content column's left edge (x=${left})`);
    if (m.width !== m.content) out.push(`${path} at 1280: main is ${m.width} px wide, not the full content column (${m.content} px)`);
  }
  return out;
}

// Space between the ranking answer and "The two measures" (the hero's text and stand areas).
const heroGap = (page) =>
  page.evaluate(() => Math.round(document.querySelector(".hero .stand").getBoundingClientRect().top - document.querySelector(".hero .htext").getBoundingClientRect().bottom));

export const heroGapProblem = (path, gap) =>
  gap > HERO_GAP_MAX ? `${path} at 1280: ${gap} px between the answer and "The two measures" (at most ${HERO_GAP_MAX})` : null;

// Every visible ranking bar value: its text, line count, right edge and its row's right edge.
const barValues = (page) =>
  page.evaluate(() => [...document.querySelectorAll(".hbars li:not(.gap) b")].filter((b) => b.getClientRects().length).map((b) => ({
    text: b.textContent, lines: b.getClientRects().length, right: Math.round(b.getBoundingClientRect().right),
    row: Math.round(b.closest("li").getBoundingClientRect().right) })));

export const barValueProblems = (label, values) => values.flatMap((v) => [
  ...(v.lines > 1 ? [`${label}: bar value "${v.text}" wraps onto ${v.lines} lines`] : []),
  ...(v.right > v.row ? [`${label}: bar value "${v.text}" ends at ${v.right}, past its row (${v.row})`] : []),
]);

export const homeShadeProblem = (fills, label) => {
  const n = new Set(fills).size;
  return n < 5 ? `${label}: the home map has ${n} state fill(s), not the five shades of the state maps` : null;
};

// Brightest state fill on the home map against the page text colour (computed, the current theme).
const homeColours = (page) =>
  page.evaluate(() => ({
    fills: [...document.querySelectorAll(".indiamap.home .st path")].map((p) => getComputedStyle(p).fill).filter((f) => f.startsWith("rgb")),
    text: getComputedStyle(document.body).color,
  }));

function checkDarkFill(colours, label, fail) {
  if (!colours.fills.length) return fail(`${label}: no state fills found on the home map`);
  const text = luminance(colours.text), fill = Math.max(...colours.fills.map(luminance));
  if (fill > text) fail(`${label}: home map state fill (luminance ${fill}) is lighter than the page text (${text})`);
}

async function scrollThrough(page) {
  await page.evaluate(async () => {
    for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) {
      scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 50));
    }
    scrollTo(0, 0);
  });
  await page.waitForLoadState("networkidle");
}

// Download button on the first share strip, then the menu item that draws the 1080 x 1350 picture.
async function shareClick(page, fail, label) {
  const btn = page.locator('.si[data-net="dl"]').first();
  if (!(await btn.count())) return fail(`${label}: no share strip download button`);
  await btn.scrollIntoViewIfNeeded();
  await btn.click();
  const item = page.locator(`#${await btn.getAttribute("aria-controls")} [data-act="img"][data-size="1080x1350"]`);
  if (!(await item.isVisible())) return fail(`${label}: the download menu has no visible 1080 x 1350 item after the click`);
  try {
    const [download] = await Promise.all([page.waitForEvent("download", { timeout: 20000 }), item.click()]);
    const name = download.suggestedFilename();
    if (!name.endsWith("-1080x1350.png")) fail(`${label}: the drawn picture arrived as "${name}"`);
  } catch (e) {
    fail(`${label}: the 1080 x 1350 picture did not arrive as a download (${e.message.split("\n")[0]})`);
  }
}

// Theme switch: flips <html data-theme> from the effective theme, stores it, and keeps it after a reload.
async function themeClick(page, fail, label) {
  const eff = () => page.evaluate(() => document.documentElement.getAttribute("data-theme") || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
  const before = await eff();
  const tb = page.locator("#theme-toggle");
  if (!(await tb.isVisible())) return fail(`${label}: no visible theme switch (#theme-toggle)`);
  await tb.click();
  const want = before === "dark" ? "light" : "dark";
  const after = await page.evaluate(() => [document.documentElement.getAttribute("data-theme"), localStorage.getItem("iic-theme")]);
  if (after[0] !== want || after[1] !== want) return fail(`${label}: theme switch gave data-theme ${after[0]}, stored ${after[1]}; expected ${want}`);
  await page.reload({ waitUntil: "networkidle" });
  const kept = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
  if (kept !== want) fail(`${label}: theme ${want} not kept after a reload (data-theme ${kept})`);
}

// A point inside the link where the link itself is the element hit (a map state's bounding box also covers others).
const pointIn = (loc) => loc.evaluate((el) => {
  el.scrollIntoView({ block: "center" });
  const r = el.getBoundingClientRect();
  for (let i = 0; i < 400; i++) {
    const x = r.left + r.width * (((i % 20) + 0.5) / 20), y = r.top + r.height * ((Math.floor(i / 20) + 0.5) / 20);
    const hit = document.elementFromPoint(x, y);
    if (hit && hit.closest("a") === el) return { x, y };
  }
  return null;
});

// A map state's outline colour (map) or a link's text colour and decoration line; and --link, as a computed colour.
const looks = (loc, map) => loc.evaluate((el, map) => {
  const cs = getComputedStyle(map ? el.querySelector("path") : el);
  return { color: map ? cs.stroke : cs.color, line: map ? "underline" : cs.textDecorationLine };
}, map);
const linkColour = (page) => page.evaluate(() => {
  const i = document.createElement("i");
  i.style.color = "var(--link)";
  document.body.append(i);
  const c = getComputedStyle(i).color;
  i.remove();
  return c;
});

async function clickOpens(page, loc, label, fail, tap = false) {
  const want = new URL(await loc.getAttribute("href"), page.url()).pathname;
  const pt = await pointIn(loc);
  if (!pt) return fail(`${label}: no visible point inside the link`);
  const go = () => (tap ? page.touchscreen.tap(pt.x, pt.y) : page.mouse.click(pt.x, pt.y));
  if (tap) {  // first tap: the figure, and the page stays
    await go();
    await page.waitForTimeout(400);
    const tip = await page.evaluate(() => { const t = document.querySelector(".maptip"); return t && !t.hidden && t.textContent; });
    if (new URL(page.url()).pathname === want) return fail(`${label}: the first tap opened ${want} instead of showing the figure`);
    if (!tip) fail(`${label}: the first tap showed no figure`);
  }
  await Promise.all([page.waitForURL((u) => u.pathname === want, { timeout: 10000 }).catch(() => {}), go()]);
  const e = navProblem(label, want, page.url());
  if (e) fail(e);
}

// Tab from the top until a map state has the focus; its ring as focusProblem reads it (null: no map state reached).
async function tabToMap(page) {
  for (let i = 0; i < 60; i++) {
    await page.keyboard.press("Tab");
    if (await page.evaluate(() => !!document.activeElement?.closest?.(".indiamap"))) break;
  }
  return page.evaluate(() => {
    const a = document.activeElement;
    if (!a?.closest?.(".indiamap")) return null;
    const cs = getComputedStyle(a);
    return { outline: cs.outlineStyle, width: cs.outlineWidth, drawn: !!document.querySelector(".indiamap .hov") };
  });
}

const tableState = (page) =>
  page.evaluate(() => {
    const rows = [...document.getElementById("data-table").tBodies[0].rows], b = document.querySelector(".tmore");
    return { rows: rows.length, visible: rows.filter((r) => r.getClientRects().length).length,
      button: { visible: !!b && b.getClientRects().length > 0, text: b ? b.textContent.trim() : "", expanded: b ? b.getAttribute("aria-expanded") : null } };
  });

const yearRowMax = (page) =>
  page.evaluate(() => Math.max(...[...document.querySelectorAll("#data-table.gt tbody tr")].map((r) => Math.round(r.getBoundingClientRect().height * 10) / 10)));

export async function moreChecks(browser, origin, fail) {
  for (const path of MORE_PAGES) {
    for (const v of WIDTHS.filter((w) => w.width === SHARE_WIDTH || w.width === DESKTOP)) {
      const label = `${path} at ${v.width}`;
      const { page, finish } = await openPage(browser, origin + path, v);
      const report = async (phase, l = label) => { for (const e of moreProblems(l, phase, await tableState(page))) fail(e); };
      const btn = page.locator(".tmore");
      await report("collapsed");
      if (await btn.isVisible()) {
        await btn.click();
        await report("expanded");
        await page.locator("#data-table thead th").nth(1).click();
        await report("expanded", `${label}, after a sort`);
        await btn.click();
        await report("collapsed", `${label}, after Show fewer`);
      }
      for (const problem of await finish()) fail(`${label}: ${problem}`);
      // First paint: right at DOMContentLoaded, and with sort.js blocked, 10 rows and the button already show.
      for (const block of [false, true]) {
        const ctx = await browser.newContext({ viewport: v, deviceScaleFactor: 1 });
        if (block) await ctx.route("**/js/sort.js", (r) => r.abort());
        const first = await ctx.newPage();
        await first.goto(origin + path, { waitUntil: block ? "load" : "domcontentloaded" });
        for (const e of moreProblems(`${label}, ${block ? "sort.js blocked" : "at DOMContentLoaded"}`, "collapsed", await tableState(first))) fail(e);
        await ctx.close();
      }
      // Without JavaScript (no init script can run, so no CSP probe here: the pages above cover the policy).
      const ctx = await browser.newContext({ viewport: v, deviceScaleFactor: 1, javaScriptEnabled: false });
      const nojs = await ctx.newPage();
      await nojs.goto(origin + path, { waitUntil: "load" });
      for (const e of moreProblems(label, "nojs", await tableState(nojs))) fail(e);
      await ctx.close();
    }
  }
  for (const width of YEAR_WIDTHS) {
    const label = `${YEAR_PAGE} at ${width}`;
    const { page, finish } = await openPage(browser, origin + YEAR_PAGE, { width, height: 900 });
    const o = await overflow(page);
    if (o.doc > o.inner) fail(`${label}: page scrolls sideways (scrollWidth ${o.doc} > ${o.inner})`);
    for (const t of o.tables) fail(`${label}: table ${t.i + 1} scrolls sideways (${t.sw} > ${t.cw})`);
    for (const problem of await finish()) fail(`${label}: ${problem}`);
  }
}

// Draws every picture of a page through its download menu (size by size, measure by measure) and checks the layout.
export async function pictureChecks(browser, origin, fail) {
  for (const { path } of PICTURE_PAGES) {
    const context = await browser.newContext({ viewport: { width: DESKTOP, height: 800 }, deviceScaleFactor: 1, acceptDownloads: true });
    await context.addInitScript(CSP_PROBE);
    await context.addInitScript(DRAW_PROBE);
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(`page error: ${e.message}`));
    await page.goto(origin + path, { waitUntil: "networkidle" });
    const measures = await page.evaluate(() => [...document.querySelectorAll("input[name=m]")].map((i) => i.id.slice(2)));
    const figs = await page.evaluate(() => [...document.querySelectorAll(".sfoot[data-fig]")].map((s) => s.dataset.fig).filter((f) => f !== "card"));
    for (const m of measures.length ? measures : [null]) {
      if (m) await page.click(`label[for=m-${m}]`);
      for (const fig of figs) for (const size of PICTURE_SIZES) {
        const label = `${path} ${fig}${m ? ` (${m})` : ""} ${size}`;
        const btn = page.locator(`.sfoot[data-fig="${fig}"] .si[data-net="dl"]`).first();
        await btn.scrollIntoViewIfNeeded();
        await btn.click();
        await page.evaluate(() => { window.__draws.length = 0; });
        const item = page.locator(`#${await btn.getAttribute("aria-controls")} [data-act="img"][data-size="${size}"]`);
        try {
          await Promise.all([page.waitForEvent("download", { timeout: 20000 }), item.click()]);
        } catch (e) {
          fail(`${label}: the picture did not arrive (${e.message.split("\n")[0]})`);
          continue;
        }
        const [W, H] = size.split("x").map(Number);
        const items = await page.evaluate(([W, H]) => window.__draws.filter((d) => d.c.width === W && d.c.height === H).map(({ c, ...d }) => d), [W, H]);
        if (!items.some((i) => i.kind === "text")) fail(`${label}: no text was drawn`);
        for (const e of overlapProblems(label, items, W, H)) fail(e);
      }
    }
    for (const v of await page.evaluate(() => window.__csp)) errors.push(`CSP violation: ${v}`);
    for (const e of errors) fail(`${path} pictures: ${e}`);
    await context.close();
  }
}

export async function linkChecks(browser, origin, fail) {
  for (const path of FOCUS_PAGES) {
    const label = `${path} at ${DESKTOP}: map state`;
    const { page, finish } = await openPage(browser, origin + path, WIDTHS.find((w) => w.width === DESKTOP));
    const f = await tabToMap(page);
    if (!f) fail(`${label}: no map state reached with the Tab key`);
    else { const e = focusProblem(label, f); if (e) fail(e); }
    for (const problem of await finish()) fail(`${label}: ${problem}`);
  }
  for (const c of LINK_CHECKS) {
    const label = `${c.path} at ${DESKTOP}: ${c.what}`;
    const { page, finish } = await openPage(browser, origin + c.path, WIDTHS.find((w) => w.width === DESKTOP));
    const loc = page.locator(c.sel).first();
    const rest = await looks(loc, c.touch);
    const pt = await pointIn(loc);
    if (pt) await page.mouse.move(pt.x, pt.y);
    const e = hoverProblem(label, rest, await looks(loc, c.touch), await linkColour(page));
    if (e) fail(e);
    await clickOpens(page, loc, label, fail);
    for (const problem of await finish()) fail(`${label}: ${problem}`);
    if (!c.touch) continue;
    const phone = `${c.path} at ${SHARE_WIDTH} (touch): ${c.what}`;
    const t = await openPage(browser, origin + c.path, WIDTHS.find((w) => w.width === SHARE_WIDTH), "light", { hasTouch: true, isMobile: true });
    await clickOpens(t.page, t.page.locator(c.sel).first(), phone, fail, true);
    for (const problem of await t.finish()) fail(`${phone}: ${problem}`);
  }
}

const promoBoxes = (page) =>
  page.evaluate(() => [...document.querySelectorAll(".promo")].filter((b) => b.getClientRects().length).map((b) => {
    const r = b.getBoundingClientRect();
    let contentBottom = 0, contentRight = 0;
    b.querySelectorAll("*").forEach((e) => {
      if (!e.getClientRects().length) return;
      const q = e.getBoundingClientRect();
      contentBottom = Math.max(contentBottom, q.bottom);
      contentRight = Math.max(contentRight, q.right);
    });
    const lines = [...b.querySelectorAll(".ph,.pb,.pk li")].filter((s) => s.getClientRects().length).map((s) => {
      const g = document.createRange();
      g.selectNodeContents(s);
      return { text: s.textContent, sw: s.scrollWidth, cw: s.clientWidth, right: Math.round(Math.max(...[...g.getClientRects()].map((q) => q.right))) };
    });
    // the variant, from the website link's campaign tag (the box carries no data attribute)
    const v = (b.querySelector(".pw")?.href.match(/utm_campaign=([a-e])/) ?? [, "?"])[1].toUpperCase();
    return { kind: b.classList.contains("side") ? "side" : "in", v, h: Math.round(r.height), w: Math.round(r.width),
      right: Math.round(r.right), bottom: Math.round(r.bottom), contentBottom: Math.round(contentBottom),
      contentRight: Math.round(contentRight), lines };
  }));

// Sums layout shifts (without recent input) from the first byte, as window.__shift.
const SHIFT_PROBE = () => {
  window.__shift = 0;
  new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__shift += e.value; }).observe({ type: "layout-shift", buffered: true });
};

export async function promoChecks(browser, origin, fail) {
  for (const path of PROMO_PAGES) for (const width of PROMO_WIDTHS) for (const scheme of PROMO_SCHEMES) {
    const label = `${path} at ${width} ${scheme}`;
    const { page, finish } = await openPage(browser, origin + path, { width, height: width === DESKTOP ? 800 : 844 }, scheme);
    const o = await overflow(page);
    if (o.doc > o.inner) fail(`${label}: page scrolls sideways (scrollWidth ${o.doc} > ${o.inner})`);
    const boxes = await promoBoxes(page);
    if (boxes.filter((b) => b.kind === "in").length !== 1) fail(`${label}: ${boxes.filter((b) => b.kind === "in").length} in-content promos, not 1`);
    if (width === DESKTOP && path !== "/" && !boxes.some((b) => b.kind === "side")) fail(`${label}: no sidebar promo`);
    for (const b of boxes) for (const e of promoProblems(label, width, b)) fail(e);
    for (const problem of await finish()) fail(`${label}: ${problem}`);
  }
  if ((await fetch(origin + PROMO_PREVIEW)).ok) for (const [who, extra] of [["desktop", {}], ["touch", TOUCH_UNKNOWN]]) {
    const label = `${PROMO_PREVIEW} at ${DESKTOP} (${who})`;
    const context = await browser.newContext({ viewport: { width: DESKTOP, height: 800 }, ...extra });
    const page = await context.newPage();
    await page.goto(origin + PROMO_PREVIEW, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    const boxes = await promoBoxes(page);
    if (boxes.filter((b) => b.kind === "side").length !== 4) fail(`${label}: ${boxes.filter((b) => b.kind === "side").length} sidebar promos, not 4`);
    for (const b of boxes) for (const e of promoProblems(label, DESKTOP, b)) fail(e);
    await context.close();
  }
  // reserved sizes are minimums: at 320 px and at 360 px with larger text the call to action stays inside the box
  for (const path of PROMO_FIT_PAGES) for (const { width, text } of PROMO_FIT) for (const [who, extra] of [["touch", TOUCH_UNKNOWN], ["desktop", {}]]) {
    const label = `${path} at ${width}${text === 1 ? "" : ` with ${Math.round(text * 100)} % text`} (${who})`;
    const context = await browser.newContext({ viewport: { width, height: 800 }, ...extra });
    const page = await context.newPage();
    await page.goto(origin + path, { waitUntil: "networkidle" });
    if (text !== 1) await page.evaluate((t) => { document.documentElement.style.fontSize = `${16 * t}px`; }, text);
    await page.evaluate(() => document.fonts.ready);
    const o = await overflow(page);
    if (o.doc > o.inner) fail(`${label}: page scrolls sideways (scrollWidth ${o.doc} > ${o.inner})`);
    const boxes = (await promoBoxes(page)).filter((b) => b.kind === "in");
    if (boxes.length !== 1) fail(`${label}: ${boxes.length} in-content promos, not 1`);
    const cta = await page.evaluate(() => [...document.querySelectorAll(".promo.in .pc > *")].filter((e) => e.getClientRects().length).length);
    if (!cta) fail(`${label}: no call to action shows`);
    for (const b of boxes) for (const e of promoProblems(label, width, b, { grow: true })) fail(e);
    await context.close();
  }
  const { devices } = createRequire(new URL("../../site/package.json", import.meta.url))("playwright");
  const path = PROMO_PAGES[0];
  for (const d of STORE_DEVICES) {
    const opts = typeof d.device === "string" ? { ...devices[d.device] } : d.device ? { ...d.device } : { viewport: { width: DESKTOP, height: 800 } };
    delete opts.defaultBrowserType;
    const context = await browser.newContext(opts);
    await context.addInitScript(SHIFT_PROBE);
    const page = await context.newPage();
    await page.goto(origin + path, { waitUntil: "networkidle" });
    const seen = await page.evaluate(() => {
      const cta = (box) => { const on = (sel) => { const e = box.querySelector(sel); return !!e && e.getClientRects().length > 0; };
        return { web: on(".pw"), ios: on(".pa"), play: on(".pg") }; };
      const box = document.querySelector(".promo.in"), side = document.querySelector(".promo.side");
      box.scrollIntoView({ block: "center" });
      return { in: cta(box), side: side && side.getClientRects().length ? cta(side) : null };
    });
    await page.waitForTimeout(500);
    for (const e of storeProblems(path, d.name, seen.in)) fail(e);
    // the sidebar promo follows the same rule where the rail shows (desktop, iPad landscape)
    if (d.side || !d.device) {
      if (!seen.side) fail(`${path} (${d.name}): no sidebar promo shows`);
      else for (const e of storeProblems(`${path} sidebar`, d.name, seen.side)) fail(e);
    }
    const shift = await page.evaluate(() => window.__shift);
    if (shift > 0) fail(`${path} (${d.name}): layout shift ${shift.toFixed(4)} with the promo in view`);
    await context.close();
  }
}

async function lighthouseRuns(lighthouse, url, port) {
  const runs = [];
  let settings;
  for (let i = 0; i < RUNS; i++) {
    const result = await lighthouse(url, {
      port, output: "json", logLevel: "error", onlyCategories: ["performance"], formFactor: "mobile", throttlingMethod: "simulate",
    });
    const lhr = result.lhr;
    if (lhr.runtimeError) throw new Error(`Lighthouse on ${url}: ${lhr.runtimeError.code} ${lhr.runtimeError.message}`);
    const c = lhr.configSettings;
    settings = { lighthouse: lhr.lighthouseVersion, formFactor: c.formFactor, mobileScreen: c.screenEmulation.mobile, throttlingMethod: c.throttlingMethod, throttling: c.throttling };
    runs.push({
      lcp: Math.round(lhr.audits["largest-contentful-paint"].numericValue),
      cls: Math.round(lhr.audits["cumulative-layout-shift"].numericValue * 10000) / 10000,
      score: lhr.categories.performance.score,
      lcp_element: lcpElement(lhr.audits),
      chain: requestChain(lhr.audits, new URL(url).origin),
    });
  }
  return { runs, settings };
}

export async function run(distDir, outDir = "browser-report") {
  const dist = resolve(distDir);
  if (!existsSync(join(dist, "_headers"))) throw new Error(`${dist}/_headers not found: run finalize.mjs on the staging build first`);
  if (!existsSync(join(dist, "media"))) throw new Error(`${dist}/media not found: run finalize.mjs on the staging build first`);
  const { chromium } = createRequire(new URL("../../site/package.json", import.meta.url))("playwright");
  mkdirSync(outDir, { recursive: true });
  const rules = parseHeaders(readFileSync(join(dist, "_headers"), "utf8"));
  const failures = [];
  const heights = {}, mains = {}, mine = {}, lh = { limits: LIMITS, runs: RUNS, pages: {} };
  const { server, origin } = await serve(dist, { port: PORT, headers: (p) => headersForPath(rules, p) });
  const debugPort = await freePort();
  let browser;
  try {
    // Full Chromium (new headless), with a debugging port for Lighthouse.
    browser = await chromium.launch({ channel: "chromium", args: [`--remote-debugging-port=${debugPort}`] });
    const visits = [...PAGES, ...LAYOUT.filter((p) => !PAGES.some((q) => q.path === p)).map((path) => ({ path, layoutOnly: true }))];
    for (const p of visits) {
      for (const v of p.layoutOnly ? WIDTHS.filter((w) => w.width === DESKTOP) : WIDTHS) {
        const label = `${p.path} at ${v.width}`, fail = (m) => failures.push(m);
        const { page, finish } = await openPage(browser, origin + p.path, v);
        const o = await overflow(page);
        if (o.doc > o.inner) fail(`${label}: page scrolls sideways (scrollWidth ${o.doc} > ${o.inner})`);
        for (const t of o.tables) fail(`${label}: table ${t.i + 1} scrolls sideways (${t.sw} > ${t.cw})`);
        if (p.state && PHONES.some((ph) => ph.width === v.width && ph.height === v.height)) {
          const m = await mineBottom(page);
          if (m) mine[`${p.path} at ${v.width}x${v.height}`] = { bottom: Math.round(m.bottom), limit: m.limit - ANCHOR_BAND };
          if (!m) fail(`${label}: no .indiamap .mine on a state page`);
          else if (m.bottom >= m.limit - ANCHOR_BAND)
            fail(`${label}: the red state ends at ${Math.round(m.bottom)} px, not above ${m.limit - ANCHOR_BAND} (anchor ad band)`);
        }
        if (v.width === DESKTOP) mains[p.path] = await mainBox(page);
        if (v.width === DESKTOP && p.path === YEAR_PAGE) { const e = yearRowProblem(label, await yearRowMax(page)); if (e) fail(e); }
        if (v.width === DESKTOP && RANKING.includes(p.path)) { const e = heroGapProblem(p.path, await heroGap(page)); if (e) fail(e); }
        if (RANKING.includes(p.path) && PHONES.some((ph) => ph.width === v.width)) for (const e of barValueProblems(label, await barValues(page))) fail(e);
        if (v.width === DESKTOP && p.path === "/") { const e = homeShadeProblem((await homeColours(page)).fills, `${label}, light`); if (e) fail(e); }
        await scrollThrough(page);
        const file = reportName(p.path, v.width);
        heights[file] = await page.evaluate(() => document.documentElement.scrollHeight);
        await page.screenshot({ path: join(outDir, file), fullPage: true, animations: "disabled" });
        if (p.share && v.width === SHARE_WIDTH) await shareClick(page, fail, label);
        if (v.width === DESKTOP) {
          await themeClick(page, fail, label);
          if (p.path === "/") {
            const c = await homeColours(page);
            checkDarkFill(c, `${label}, dark by the switch`, fail);
            const e = homeShadeProblem(c.fills, `${label}, dark by the switch`); if (e) fail(e);
          }
        }
        for (const problem of await finish()) fail(`${label}: ${problem}`);
      }
    }
    // Home in dark mode from the system setting, no switch.
    const dark = await openPage(browser, origin + "/", WIDTHS.find((w) => w.width === DESKTOP), "dark");
    const dc = await homeColours(dark.page);
    checkDarkFill(dc, "/ at 1280, dark by the system setting", (m) => failures.push(m));
    const de = homeShadeProblem(dc.fills, "/ at 1280, dark by the system setting"); if (de) failures.push(de);
    for (const problem of await dark.finish()) failures.push(`/ at 1280 dark: ${problem}`);
    await linkChecks(browser, origin, (m) => failures.push(m));
    await moreChecks(browser, origin, (m) => failures.push(m));
    await pictureChecks(browser, origin, (m) => failures.push(m));
    await promoChecks(browser, origin, (m) => failures.push(m));
    // Content pages agree on main's left edge; home and /about/ (no rail) are the full content column from it.
    failures.push(...layoutProblems(mains, LAYOUT));
    const site = createRequire(new URL("../../site/package.json", import.meta.url));
    const { default: lighthouse } = await import(pathToFileURL(site.resolve("lighthouse")).href);
    for (const p of PAGES) {
      const { runs, settings } = await lighthouseRuns(lighthouse, origin + p.path, debugPort);
      lh.settings = settings;
      const b = best(runs);
      const pass = b.lcp < LIMITS.lcp && b.cls < LIMITS.cls;
      lh.pages[p.path] = { runs, best: b, pass };
      if (!pass) failures.push(`${p.path}: Lighthouse best LCP ${b.lcp} ms, best CLS ${b.cls} (limits ${LIMITS.lcp} ms, ${LIMITS.cls})`);
    }
  } finally {
    if (browser) await browser.close();
    server.close();
  }
  writeFileSync(join(outDir, "heights.json"), JSON.stringify({ heights, main_1280: mains, mine_bottom: mine }, null, 1) + "\n");
  writeFileSync(join(outDir, "lighthouse.json"), JSON.stringify(lh, null, 1) + "\n");
  return { failures, heights, lighthouse: lh };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [distDir, outDir] = process.argv.slice(2);
  if (!distDir) {
    console.error("usage: node infra/scripts/browser_checks.mjs <site dist> [report folder]");
    process.exit(2);
  }
  try {
    const { failures, lighthouse } = await run(distDir, outDir);
    for (const [path, r] of Object.entries(lighthouse.pages)) console.log(`${path}: best LCP ${r.best.lcp} ms, CLS ${r.best.cls}`);
    for (const f of failures) console.error(`FAIL ${f}`);
    console.log(failures.length ? `browser_checks: ${failures.length} failure(s)` : "browser_checks: all checks passed");
    process.exit(failures.length ? 1 : 0);
  } catch (e) {
    console.error(`browser_checks: ${e.message}`);
    process.exit(1);
  }
}
