import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { checkSite } from "../scripts/page_checks.mjs";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const LD = (o) => `<script type="application/ld+json">${JSON.stringify(o)}</script>`;
const DATASET = { "@type": "Dataset", name: "n", description: "d", creator: { "@type": "Organization", name: "o" },
  distribution: { "@type": "DataDownload", contentUrl: "https://media.indicharts.com/csv/x.csv" }, temporalCoverage: "2020/2021", spatialCoverage: "India",
  license: { "@type": "CreativeWork", name: "t", url: "https://indicharts.com/terms/" } };

const GOOD = `<html><head>${LD({ "@graph": [DATASET, { "@type": "BreadcrumbList", itemListElement: [{}, {}] }] })}</head><body>
<h1>GDP of Assam</h1><p class="answer">Assam was 17th.</p><figure class="mapfig"><svg></svg></figure>
<table><tr><td>1</td></tr></table><section class="summary" id="summary"><p>Text.</p></section>
<section id="method"><details><summary>Why is this?</summary><p>x</p></details><label>Is it so?</label></section>
<a href="/economy/richest-state/">r</a><a href="/">h</a></body></html>`;
const OTHER = (body = "") => `<html><body><h1>Other</h1><p>Plain text.</p>${body}<a href="/economy/gsdp/assam/">a</a></body></html>`;

// A tmp tree: <root>/dist (pages), <root>/.media (media), <root>/.facts/text-standard.json.
function build(pages = {}, media = {}) {
  const root = mkdtempSync(join(tmpdir(), "pc-"));
  mkdirSync(join(root, ".facts"));
  writeFileSync(join(root, ".facts", "text-standard.json"), JSON.stringify({ banned: ["we", "our", "don't worry", "just"] }));
  const all = { "economy/gsdp/assam/index.html": GOOD, "economy/richest-state/index.html": GOOD.replace('href="/economy/richest-state/"', 'href="/economy/gsdp/assam/"'),
    "index.html": OTHER('<a href="/economy/richest-state/">r</a>'), ...pages };
  for (const [p, body] of Object.entries(all)) { mkdirSync(dirname(join(root, "dist", p)), { recursive: true }); writeFileSync(join(root, "dist", p), body); }
  for (const [p, body] of Object.entries(media)) { mkdirSync(dirname(join(root, ".media", p)), { recursive: true }); writeFileSync(join(root, ".media", p), body); }
  mkdirSync(join(root, ".media"), { recursive: true });
  return { dist: join(root, "dist"), media: join(root, ".media") };
}
const run = (b) => checkSite(b.dist, b.media, "staging");
const has = (problems, re) => assert.ok(problems.some((p) => re.test(p)), `${re}: ${JSON.stringify(problems)}`);
// "index.html" links to richest-state; assam links to richest-state; richest links to assam: nothing is orphaned.
const withMedia = () => build({}, { "csv/x.csv": "a" });

test("a good fixture site has no problems", () => assert.deepEqual(run(withMedia()), []));

test("style=, inline script and onclick each give a problem", () => {
  has(run(build({ "x/index.html": OTHER('<p style="color:red">x</p>') })), /style=/);
  has(run(build({ "x/index.html": OTHER("<script>alert(1)</script>") })), /inline <script>/);
  has(run(build({ "x/index.html": OTHER('<button onclick="go()">x</button>') })), /event handler/);
  assert.deepEqual(run(build({ "x/index.html": OTHER('<script src="/a.js"></script>'), "a.js": "" }, {})).filter((p) => /script/.test(p)), []);
});

test("a banned word in visible text gives a problem, but not inside ld+json", () => {
  has(run(build({ "x/index.html": OTHER("<p>We think so.</p>") })), /banned word "we"/);
  has(run(build({ "x/index.html": OTHER("<p>Don&#39;t worry.</p>") })), /don't worry/);
  assert.deepEqual(run(build({ "x/index.html": OTHER(LD({ description: "we just our" })) })).filter((p) => /banned/.test(p)), []);
  assert.deepEqual(run(build({ "x/index.html": OTHER("<p>Western justice, answer.</p>") })).filter((p) => /banned/.test(p)), []);
});

test("contractions of a banned word give a problem", () => {
  has(run(build({ "x/index.html": OTHER("<p>We're sure.</p>") })), /banned word "we"/);
  has(run(build({ "x/index.html": OTHER("<p>We\u2019ve seen it.</p>") })), /banned word "we"/);
});

test("banned words apply inside summary and label; only the ? rule exempts them", () => {
  has(run(build({ "x/index.html": OTHER("<details><summary>Is our data just right</summary></details>") })), /banned word "our"/);
  has(run(build({ "x/index.html": OTHER("<label>Pick just one</label>") })), /banned word "just"/);
  assert.deepEqual(run(build({ "x/index.html": OTHER("<details><summary>What is X?</summary></details>") })).filter((p) => /banned|question/.test(p)), []);
});

test("media addresses in data-csv-url and data-card are checked", () => {
  const bad = (attrs) => run(build({ "x/index.html": OTHER(`<div ${attrs}></div>`) }, { "csv/x.csv": "a" }));
  has(bad('data-csv-url="/media/csv/gone.csv"'), /gone\.csv/);
  has(bad('data-csv-url="https://media.indicharts.com/csv/gone.csv"'), /gone\.csv/);
  has(bad('data-media="/media" data-card="cards/gone.png"'), /gone\.png/);
  has(bad('data-media="https://media.indicharts.com" data-card="cards/gone.png"'), /gone\.png/);
  const ok = run(build({ "x/index.html": OTHER('<div data-media="/media" data-csv-url="/media/csv/x.csv" data-card="csv/x.csv"></div>') }, { "csv/x.csv": "a" }));
  assert.deepEqual(ok.filter((p) => /^\/x\//.test(p) && !/no other page/.test(p)), []);
});

test("a ? outside summary and label gives a problem; inside it passes", () => {
  has(run(build({ "x/index.html": OTHER("<p>Why?</p>") })), /question mark/);
  assert.deepEqual(run(build({ "x/index.html": OTHER("<details><summary>Why?</summary></details><label>Which?</label>") })).filter((p) => /question/.test(p)), []);
});

test("a missing #method gives a problem; a second h1 gives one", () => {
  has(run(build({ "economy/gsdp/bihar/index.html": GOOD.replace('id="method"', 'id="m"').replace('<a href="/economy/richest-state/">r</a>', '<a href="/">h</a>') })), /#method/);
  has(run(build({ "economy/gsdp/bihar/index.html": GOOD.replace("</section>", "<h1>two</h1></section>") })), /exactly one <h1>/);
});

test("section checks apply to content pages only, by path", () => {
  assert.deepEqual(run(build({ "about/index.html": "<html><body><h1>About</h1><a href='/'>h</a></body></html>" })).filter((p) => /about/.test(p) && /missing/.test(p)), []);
});

test("a broken link, a missing #fragment and a missing media file give problems", () => {
  has(run(build({ "x/index.html": OTHER('<a href="/economy/gsdp/nowhere/">n</a>') })), /nowhere/);
  has(run(build({ "x/index.html": OTHER('<a href="/economy/gsdp/assam/#nope">n</a>') })), /id "nope"/);
  has(run(build({ "x/index.html": OTHER('<a href="#nope">n</a>') })), /"#nope"/);
  has(run(build({ "x/index.html": OTHER('<img src="https://media.indicharts.com/cards/gone.png">') }, { "csv/x.csv": "a" })), /gone\.png/);
  assert.deepEqual(run(build({ "x/index.html": OTHER('<a href="/economy/gsdp/assam/#summary">n</a><img src="https://media.indicharts.com/csv/x.csv">') }, { "csv/x.csv": "a" })).filter((p) => /x\//.test(p) && !/no other page/.test(p)), []);
});

test("relative links resolve from the page's own directory: a typo gives a problem, a good one counts as inbound", () => {
  has(run(build({ "economy/gsdp/goa/index.html": OTHER('<a href="../asam/">a</a>') }, { "csv/x.csv": "a" })), /^\/economy\/gsdp\/goa\/: href="\.\.\/asam\/": no such file/);
  has(run(build({ "economy/gsdp/goa/index.html": OTHER('<a href="../assam/#nope">a</a>') }, { "csv/x.csv": "a" })), /id "nope"/);
  // goa is reached only by a relative link from assam: not an orphan
  const assam = GOOD.replace('<a href="/">h</a>', '<a href="/">h</a><a href="../goa/">g</a>');
  assert.deepEqual(run(build({ "economy/gsdp/assam/index.html": assam, "economy/gsdp/goa/index.html": GOOD }, { "csv/x.csv": "a" })), []);
  // other schemes are not files: mailto, https
  assert.deepEqual(run(build({ "x/index.html": OTHER('<a href="mailto:a@b.c">m</a><a href="https://example.org/x">e</a>') }, { "csv/x.csv": "a" })).filter((p) => /mailto|example/.test(p)), []);
});

test("an orphan page gives a problem; embed, 404 and admin are exempt", () => {
  const pages = { "lonely/index.html": OTHER(), "embed/index.html": "<html><body>e</body></html>", "404.html": "<html><body>x</body></html>", "admin/index.html": "<html><body>a</body></html>" };
  const problems = run(build(pages, { "csv/x.csv": "a" }));
  has(problems, /^\/lonely\/: no other page links/);
  assert.deepEqual(problems.filter((p) => /embed|404|admin/.test(p)), []);
});

test("a Dataset without creator or license, a one-item breadcrumb and an incomplete Organization give problems", () => {
  const { creator, ...noCreator } = DATASET;
  has(run(build({ "x/index.html": OTHER(LD(noCreator)) })), /Dataset needs creator/);
  const { license, ...noLicense } = DATASET;
  has(run(build({ "x/index.html": OTHER(LD(noLicense)) })), /Dataset needs license/);
  has(run(build({ "x/index.html": OTHER(LD({ ...DATASET, distribution: {} })) })), /contentUrl/);
  has(run(build({ "x/index.html": OTHER(LD({ "@type": "BreadcrumbList", itemListElement: [{}] })) })), /BreadcrumbList/);
  has(run(build({ "x/index.html": OTHER(LD({ "@type": "Organization", name: "o" })) })), /Organization needs url/);
  has(run(build({ "x/index.html": OTHER('<script type="application/ld+json">{oops</script>') })), /does not parse/);
});

test("missing text standard and unknown environment throw", () => {
  const b = build();
  assert.throws(() => checkSite(b.dist, b.media, "prod"), /unknown environment/);
  assert.throws(() => checkSite(b.dist, b.media, "staging", join(b.dist, "none.json")), /text standard not found/);
});

test("the real staging build has no problems", { skip: !existsSync(join(ROOT, "site", "dist", "index.html")) && "site/dist is missing: build the site first" }, () => {
  assert.deepEqual(checkSite(join(ROOT, "site", "dist"), join(ROOT, "site", ".media"), "staging"), []);
});
