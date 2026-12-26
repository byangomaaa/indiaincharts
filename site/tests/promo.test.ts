// House promo for Pulse in the reserved ad spaces (docs/decisions.md, 2026-12-26: "House promo for Pulse in the ad
// spaces (owner approved)"), read from a build of site/dist, the facts it was built from and the CSS and script sources.
// The approved wording is written out here on purpose: the built pages must carry it word for word, line by line.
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

// Approved 2026-12-26: each item is one line. B's {State} is the page's state or UT name.
const WORDING: Record<string, { h: string[]; b: string[] }> = {
  A: { h: ["Back from a conference", "with a pocket of visiting cards."],
    b: ["Lay them on a table and take one photo.", "Pulse turns each card into a phone contact,", "ready to call or WhatsApp."] },
  B: { h: ["Meeting businesses", "in {State}."],
    b: ["Pulse reads Indian visiting cards in seconds:", "+91 added to mobiles,", "landlines kept with their STD code,", "GSTIN checked."] },
  C: { h: ["Every card you collect", "gets a follow-up date."],
    b: ["Pulse marks each contact", "New, Contacted or Follow-up,", "and reminds you on the day a call is due."] },
  D: { h: ["Running a stall", "at an expo."],
    b: ["Visitors scan your QR", "and type their own details.", "Each lead is filed under the event,", "ready for Excel or your CRM."] },
  E: { h: ["Know who you are meeting."],
    b: ["Pulse Brief searches the web", "on the person and their company", "before you call, with sources."] },
};
const LABEL = "From the makers of IndiCharts";
const SITE = "https://pulsecardscanner.com/?utm_source=indicharts&utm_medium=promo&utm_campaign=";
const APP_STORE = "https://apps.apple.com/app/pulse-business-card-scanner/id6845108338";
const PLAY = "https://play.google.com/store/apps/details?id=in.pulsecardscanner.app&referrer=utm_source%3Dindicharts%26utm_medium%3Dpromo%26utm_campaign%3D";

const FIXED_IN: Record<string, string> = {
  "/economy/richest-state/": "A", "/economy/poorest-state/": "E", "/": "A", "/tools/inflation-calculator/": "C",
  "/about/": "C", "/methodology/": "E",
};
const inPages = () => ({ ...Object.fromEntries(states().map((s) => [s.path, "B"])), ...FIXED_IN }) as Record<string, string>;
const railPages = () => [...states().map((s) => s.path), "/economy/richest-state/", "/economy/poorest-state/", "/tools/inflation-calculator/"];
const NO_PROMO = ["/privacy/", "/terms/", "/contact/", "/corrections/", "/embed/"];

// Every promo box of one kind on a page: [{v, html}].
const promos = (h: string, kind: "in" | "side") =>
  [...h.matchAll(new RegExp(`<aside class="promo ${kind}" data-v="([A-E])"[^>]*>([\\s\\S]*?)</aside>`, "g"))].map((m) => ({ v: m[1], html: m[0] }));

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

test("the wording, line by line, as separate block lines; state pages name their own state", built, () => {
  const name = Object.fromEntries(states().map((s) => [s.path, s.name]));
  for (const p of new Set([...Object.keys(inPages()), ...railPages()])) {
    for (const kind of ["in", "side"] as const) for (const { v, html } of promos(page(p), kind)) {
      const w = WORDING[v], h = w.h.map((l) => l.replace("{State}", name[p] ?? "")), label = `${p} ${kind} ${v}`;
      const lines = (cls: string) => [...html.match(new RegExp(`<p class="${cls}">([\\s\\S]*?)</p>`))![1].matchAll(/<span>([^<]*)<\/span>/g)].map((m) => m[1]);
      assert.deepEqual(lines("ph"), h.map(esc), `${label}: headline lines`);
      assert.deepEqual(lines("pb"), w.b.map(esc), `${label}: body lines`);
    }
  }
  assert.ok(page("/economy/gsdp/goa/").includes("<span>in Goa.</span>"));
  assert.ok(page("/economy/gsdp/andaman-and-nicobar-islands/").includes("<span>in Andaman and Nicobar Islands.</span>"));
});

test("every promo: the label, the icon, the tagged website link and both store badges", built, () => {
  let n = 0;
  for (const p of new Set([...Object.keys(inPages()), ...railPages()])) for (const kind of ["in", "side"] as const) for (const { v, html } of promos(page(p), kind)) {
    const label = `${p} ${kind} ${v}`;
    n++;
    assert.ok(html.includes(`>${LABEL}<`), `${label}: label`);
    assert.match(html, /<img class="pico" src="\/promo\/pulse-icon\.webp" width="\d+" height="\d+" alt="Pulse app icon"/, `${label}: icon`);
    assert.ok(html.includes(`<a class="pweb" href="${esc(SITE + v.toLowerCase())}" rel="noopener">Visit pulsecardscanner.com</a>`), `${label}: website`);
    assert.match(html, new RegExp(`<a class="pios" href="${APP_STORE.replace(/[.?/]/g, "\\$&")}" rel="noopener"><img src="/promo/app-store-badge\\.svg" width="\\d+" height="40" alt="Download on the App Store"`), `${label}: App Store`);
    assert.ok(html.includes(`<a class="pplay" href="${esc(PLAY + v.toLowerCase())}" rel="noopener"><img src="/promo/google-play-badge.png"`), `${label}: Google Play`);
    assert.match(html, /alt="Get it on Google Play"/, `${label}: Play alt`);
    for (const img of html.match(/<img [^>]*>/g)!) {
      assert.match(img, /\swidth="\d+" height="\d+"/, `${label}: ${img} has its size`);
      assert.match(img, /\sloading="lazy"/, `${label}: ${img} is lazy`);
    }
    assert.doesNotMatch(html, /\sstyle=|target=/, `${label}: no inline style, same tab`);
    if (kind === "side") {
      assert.match(html, /<img class="pshot" src="\/promo\/pulse-home\.webp" width="\d+" height="\d+" alt="[^"]+"/, `${label}: screenshot`);
      assert.match(html, new RegExp(`<img src="/promo/qr-${v.toLowerCase()}\\.svg" width="\\d+" height="\\d+" alt="[^"]+"[^>]*>(?:\\s|<[^>]+>)*Scan to get the app`), `${label}: QR and caption`);
    } else assert.doesNotMatch(html, /pshot|qr-/, `${label}: no screenshot or QR in the content column`);
  }
  assert.equal(n, Object.keys(inPages()).length + railPages().length, "every promo was read");
});

test("the QR codes scan to the tagged website address", built, () => {
  const require = createRequire(import.meta.url);
  const { Resvg } = require("@resvg/resvg-js");
  const jsQR = require("jsqr");
  const files = readdirSync(new URL("promo/", dist)).filter((f) => /^qr-[a-e]\.svg$/.test(f)).sort();
  assert.deepEqual(files, ["qr-a.svg", "qr-c.svg", "qr-d.svg", "qr-e.svg"]);
  for (const f of files) {
    const png = new Resvg(readFileSync(new URL(`promo/${f}`, dist)), { fitTo: { mode: "width", value: 225 }, font: { loadSystemFonts: false } }).render();
    const code = jsQR(new Uint8ClampedArray(png.pixels), png.width, png.height);
    assert.ok(code, `${f}: no QR code found`);
    assert.equal(code.data, SITE + f.slice(3, 4), f);
  }
});

test("the store assets are copied in, unmodified", built, () => {
  for (const f of ["pulse-icon.webp", "app-store-badge.svg", "google-play-badge.png", "pulse-home.webp"])
    assert.ok(existsSync(new URL(`promo/${f}`, dist)), f);
});

test("strings live in strings/promo.ts, never in the templates", () => {
  const tpl = src("components/Promo.astro");
  for (const w of [LABEL, "Visit pulsecardscanner.com", "Pulse app icon", "Scan to get the app", WORDING.A.h[0]]) assert.ok(!tpl.includes(w), w);
  const strings = src("strings/promo.ts");
  for (const v of Object.values(WORDING)) for (const l of [...v.h, ...v.b]) assert.ok(strings.includes(`"${l}"`), l);
});

test("promo colours: Pulse's indigo inside the box only, never IndiCharts' red or the link blue; fixed heights", () => {
  const c = css("promo.css");
  assert.match(c, /#3B2FC9/i);
  assert.match(c, /#A9A3FF/i);
  assert.doesNotMatch(c, /var\(--hl\)|var\(--link\)/);
  // every class a rule names is the promo's own, so nothing outside the box changes
  const OWN = new Set(["promo", "in", "side", "ptop", "pico", "ph", "pb", "pcta", "pweb", "pqr", "pstores", "pios", "pplay", "pshot"]);
  for (const rule of c.replace(/\/\*[\s\S]*?\*\//g, "").match(/[^{}]+\{/g)!.map((s) => s.trim()).filter((r) => !r.startsWith("@"))) {
    const classes = [...rule.matchAll(/\.([a-z][\w-]*)/g)].map((m) => m[1]);
    assert.ok(classes.some((k) => k !== "in" && k !== "side") || /data-store/.test(rule), `${rule} names a promo part`);
    for (const k of classes) assert.ok(OWN.has(k), `${rule}: .${k} is not the promo's own class`);
  }
  assert.match(c, /\.promo\.in\{[^}]*height:\d+px/);
  assert.match(c, /\.promo\.side\{[^}]*height:600px[^}]*width:300px|\.promo\.side\{[^}]*width:300px[^}]*height:600px/);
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
