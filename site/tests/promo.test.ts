// House promo for Pulse in the reserved ad spaces (docs/decisions.md, 2026-12-26: "House promo for Pulse in the ad
// spaces (owner approved)"), read from a build of site/dist, the facts it was built from and the CSS and script sources.
// The approved wording is written out here on purpose: the built pages must carry it word for word.
import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { createRequire } from "node:module";
import { esc } from "../src/lib/text.ts";

const dist = new URL("../dist/", import.meta.url);
const page = (p: string) => readFileSync(new URL(p.replace(/^\//, "") + "index.html", dist), "utf8");
const css = (f: string) => readFileSync(new URL(`../src/styles/${f}`, import.meta.url), "utf8");
const js = (f: string) => readFileSync(new URL(`../public/js/${f}`, import.meta.url), "utf8");
const src = (f: string) => readFileSync(new URL(`../src/${f}`, import.meta.url), "utf8");
const env = process.env.INDICHARTS_ENV;
const built = env ? {} : { skip: "INDICHARTS_ENV is not set: these tests read a build of site/dist" };
const staging = env === "staging" ? {} : { skip: "INDICHARTS_ENV is not staging: this test reads a staging build of site/dist" };
const production = env === "production" ? {} : { skip: "INDICHARTS_ENV is not production: this test reads a production build" };

const states = () => (JSON.parse(readFileSync(new URL("../.facts/site.json", import.meta.url), "utf8")).pages as { kind: string; page_id: string; path: string }[])
  .filter((p) => p.kind === "state")
  .map((p) => ({ path: p.path, name: JSON.parse(readFileSync(new URL(`../.facts/${p.page_id}.json`, import.meta.url), "utf8")).name as string }))
  .sort((a, b) => (a.path < b.path ? -1 : 1));

// Approved 2026-12-26 (Ink redesign, the short copy): h is the headline, plain part then the highlighted part; b the
// one short line; t the three tags. B's {State} is the page's state or UT name.
const WORDING: Record<string, { h: [string, string]; b: string; t: [string, string, string] }> = {
  A: { h: ["A stack of cards.", "One photo."], b: "Each card becomes a contact, ready to call or WhatsApp.", t: ["Call", "WhatsApp", "Save to phone"] },
  B: { h: ["Doing business in", "{State}."], b: "Indian visiting cards, read right in seconds.", t: ["+91 added", "STD codes kept", "GSTIN checked"] },
  C: { h: ["Follow up on", "the right day."], b: "A reminder on each day a call is due.", t: ["New", "Contacted", "Follow-up"] },
  D: { h: ["Your stall.", "Every visitor."], b: "Visitors scan your QR. Each lead is filed under the event.", t: ["Excel", "CSV", "CRM export"] },
  E: { h: ["Know them", "before you call."], b: "Pulse Brief: the person and the company, with sources.", t: ["Person", "Company", "Sources"] },
};
const LABEL = "From the makers of IndiCharts";
const SITE = "https://pulsecardscanner.com/?utm_source=indicharts&utm_medium=promo&utm_campaign=";
const APP_STORE = "https://apps.apple.com/app/id6845108338";
const PLAY = "https://play.google.com/store/apps/details?id=in.pulsecardscanner.app&referrer=utm_source%3Dindicharts%26utm_medium%3Dpromo%26utm_campaign%3D";

const FIXED_IN: Record<string, string> = {
  "/economy/richest-state/": "A", "/economy/poorest-state/": "E", "/": "A", "/tools/inflation-calculator/": "C",
  "/economy/gsdp/ranking/": "C", "/economy/per-capita-income/ranking/": "A",
  "/about/": "C", "/methodology/": "E",
};
const inPages = () => ({ ...Object.fromEntries(states().map((s) => [s.path, "B"])), ...FIXED_IN }) as Record<string, string>;
const railPages = () => [...states().map((s) => s.path), "/economy/richest-state/", "/economy/poorest-state/",
  "/economy/gsdp/ranking/", "/economy/per-capita-income/ranking/", "/tools/inflation-calculator/"];
const NO_PROMO = ["/privacy/", "/terms/", "/contact/", "/corrections/", "/embed/"];

// Every promo box of one kind on a page: [{v, html}]; the variant is read from the website link's campaign tag. The
// in-content promo is a named region, the sidebar one a plain box inside the rail's own landmark (fix round 2).
const OPEN = { in: '<section class="promo in" aria-label="Pulse, from the makers of IndiCharts" data-nosnippet>', side: '<div class="promo side" data-nosnippet>' };
const promos = (h: string, kind: "in" | "side") =>
  [...h.matchAll(new RegExp(`${OPEN[kind]}[\\s\\S]*?</${kind === "in" ? "section" : "div"}>`, "g"))]
    .map((m) => ({ v: m[0].match(/utm_campaign=([a-e])"/)![1].toUpperCase(), html: m[0] }));

test("one in-content promo on every listed page, with the variant of the page", built, () => {
  for (const [p, v] of Object.entries(inPages())) {
    const all = promos(page(p), "in");
    assert.equal(all.length, 1, `${p}: ${all.length} in-content promos`);
    assert.equal(all[0].v, v, p);
  }
});

test("no promo on Privacy, Terms, Contact, Corrections, the embed page, 404 and admin", built, () => {
  for (const p of NO_PROMO) assert.doesNotMatch(page(p), /class="promo/, p);
  if (existsSync(new URL("404.html", dist))) assert.doesNotMatch(readFileSync(new URL("404.html", dist), "utf8"), /class="promo/);
  if (existsSync(new URL("admin/index.html", dist))) assert.doesNotMatch(page("/admin/"), /class="promo/);
});

test("sidebar promo on every page with a rail: never the page's in-content variant; neighbouring state pages differ; D on several pages", built, () => {
  const seen: string[] = [];
  for (const p of railPages()) {
    const side = promos(page(p), "side");
    assert.equal(side.length, 1, `${p}: ${side.length} sidebar promos`);
    assert.ok(["D", "E", "C", "A"].includes(side[0].v), `${p}: sidebar variant ${side[0].v}`);
    assert.notEqual(side[0].v, inPages()[p], `${p}: the same variant twice`);
    seen.push(side[0].v);
  }
  const st = seen.slice(0, states().length);
  for (let i = 1; i < st.length; i++) assert.notEqual(st[i], st[i - 1], `${railPages()[i]} repeats its neighbour's variant`);
  assert.ok(seen.filter((v) => v === "D").length >= 5, "D (sidebar only) shows on at least five pages");
  for (const p of ["/", "/about/", "/methodology/"]) assert.equal(promos(page(p), "side").length, 0, `${p} has no rail`);
});

test("the wording: headline with its highlighted part, the short line, three tags; state pages name their own state", built, () => {
  const name = Object.fromEntries(states().map((s) => [s.path, s.name]));
  for (const p of new Set([...Object.keys(inPages()), ...railPages()])) {
    for (const kind of ["in", "side"] as const) for (const { v, html } of promos(page(p), kind)) {
      const w = WORDING[v], h = w.h.map((l) => l.replace("{State}", name[p] ?? "")), label = `${p} ${kind} ${v}`;
      assert.ok(html.includes(`<p class="ph">${esc(h[0])} <em>${esc(h[1])}</em></p>`), `${label}: headline`);
      assert.ok(html.includes(`<p class="pb">${esc(w.b)}</p>`), `${label}: short line`);
      assert.ok(html.includes(`<ul class="pk">${w.t.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>`), `${label}: tags`);
    }
  }
  assert.ok(page("/economy/gsdp/goa/").includes("<em>Goa.</em>"));
  assert.ok(page("/economy/gsdp/andaman-and-nicobar-islands/").includes("<em>Andaman and Nicobar Islands.</em>"));
});

test("every promo: the label, the icon, the screenshot, the tagged website link; the QR code in the in-content promo only; both store badges", built, () => {
  let n = 0;
  for (const p of new Set([...Object.keys(inPages()), ...railPages()])) for (const kind of ["in", "side"] as const) for (const { v, html } of promos(page(p), kind)) {
    const label = `${p} ${kind} ${v}`;
    n++;
    assert.ok(html.includes(`>${LABEL}<`), `${label}: label`);
    assert.match(html, /<p class="pt"><img src="\/p\/icon\.webp" width="40" height="40" alt=""/, `${label}: icon (decorative: the name follows)`);
    const web = kind === "in" ? "Get the app" : "Visit pulsecardscanner.com";
    assert.ok(html.includes(`<a class="pw" href="${esc(SITE + v.toLowerCase())}">${web}</a>`), `${label}: website`);
    // store badges in both kinds: a touch tablet's sidebar shows its store too (fix round 2)
    assert.equal(new RegExp(`<a class="pa" href="${APP_STORE.replace(/[.?/]/g, "\\$&")}"><img src="/p/app-store\\.svg" width="120" height="40" alt="Download on the App Store"`).test(html), true, `${label}: App Store`);
    assert.equal(html.includes(`<a class="pg" href="${esc(PLAY + v.toLowerCase())}"><img src="/p/play.png" width="155" height="60" alt="Get it on Google Play"`), true, `${label}: Google Play`);
    for (const img of html.match(/<img [^>]*>/g)!) {
      assert.match(img, /\swidth="\d+" height="\d+"/, `${label}: ${img} has its size`);
      assert.match(img, /\sloading="lazy"/, `${label}: ${img} is lazy`);
    }
    assert.doesNotMatch(html, /\sstyle=|target=|\srel=|data-v=| <\/p>/, `${label}: no inline style; same tab, so no rel; no spare bytes`);
    // the screenshot in both kinds, a box of its own after the tags; the QR code and caption in the in-content promo
    // (Ink, 2026-12-26: beside the screenshot in the wide box), none in the sidebar
    assert.match(html, /<\/ul><img class="pm" src="\/p\/home\.webp" width="140" height="311" alt="Pulse app home screen" loading="lazy"><p class="pc">/, `${label}: screenshot`);
    assert.equal(new RegExp(`<p class="pc"><span class="pq"><img src="/p/qr-${v.toLowerCase()}\\.svg" width="112" height="112" alt="[^"]+" loading="lazy">Scan to get the app</span>`).test(html), kind === "in", `${label}: QR and caption`);
  }
  assert.equal(n, Object.keys(inPages()).length + railPages().length, "every promo was read");
});

test("the QR codes scan to the tagged website address", built, () => {
  const require = createRequire(import.meta.url);
  const { Resvg } = require("@resvg/resvg-js");
  const jsQR = require("jsqr");
  const files = readdirSync(new URL("p/", dist)).filter((f) => /^qr-[a-e]\.svg$/.test(f)).sort();
  assert.deepEqual(files, ["qr-a.svg", "qr-b.svg", "qr-c.svg", "qr-d.svg", "qr-e.svg"]);
  for (const f of files) {
    const png = new Resvg(readFileSync(new URL(`p/${f}`, dist)), { fitTo: { mode: "width", value: 225 }, font: { loadSystemFonts: false } }).render();
    const code = jsQR(new Uint8ClampedArray(png.pixels), png.width, png.height);
    assert.ok(code, `${f}: no QR code found`);
    assert.equal(code.data, SITE + f.slice(3, 4), f);
  }
});

test("the store assets are copied in, unmodified", built, () => {
  for (const f of ["icon.webp", "app-store.svg", "play.png", "home.webp"])
    assert.ok(existsSync(new URL(`p/${f}`, dist)), f);
});

test("strings live in strings/promo.ts, never in the templates", () => {
  const tpl = src("components/Promo.astro");
  for (const w of [LABEL, "Visit pulsecardscanner.com", "Get the app", "Scan to get the app", "Pulse app home screen", "from the makers of IndiCharts", WORDING.A.h[0], WORDING.A.t[2]]) assert.ok(!tpl.includes(w), w);
  const strings = src("strings/promo.ts");
  for (const v of Object.values(WORDING)) for (const l of [...v.h, v.b, ...v.t]) assert.ok(strings.includes(`"${l}"`), l);
});

test("promo colours (Ink): the poster's near-black field, Pulse's indigo as the one accent; never IndiCharts' red or the link blue; fixed heights", () => {
  const c = css("promo.css");
  assert.match(c, /\.promo\{[^}]*background:#141414/i, "the field: the share cards' near-black");
  assert.match(c, /\.ph em\{[^}]*color:#A9A3FF/i, "the highlighted part of the headline: Pulse's light indigo");
  assert.match(c, /\.pw\{[^}]*background:#3B2FC9;color:#fff/i, "the button: Pulse's indigo, white text");
  assert.doesNotMatch(c, /var\(--hl\)|var\(--link\)/);
  // every class a rule names is the promo's own, so nothing outside the box changes
  const OWN = new Set(["promo", "in", "side", "pt", "ph", "pb", "pk", "pm", "pc", "pw", "pq", "pa", "pg"]);
  for (const rule of c.replace(/\/\*[\s\S]*?\*\//g, "").match(/[^{}]+\{/g)!.map((s) => s.trim()).filter((r) => !r.startsWith("@"))) {
    const classes = [...rule.matchAll(/\.([a-z][\w-]*)/g)].map((m) => m[1]);
    assert.ok(classes.some((k) => k !== "in" && k !== "side") || /data-store/.test(rule), `${rule} names a promo part`);
    for (const k of classes) assert.ok(OWN.has(k), `${rule}: .${k} is not the promo's own class`);
  }
  // reserved heights as minimums, never clipped: larger text or a 320 px screen grows the box (fix round 2)
  assert.match(c, /\.promo\.in\{[^}]*min-height:\d+px/);
  assert.match(c, /\.promo\.side\{[^}]*width:300px[^}]*min-height:600px/);
  assert.doesNotMatch(c, /overflow:hidden|[{;]height:(280|300|600)px/);
  assert.match(c, /@media \(hover:hover\) and \(pointer:fine\)/);
  assert.match(c, /text-wrap:balance/);
});

test("the badge script: App Store on iPhone, iPad and iPadOS, Google Play on Android; wired as a page script", () => {
  const s = js("promo.js");
  assert.match(s, /iPhone\|iPad\|iPod/);
  assert.match(s, /Macintosh/);
  assert.match(s, /maxTouchPoints/);
  assert.match(s, /Android/);
  assert.match(src("lib/scripts.ts"), /export const PROMO_JS = "\/js\/promo\.js";/);
});

test("share.js keeps its menus off the in-content promo as it does off the ad boxes", () => {
  assert.ok(js("share.js").includes('querySelectorAll(".ad.in,.promo.in")'));
});

test("staging: the promo script loads on promo pages only; the remaining in-content spaces are labelled boxes", staging, () => {
  for (const p of new Set([...Object.keys(inPages()), ...railPages()])) assert.ok(page(p).includes('<script src="/js/promo.js"></script>'), p);
  for (const p of NO_PROMO) assert.ok(!page(p).includes("/js/promo.js"), p);
  const n = (p: string) => (page(p).match(/class="ad in"/g) ?? []).length;
  assert.equal(n("/economy/gsdp/goa/"), 2);
  assert.equal(n("/economy/richest-state/"), 1);
  assert.equal(n("/economy/poorest-state/"), 1);
  assert.equal(n("/tools/inflation-calculator/"), 0);
  assert.equal(n("/"), 0);
  assert.doesNotMatch(page("/economy/gsdp/goa/"), /class="ad side"/);
});

test("production: the promo shows and no ad box does", production, () => {
  for (const p of ["/", "/economy/gsdp/goa/", "/economy/richest-state/", "/tools/inflation-calculator/", "/about/"]) {
    const h = page(p);
    assert.equal(promos(h, "in").length, 1, p);
    assert.doesNotMatch(h, /class="ad /, p);
  }
  assert.equal(promos(page("/economy/gsdp/goa/"), "side").length, 1);
});

test("Ink layout: the screenshot sits flush with the box's foot; in the sidebar the call to action lies over it; nothing clipped", () => {
  const c = css("promo.css");
  assert.match(c, /\.pm\{[^}]*object-fit:cover;object-position:top/, "the screenshot shows the top of the app's home screen");
  assert.match(c, /\.side \.pm,\.side \.pc\{grid-area:5\/1\}/, "the sidebar call to action shares the screenshot's cell");
  assert.match(c, /\.pm\{[^}]*height:calc\(100% \+ var\(--pp\)\);contain:size;aspect-ratio:auto/, "the screenshot runs to the box's foot and never makes the box taller (aspect-ratio:auto drops the ratio its width and height give)");
  assert.doesNotMatch(c, /overflow:(hidden|clip)|position:absolute/, "no clipping and nothing laid over the copy");
});

test("fix round 2: one landmark per promo, never nested in the rail's; no promo text in search snippets", built, () => {
  for (const p of [...railPages(), "/", "/about/", "/methodology/"]) {
    const h = page(p);
    assert.doesNotMatch(h, /<aside class="promo/, `${p}: a promo is an aside`);
    assert.equal(h.split('<section class="promo in" aria-label="Pulse, from the makers of IndiCharts" data-nosnippet>').length - 1, 1, `${p}: the in-content promo`);
    assert.equal(h.split('<div class="promo side" data-nosnippet>').length - 1, railPages().includes(p) ? 1 : 0, `${p}: the sidebar promo`);
  }
});
