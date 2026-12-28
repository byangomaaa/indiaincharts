// The media step (site/scripts/media.ts): cards, CSVs and embed SVGs under MEDIA_OUT with content-hashed names, the
// names in media.json for the pages, embed/index.json for the embed page, and manifest.json with first-served dates.
// Runs the script on a copy of the generated site/.facts, so it runs where a build runs.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { toCsv } from "../src/lib/csv.ts";
import { esc } from "../src/lib/text.ts";

const built = process.env.INDICHARTS_ENV
  ? {} : { skip: "INDICHARTS_ENV is not set: no generated facts to read (CI generates them before a build)" };

const siteDir = fileURLToPath(new URL("..", import.meta.url));
const NAME = /^(cards|csv|embed)\/[a-z0-9-]+\.[0-9a-f]{8}\.(png|csv|svg)$/;
const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());

function run(out: string): string {
  const facts = mkdtempSync(join(tmpdir(), "mfacts-"));
  for (const f of readdirSync(join(siteDir, ".facts"))) if (f.endsWith(".json") && f !== "media.json") cpSync(join(siteDir, ".facts", f), join(facts, f));
  execFileSync(process.execPath, ["scripts/media.ts"], { cwd: siteDir, env: { ...process.env, INDICHARTS_ENV: "staging", INDICHARTS_FACTS: facts, MEDIA_OUT: out }, stdio: "pipe" });
  return facts;
}

const files = (out: string, sub: string) => existsSync(join(out, sub)) ? readdirSync(join(out, sub)).sort() : [];
const json = (p: string) => JSON.parse(readFileSync(p, "utf8"));
// Income pages come in batches (pipeline income.RELEASED), so their number is read from the facts.
const income = () => (json(join(siteDir, ".facts", "site.json")).pages as { kind: string }[]).filter((p) => p.kind === "income").length;

let first: { out: string; facts: string } | null = null;
const once = () => {
  if (!first) { const out = mkdtempSync(join(tmpdir(), "media-")); first = { out, facts: run(out) }; }
  return first;
};

test("media.json names a card and a CSV for every page, an embed for every state and income page, and the brand card", built, () => {
  const { facts } = once();
  const media = json(join(facts, "media.json"));
  const site = json(join(facts, "site.json"));
  assert.equal(Object.keys(media).length, 39 + income());
  assert.match(media.site.card, NAME);
  for (const p of site.pages) {
    const m = media[p.page_id];
    assert.ok(m, p.page_id);
    assert.match(m.card, NAME); assert.match(m.csv, NAME);
    assert.ok(m.card.startsWith(`cards/${p.page_id}.`) && m.csv.startsWith(`csv/${p.page_id}.`), p.page_id);
    if (p.kind === "state" || p.kind === "income") assert.ok(m.embed.startsWith(`embed/${p.page_id}.`), p.page_id);
    else assert.ok(!("embed" in m), p.page_id);
  }
});

test("every file is named by the first 8 hex characters of its SHA-256", built, () => {
  const { out } = once();
  for (const sub of ["cards", "csv", "embed"]) for (const f of files(out, sub)) {
    if (f === "index.json") continue;
    const rel = `${sub}/${f}`;
    assert.match(rel, NAME);
    const h8 = createHash("sha256").update(readFileSync(join(out, rel))).digest("hex").slice(0, 8);
    assert.ok(f.includes(`.${h8}.`), rel);
  }
  assert.equal(files(out, "cards").length, 39 + income());
});

test("one CSV per page built from the facts csv, RFC 4180, the last column page", built, () => {
  const { out, facts } = once();
  const media = json(join(facts, "media.json"));
  assert.equal(files(out, "csv").length, 38 + income());
  for (const p of json(join(facts, "site.json")).pages) {
    const f = json(join(facts, `${p.page_id}.json`));
    const text = readFileSync(join(out, media[p.page_id].csv), "utf8");
    assert.equal(text, toCsv(f.csv.header, f.csv.rows), p.page_id);
    assert.equal(text.split("\n")[0].split(",").at(-1), "page", p.page_id);
  }
});

test("embed SVGs and index.json: chart id to the SVG path under the media address", built, () => {
  const { out, facts } = once();
  const media = json(join(facts, "media.json"));
  const svgs = files(out, "embed").filter((f) => f.endsWith(".svg"));
  assert.equal(svgs.length, 32 + income());
  const index = json(join(out, "embed", "index.json"));
  assert.equal(Object.keys(index).length, 32 + income());
  for (const [id, path] of Object.entries(index)) assert.equal(path, media[id].embed, id);
});

test("an embed SVG paints itself (no class, no style) and carries the title, credit and page address", built, () => {
  const { out, facts } = once();
  const media = json(join(facts, "media.json"));
  const f = json(join(facts, "gsdp-maharashtra.json"));
  const svg = readFileSync(join(out, media["gsdp-maharashtra"].embed), "utf8");
  assert.ok(svg.startsWith('<svg xmlns="http://www.w3.org/2000/svg"'));
  assert.doesNotMatch(svg, /\sclass=|\sstyle=|<style|<script|visibility="hidden"/);
  assert.ok(svg.includes(esc(f.texts.trend_title)));
  assert.ok(svg.includes(esc(f.captions.trend)) && svg.includes("Chart: IndiCharts, CC BY 4.0"));
  assert.ok(svg.includes(">indicharts.com/economy/gsdp/maharashtra/<"));
  assert.ok(svg.includes('href="https://indicharts.com/economy/gsdp/maharashtra/"'));
  assert.ok(svg.includes(`>${esc(f.trend.labels.nominal)}<`));
});

test("manifest.json lists every file, first served today", built, () => {
  const { out } = once();
  const m = json(join(out, "manifest.json"));
  const all = ["cards", "csv", "embed"].flatMap((s) => files(out, s).filter((f) => f !== "index.json").map((f) => `${s}/${f}`)).sort();
  assert.deepEqual(Object.keys(m.files).sort(), all);
  for (const v of Object.values(m.files) as { first_served: string }[]) assert.equal(v.first_served, today);
});

test("a second run gives the same names and bytes, keeps first-served dates and drops stale files", built, () => {
  const { out } = once();
  const out2 = mkdtempSync(join(tmpdir(), "media2-"));
  const old = json(join(out, "manifest.json"));
  const kept = Object.keys(old.files)[0];
  mkdirSync(join(out2, "cards"));
  writeFileSync(join(out2, "cards", "stale.00000000.png"), "x");
  writeFileSync(join(out2, "manifest.json"), JSON.stringify({ files: { [kept]: { first_served: "2026-01-01" }, "cards/gone.11111111.png": { first_served: "2026-01-01" } } }));
  run(out2);
  for (const sub of ["cards", "csv", "embed"]) {
    assert.deepEqual(files(out2, sub), files(out, sub), sub);
    for (const f of files(out, sub)) assert.ok(readFileSync(join(out, sub, f)).equals(readFileSync(join(out2, sub, f))), `${sub}/${f}`);
  }
  const m2 = json(join(out2, "manifest.json"));
  assert.equal(m2.files[kept].first_served, "2026-01-01");
  assert.ok(!("cards/gone.11111111.png" in m2.files));
  assert.deepEqual(Object.keys(m2.files).sort(), Object.keys(old.files).sort());
});

test("a relative MEDIA_OUT is refused (it must be absolute)", built, () => {
  assert.throws(() => execFileSync(process.execPath, ["scripts/media.ts"], { cwd: siteDir, env: { ...process.env, INDICHARTS_ENV: "staging", INDICHARTS_FACTS: mkdtempSync(join(tmpdir(), "mrel-")), MEDIA_OUT: "rel/media" }, stdio: "pipe" }), /absolute/);
});
