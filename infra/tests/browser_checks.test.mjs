import { test } from "node:test";
import assert from "node:assert/strict";
import * as bc from "../scripts/browser_checks.mjs";
import { parseHeaders, headersForPath, best, luminance, PAGES, WIDTHS, PHONES, reportName, lcpElement, requestChain, tableScroll,
  layoutProblems, heroGapProblem, barValueProblems, homeShadeProblem, HERO_GAP_MAX } from "../scripts/browser_checks.mjs";
import { headersFor, CSP, EMBED_CSP } from "../scripts/finalize.mjs";

test("parseHeaders on the staging _headers text gives the /* and /embed/* rules", () => {
  const rules = parseHeaders(headersFor("staging"));
  assert.deepEqual(rules.map((r) => r.pattern), ["/*", "/embed/*"]);
  assert.equal(rules[0].headers["content-security-policy"], CSP);
  assert.equal(rules[0].headers["x-robots-tag"], "noindex");
  assert.equal(rules[0].headers["strict-transport-security"], "max-age=31536000; includeSubDomains");
  assert.deepEqual(rules[0].detach, []);
  assert.deepEqual(rules[1].headers, { "content-security-policy": EMBED_CSP });
  assert.deepEqual(rules[1].detach, ["content-security-policy"]);
});

test("headersForPath(rules, '/embed/') merges both, with the /embed/* CSP winning", () => {
  const rules = parseHeaders(headersFor("staging"));
  const h = headersForPath(rules, "/embed/");
  assert.equal(h["content-security-policy"], EMBED_CSP);
  assert.equal(h["x-robots-tag"], "noindex");
  assert.equal(h["x-content-type-options"], "nosniff");
  const page = headersForPath(rules, "/economy/gsdp/assam/");
  assert.equal(page["content-security-policy"], CSP);
  assert.equal(page["x-robots-tag"], "noindex");
});

test("headersForPath joins a header two rules set without a detach, as Cloudflare does", () => {
  const rules = parseHeaders("/*\n  X-A: one\n/a/:part\n  X-A: two\n  X-B: b\n");
  assert.deepEqual(headersForPath(rules, "/a/x"), { "x-a": "one, two", "x-b": "b" });
  assert.deepEqual(headersForPath(rules, "/a/x/y"), { "x-a": "one" });
  assert.deepEqual(headersForPath(rules, "/a/x?q=1"), { "x-a": "one, two", "x-b": "b" });
});

test("parseHeaders skips comments and blank lines and rejects a header without a rule", () => {
  assert.deepEqual(parseHeaders("# note\n\n/x\n  X-A: 1\n"), [{ pattern: "/x", headers: { "x-a": "1" }, detach: [] }]);
  assert.throws(() => parseHeaders("  X-A: 1\n"), /before any rule/);
});

test("best takes the lowest LCP and the lowest CLS across runs", () => {
  assert.deepEqual(best([{ lcp: 2000, cls: 0.01 }, { lcp: 1500, cls: 0.2 }]), { lcp: 1500, cls: 0.01 });
});

test("luminance: relative luminance of a computed CSS colour", () => {
  assert.equal(luminance("rgb(0, 0, 0)"), 0);
  assert.equal(luminance("rgb(255, 255, 255)"), 1);
  assert.ok(luminance("rgb(232, 226, 214)") > luminance("rgb(60, 64, 70)"));
  assert.throws(() => luminance("var(--bar)"), /colour/);
});

test("the ten pages, three widths and two phone sizes from the brief", () => {
  assert.deepEqual(PAGES.map((p) => p.path), [
    "/economy/gsdp/maharashtra/", "/economy/gsdp/assam/", "/economy/per-capita-income/bihar/", "/economy/richest-state/",
    "/economy/poorest-state/", "/economy/gsdp/ranking/", "/economy/per-capita-income/ranking/", "/economy/gdp-base-year/", "/tools/inflation-calculator/", "/",
  ]);
  assert.deepEqual(PAGES.filter((p) => p.state).map((p) => p.path), ["/economy/gsdp/maharashtra/", "/economy/gsdp/assam/", "/economy/per-capita-income/bihar/"]);
  assert.deepEqual(PAGES.filter((p) => !p.share).map((p) => p.path), ["/"]);
  assert.deepEqual(WIDTHS.map((w) => w.width), [360, 390, 1280]);
  assert.deepEqual(PHONES, [{ width: 390, height: 844 }, { width: 360, height: 740 }]);
  for (const ph of PHONES) assert.ok(WIDTHS.some((w) => w.width === ph.width && w.height === ph.height), `${ph.width} is a checked width`);
  assert.equal(reportName("/economy/gsdp/assam/", 360), "gsdp-assam-360.png");
  assert.equal(reportName("/", 1280), "home-1280.png");
});

// Audit shapes as Lighthouse 13.9.1 writes them (lcp-breakdown-insight replaces largest-contentful-paint-element,
// network-dependency-tree-insight replaces critical-request-chains).
const node = { type: "node", selector: "div.page > div.hero > div.htext > p.answer", snippet: '<p class="answer">', nodeLabel: "Assam's GDP …" };
const subparts = { type: "table", items: [{ subpart: "timeToFirstByte", duration: 3.702 }, { subpart: "elementRenderDelay", duration: 95.64 }] };
const O = "http://127.0.0.1:4173";
const tree = {
  type: "list", items: [{ type: "list-section", value: { type: "network-tree", longestChain: { duration: 26 }, chains: {
    A: { url: `${O}/economy/gsdp/assam/`, navStartToEndTime: 24, transferSize: 77851, isLongest: true, children: {
      B: { url: `${O}/_astro/page.css`, navStartToEndTime: 26, transferSize: 15139, isLongest: true, children: {} },
      C: { url: `${O}/js/theme.js`, navStartToEndTime: 25, transferSize: 1394, children: {} },
    } },
  } } }, { type: "list-section", value: { type: "text", value: "No origins were preconnected" } }],
};

test("lcpElement: the LCP node and its subparts, from either audit name", () => {
  const want = { selector: node.selector, snippet: node.snippet, label: node.nodeLabel, subparts_ms: { timeToFirstByte: 4, elementRenderDelay: 96 } };
  assert.deepEqual(lcpElement({ "lcp-breakdown-insight": { details: { type: "list", items: [subparts, node] } } }), want);
  assert.deepEqual(lcpElement({ "largest-contentful-paint-element": { details: { type: "list", items: [{ type: "table", items: [{ node }] }] } } }),
    { selector: node.selector, snippet: node.snippet, label: node.nodeLabel, subparts_ms: {} });
  assert.equal(lcpElement({}), null);
  assert.equal(lcpElement({ "lcp-breakdown-insight": { details: undefined } }), null);
});

test("requestChain: request count, bytes and the longest chain with the local origin removed", () => {
  assert.deepEqual(requestChain({ "network-dependency-tree-insight": { details: tree } }, O), {
    requests: 3, kb: 92.2, longest_ms: 26,
    longest: [{ url: "/economy/gsdp/assam/", end_ms: 24, kb: 76 }, { url: "/_astro/page.css", end_ms: 26, kb: 14.8 }],
  });
  assert.equal(requestChain({}, O), null);
});

test("tableScroll: a wrapper that scrolls sideways fails, a table that fits passes", () => {
  const fit = { sw: 328, cw: 328, wsw: 328, wcw: 328, right: 358, wright: 358 };
  assert.equal(tableScroll(fit), null);
  assert.deepEqual(tableScroll({ ...fit, sw: 900, cw: 900, wsw: 900 }), { sw: 900, cw: 328 });
  assert.deepEqual(tableScroll({ ...fit, sw: 400 }), { sw: 400, cw: 328 });
  assert.deepEqual(tableScroll({ ...fit, right: 900 }), { sw: 900, cw: 358 });
  assert.equal(tableScroll({ ...fit, right: 359 }), null);
  const wide = { ...fit, wide: true, inner: 360, sw: 1100, cw: 1100, wsw: 1100, right: 1130 };
  assert.equal(tableScroll(wide), null, "a state-by-year table scrolls inside its frame");
  assert.deepEqual(tableScroll({ ...wide, wright: 1130 }), { sw: 1130, cw: 360 }, "its frame must fit the window");
});


// Owner review 2026-12-23 (items 1, 4, 5, 15, 16).
test("pages without a rail: <main> is the full content column; content pages agree on main's left edge", () => {
  const rail = { left: 96, width: 740, content: 1088, pageLeft: 96 }, full = { left: 96, width: 1088, content: 1088, pageLeft: 96 };
  const pages = { "/economy/gsdp/assam/": rail, "/tools/inflation-calculator/": rail, "/": full, "/about/": full };
  assert.deepEqual(layoutProblems(pages, ["/", "/about/"]), []);
  assert.deepEqual(layoutProblems({ ...pages, "/": rail }, ["/", "/about/"]),
    ["/ at 1280: main is 740 px wide, not the full content column (1088 px)"]);
  assert.deepEqual(layoutProblems({ ...pages, "/about/": { ...full, left: 120 } }, ["/", "/about/"]),
    ["/about/ at 1280: main starts at x=120, not at the content column's left edge (x=96)"]);
  assert.deepEqual(layoutProblems({ ...pages, "/tools/inflation-calculator/": { ...rail, left: 90 } }, ["/", "/about/"]),
    ["content pages disagree on main's left edge at 1280: 96, 90"]);
});

test("ranking hero at 1280: the stand follows the answer by the row gap, not the map's height", () => {
  assert.equal(heroGapProblem("/economy/richest-state/", 28), null);
  assert.equal(heroGapProblem("/economy/richest-state/", HERO_GAP_MAX), null);
  assert.equal(heroGapProblem("/economy/richest-state/", 114), `/economy/richest-state/ at 1280: 114 px between the answer and "The two measures" (at most ${HERO_GAP_MAX})`);
});

test("ranking bars on a phone: each value on one line and inside its row", () => {
  assert.deepEqual(barValueProblems("/economy/richest-state/ at 390", [{ text: "46.22", lines: 1, right: 300, row: 358 }]), []);
  assert.deepEqual(barValueProblems("/x at 360", [{ text: "₹46.22 lakh crore", lines: 2, right: 300, row: 358 }, { text: "6,46,183", lines: 1, right: 362, row: 358 }]),
    ['/x at 360: bar value "₹46.22 lakh crore" wraps onto 2 lines', '/x at 360: bar value "6,46,183" ends at 362, past its row (358)']);
});

test("home map: shaded (at least five fills), not one flat fill", () => {
  assert.equal(homeShadeProblem(["rgb(1, 1, 1)", "rgb(2, 2, 2)", "rgb(3, 3, 3)", "rgb(4, 4, 4)", "rgb(5, 5, 5)", "rgb(5, 5, 5)"], "/ light"), null);
  assert.equal(homeShadeProblem(["rgb(96, 99, 102)", "rgb(96, 99, 102)"], "/ light"), "/ light: the home map has 1 state fill(s), not the five shades of the state maps");
});

test("the favicon is no longer exempt: a 404 for /favicon.ico is a page error", () => {
  assert.equal(bc.BROWSER_FAVICON, undefined);
});

test("internal links: a click must open the linked page; hover must change the text colour (Task 19)", () => {
  assert.equal(bc.navProblem("x", "/economy/gsdp/goa/", "http://127.0.0.1:4173/economy/gsdp/goa/"), null);
  assert.match(bc.navProblem("map click on /a/", "/economy/gsdp/goa/", "http://127.0.0.1:4173/a/"), /opened \/a\/, not \/economy\/gsdp\/goa\//);
  assert.equal(bc.hoverProblem("x", { color: "rgb(20, 20, 20)", line: "underline" }, { color: "rgb(29, 79, 145)", line: "underline" }), null);
  assert.match(bc.hoverProblem("x", { color: "rgb(20, 20, 20)", line: "underline" }, { color: "rgb(20, 20, 20)", line: "underline" }), /same colour/);
  assert.match(bc.hoverProblem("x", { color: "rgb(20, 20, 20)", line: "none" }, { color: "rgb(29, 79, 145)", line: "underline" }), /no underline at rest/);
  assert.match(bc.hoverProblem("x", { color: "rgb(255, 255, 255)", line: "underline" }, { color: "rgb(20, 20, 20)", line: "underline" }, "rgb(29, 79, 145)"), /is not --link/);
  assert.equal(bc.hoverProblem("x", { color: "rgb(255, 255, 255)", line: "underline" }, { color: "rgb(29, 79, 145)", line: "underline" }, "rgb(29, 79, 145)"), null);
  assert.deepEqual(bc.LINK_CHECKS.map((c) => c.path), ["/economy/gsdp/maharashtra/", "/economy/richest-state/"]);
});

test("keyboard focus on a map state shows a ring: an outline, or share.js's drawn ring (Task 19 fix)", () => {
  assert.equal(bc.focusProblem("x", { outline: "auto", width: "2px", drawn: false }), null);
  assert.equal(bc.focusProblem("x", { outline: "none", width: "0px", drawn: true }), null);
  assert.match(bc.focusProblem("/ at 1280: map state", { outline: "none", width: "0px", drawn: false }), /no visible focus ring/);
  assert.match(bc.focusProblem("x", { outline: "solid", width: "0px", drawn: false }), /no visible focus ring/);
});

test("ranking table (design polish 2026-12-24): 10 rows and Show all, all rows when expanded or without JavaScript", () => {
  assert.deepEqual(bc.RANKING, bc.MORE_PAGES);
  assert.equal(bc.MORE_ROWS, 10);
  const btn = (visible, text, expanded) => ({ visible, text, expanded });
  assert.deepEqual(bc.moreProblems("r at 390", "collapsed", { rows: 36, visible: 10, button: btn(true, "Show all 36 states and UTs", "false") }), []);
  assert.deepEqual(bc.moreProblems("r at 390", "expanded", { rows: 36, visible: 36, button: btn(true, "Show fewer", "true") }), []);
  assert.deepEqual(bc.moreProblems("r at 390", "nojs", { rows: 36, visible: 36, button: btn(false, "Show all 36 states and UTs", "false") }), []);
  assert.deepEqual(bc.moreProblems("r", "collapsed", { rows: 36, visible: 36, button: btn(false, "Show all 35 states and UTs", "true") }), [
    "r (collapsed): 36 rows visible, not 10", "r (collapsed): the Show all button is not visible",
    'r (collapsed): button reads "Show all 35 states and UTs", not "Show all 36 states and UTs"', "r (collapsed): aria-expanded is true, not false"]);
  assert.deepEqual(bc.moreProblems("r", "expanded", { rows: 36, visible: 10, button: btn(true, "Show all 36 states and UTs", "false") }), [
    "r (expanded): 10 rows visible, not 36", 'r (expanded): button reads "Show all 36 states and UTs", not "Show fewer"', "r (expanded): aria-expanded is false, not true"]);
  assert.deepEqual(bc.moreProblems("r", "nojs", { rows: 36, visible: 10, button: btn(true, "Show all 36 states and UTs", "false") }), [
    "r (nojs): 10 rows visible, not 36", "r (nojs): the button shows without JavaScript"]);
});

test("year table at 1280: one line per row (growth beside the value), under YEAR_ROW_MAX", () => {
  assert.equal(bc.yearRowProblem("/economy/gsdp/maharashtra/ at 1280", 46.1), null);
  assert.equal(bc.yearRowProblem("m at 1280", 66.2), `m at 1280: the year table's tallest row is 66.2 px (at most ${bc.YEAR_ROW_MAX})`);
  assert.ok(bc.YEAR_ROW_MAX >= 47 && bc.YEAR_ROW_MAX < 60);
});

test("share pictures (fix round 1): no two text lines overlap, no rule crosses text, nothing leaves the image", () => {
  const t = (s, l, r, top, bottom) => ({ kind: "text", t: s, l, r, top, bottom });
  const rule = (l, r, top, bottom) => ({ kind: "rule", t: "rule", l, r, top, bottom });
  assert.deepEqual(bc.overlapProblems("p", [t("a", 10, 100, 10, 40), t("b", 10, 100, 41, 70), rule(10, 400, 80, 82)], 1200, 675), []);
  assert.deepEqual(bc.overlapProblems("p", [t("Maharashtra", 10, 100, 10, 40), t("indicharts.com", 10, 300, 30, 60)], 1200, 675),
    ['p: "Maharashtra" overlaps "indicharts.com"']);
  assert.deepEqual(bc.overlapProblems("p", [t("indicharts.com", 10, 300, 30, 60), rule(10, 400, 50, 52)], 1200, 675),
    ['p: a rule at y=50 crosses "indicharts.com"']);
  assert.deepEqual(bc.overlapProblems("p", [t("Source", 10, 300, 660, 690)], 1200, 675), ['p: "Source" leaves the 1200 x 675 image']);
  const img = (l, r, top, bottom) => ({ kind: "image", t: "image", l, r, top, bottom });
  assert.deepEqual(bc.overlapProblems("p", [t("Note", 10, 300, 600, 620), img(10, 1000, 100, 590)], 1080, 1350), []);
  assert.deepEqual(bc.overlapProblems("p", [t("Note", 10, 300, 600, 620), img(10, 1000, 100, 610)], 1080, 1350), ['p: the chart image covers "Note"']);
  assert.deepEqual(bc.overlapProblems("p", [img(10, 1000, 700, 650)], 1080, 1350), ["p: the chart image has no height (-50 px)"]);
  assert.deepEqual(bc.overlapProblems("p", [t("a", 10, 100, 10, 40), t("b", 99.5, 200, 10, 40)], 1200, 675), [], "a touch under 1 px is not an overlap");
  assert.ok(bc.PICTURE_PAGES.some((p) => p.path === "/economy/gsdp/maharashtra/") && bc.PICTURE_PAGES.some((p) => p.path === "/economy/gsdp/assam/"));
  assert.deepEqual(bc.PICTURE_SIZES, ["1200x675", "1080x1350", "1080x1920"]);
});

test("Pulse promo (2026-12-26): pages, widths and themes checked; fixed heights by kind and width", () => {
  assert.deepEqual(bc.PROMO_PAGES, ["/economy/gsdp/maharashtra/", "/economy/richest-state/", "/"]);
  assert.deepEqual(bc.PROMO_WIDTHS, [360, 390, 1280]);
  assert.deepEqual(bc.PROMO_SCHEMES, ["light", "dark"]);
  assert.deepEqual(bc.promoSize("in", 360), { h: 300 });
  assert.deepEqual(bc.promoSize("in", 639), { h: 300 });
  assert.deepEqual(bc.promoSize("in", 640), { h: 280 });
  assert.deepEqual(bc.promoSize("side", 1280), { h: 600, w: 300 });
});

test("promoProblems: a wrong height or width, a line wider than the box, content below the box", () => {
  const ok = { kind: "in", v: "B", h: 300, w: 358, right: 374, bottom: 600, lines: [{ text: "GSTIN checked.", sw: 90, cw: 90, right: 200 }], contentBottom: 580 };
  assert.deepEqual(bc.promoProblems("/x at 390", 390, ok), []);
  assert.match(bc.promoProblems("/x at 390", 390, { ...ok, h: 320 })[0], /in promo B is 320 px high, not 300/);
  assert.match(bc.promoProblems("/x at 1280", 1280, { ...ok, kind: "side", h: 600, w: 290 })[0], /side promo B is 290 px wide, not 300/);
  assert.match(bc.promoProblems("/x", 390, { ...ok, lines: [{ text: "long", sw: 120, cw: 90, right: 200 }] })[0], /"long" overflows its line/);
  assert.match(bc.promoProblems("/x", 390, { ...ok, lines: [{ text: "wide", sw: 90, cw: 90, right: 380 }] })[0], /"wide" ends at 380, past the box/);
  assert.match(bc.promoProblems("/x", 390, { ...ok, contentBottom: 610 })[0], /content ends at 610, below the box \(600\)/);
  // fix round 2: nothing may end right of the box either (a badge row wider than a 320 px box)
  assert.match(bc.promoProblems("/x", 390, { ...ok, contentRight: 388 })[0], /content ends at 388, right of the box \(374\)/);
  // grown: larger text or a narrow screen may make the box taller than its reserved height, never shorter
  assert.deepEqual(bc.promoProblems("/x", 360, { ...ok, h: 340, bottom: 640 }, { grow: true }), []);
  assert.match(bc.promoProblems("/x", 360, { ...ok, h: 290 }, { grow: true })[0], /in promo B is 290 px high, under 300/);
});

test("Pulse promo fix round 2: at 320 px, and at 360 px with 115 % text, the call to action stays inside the box", () => {
  assert.deepEqual(bc.PROMO_FIT, [{ width: 320, text: 1 }, { width: 360, text: 1.15 }]);
  assert.deepEqual(bc.PROMO_FIT_PAGES, ["/economy/gsdp/andaman-and-nicobar-islands/", "/economy/gsdp/maharashtra/", "/economy/richest-state/"]);
  // every variant in both kinds at its reserved size, on a desktop and a touch screen with both badges (staging preview)
  assert.equal(bc.PROMO_PREVIEW, "/admin/promo/");
});

test("storeProblems: desktop shows the website button only; an iPhone the App Store badge; Android Google Play", () => {
  assert.deepEqual(bc.STORE_DEVICES.map((d) => d.name), ["desktop", "iPhone", "Android", "iPad"]);
  // fix round 2: an iPad in landscape (1180 px, touch, iPad user agent) shows the rail, and its sidebar promo too
  // must show the App Store badge
  const ipad = bc.STORE_DEVICES.find((d) => d.name === "iPad");
  assert.equal(ipad.device.viewport.width, 1180);
  assert.ok(ipad.device.hasTouch && /iPad/.test(ipad.device.userAgent));
  assert.deepEqual(ipad.want, { web: false, ios: true, play: false });
  assert.equal(ipad.side, true);
  assert.deepEqual(bc.storeProblems("x", "desktop", { web: true, ios: false, play: false }), []);
  assert.deepEqual(bc.storeProblems("x", "iPhone", { web: false, ios: true, play: false }), []);
  assert.deepEqual(bc.storeProblems("x", "Android", { web: false, ios: false, play: true }), []);
  assert.deepEqual(bc.storeProblems("x", "iPhone", { web: false, ios: true, play: true }), ["x (iPhone): the Google Play badge shows"]);
  assert.deepEqual(bc.storeProblems("x", "desktop", { web: false, ios: true, play: true }),
    ["x (desktop): the website button does not show", "x (desktop): the App Store badge shows", "x (desktop): the Google Play badge shows"]);
});
