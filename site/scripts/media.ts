// The media step (spec §3), run by `npm run build` before astro build, because the pages need the hashed names:
//   cards/{page_id}.{h8}.png   one 1200 × 675 share card per content page, plus cards/site.{h8}.png (brand card)
//   csv/{page_id}.{h8}.csv     the page's table (facts csv), RFC 4180, \n line ends
//   embed/{page_id}.{h8}.svg   the state trend chart for the embed page, and embed/index.json ({chart_id: file})
//   manifest.json              {"files": {name: {"first_served": "YYYY-MM-DD"}}}
// under MEDIA_OUT (default site/.media/), and the names in {facts}/media.json for the pages (facts.ts loadMedia).
// Names and bytes depend only on the facts; the manifest's first-served date (today in India for a new file, kept from
// the existing manifest for a file already listed) is the only date.
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { isAbsolute, join } from "node:path";
import { fileURLToPath } from "node:url";
import { FACTS_DIR, loadPage, loadSite, type PageMedia } from "../src/lib/facts.ts";
import { brandSvg, cardPng, cardSvg } from "../src/cards/card.ts";
import { embedSvg } from "../src/lib/trend.ts";
import { toCsv } from "../src/lib/csv.ts";
import { hashName } from "../src/lib/media.ts";

// MEDIA_OUT must be absolute (infra/scripts/finalize.mjs reads the same variable from another directory).
if (process.env.MEDIA_OUT && !isAbsolute(process.env.MEDIA_OUT))
  throw new Error(`MEDIA_OUT must be an absolute path, got "${process.env.MEDIA_OUT}"`);
const OUT = process.env.MEDIA_OUT || fileURLToPath(new URL("../.media/", import.meta.url));
const SUBDIRS = ["cards", "csv", "embed"];
const today = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Kolkata" }).format(new Date());
const enc = new TextEncoder();

// Stale names from an earlier run are removed; the manifest is read before it is rewritten.
const manifestPath = join(OUT, "manifest.json");
const before: Record<string, { first_served: string }> = existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, "utf8")).files ?? {} : {};
for (const d of SUBDIRS) { rmSync(join(OUT, d), { recursive: true, force: true }); mkdirSync(join(OUT, d), { recursive: true }); }

const files: string[] = [];
function put(prefix: string, id: string, ext: string, bytes: Uint8Array): string {
  const name = hashName(prefix, id, ext, bytes);
  writeFileSync(join(OUT, name), bytes);
  files.push(name);
  return name;
}

const site = loadSite();
const media: Record<string, PageMedia | { card: string }> = {};
const embeds: Record<string, string> = {};
for (const p of site.pages) {
  const f = loadPage(p.page_id);
  const m: PageMedia = {
    card: put("cards", f.page_id, "png", cardPng(cardSvg(f))),
    csv: put("csv", f.page_id, "csv", enc.encode(toCsv(f.csv.header, f.csv.rows))),
  };
  if (f.kind === "state" || f.kind === "income") embeds[f.page_id] = m.embed = put("embed", f.page_id, "svg", enc.encode(embedSvg(f)));
  media[f.page_id] = m;
}
media.site = { card: put("cards", "site", "png", cardPng(brandSvg(site))) };

writeFileSync(join(OUT, "embed", "index.json"), JSON.stringify(embeds, null, 1) + "\n");
const manifest = Object.fromEntries(files.sort().map((n) => [n, { first_served: before[n]?.first_served ?? today }]));
writeFileSync(manifestPath, JSON.stringify({ files: manifest }, null, 1) + "\n");
writeFileSync(join(FACTS_DIR, "media.json"), JSON.stringify(media, null, 1) + "\n");
console.log(`media: ${files.length} files in ${OUT}; names in ${join(FACTS_DIR, "media.json")}`);
