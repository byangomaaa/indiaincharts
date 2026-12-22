// Loads the facts JSON that the pipeline writes (cd pipeline && uv run indicharts-pipeline facts --out ../site/.facts).
// Python computes every number and sentence; pages only place these strings. A missing key or another schema fails the build.
import { existsSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const SCHEMA = 1;

// ---------- shapes (as written by pipeline/src/indicharts_pipeline/pages/) ----------
export interface Crumb { name: string; path: string }
export interface Answer { text: string; figure: string | null }
export interface Csv { header: string[]; rows: string[][] }
export type MethodRow = [string, string];

export interface CardBar { geo: string; name: string; value: number; frac: number; value_str: string; rank_label: string; is_self: boolean }
export interface Card {
  title: string; figure: string; unit: string; label: string;
  bars?: CardBar[]; bars_title?: string; claim?: string[]; claim_ratio?: string | null; name?: string; year?: string;
}

export interface MapLabel { text: string; x: number; y: number; size: number }
export interface MapLayer { key: string; lead: string; bins: Record<string, number>; labels: Record<string, MapLabel>; legend: { lo: string; hi: string }[] }
export interface MapUnit { geo: string; name: string; d: string; title: string; classes: Record<string, string>; mine: boolean; marker: [number, number] | null }
export interface Disputed { d: string; title: string }
export interface MapFacts { w: number; h: number; units: MapUnit[]; disputed: Disputed[]; layers: MapLayer[] }

export interface Related { q: string; a: string; href: string | null }
export interface PageLink { geo: string; name: string; path: string }

interface Common {
  schema: 1; page_id: string; path: string; title: string; h1: string; meta: string; crumbs: Crumb[];
  last_updated: string; jsonld: Record<string, unknown>; csv: Csv; sources: string[]; method: MethodRow[];
  citation: string; captions: Record<string, string>; notes: string[]; card: Card; values: Record<string, string>;
}

export interface StandItem { label: string; figure: string; sub: string }
export interface TrendPoint { year: string; nominal_lc: number; real_lc: number }
export interface RankBar { geo: string; name: string; value: number; frac: number; value_str: string; title: string; rank: number; is_self: boolean }
export interface StateRow { year: string; cur: string; con: string; growth: string; pc: string }
export interface StateFacts extends Common {
  kind: "state"; geo: string; name: string; slug: string; first: string; latest: string; prev: string;
  rank_year: string; pc_rank_year: string; n_rank: number; note_keys: string[];
  answer: Answer; stand: StandItem[]; summary: string[]; table: StateRow[]; map: MapFacts; related: Related[];
  trend: { points: TrendPoint[]; labels: { nominal: string; real: string; dip: { text: string; year: string } | null } };
  rank_bars: RankBar[]; neighbours: { above: PageLink | null; below: PageLink | null };
}

export interface Measure {
  key: string; label: string; option: string; unit: string; year: string; fmt: string; lead: "max" | "min";
  ranked: [string, number][]; values: Record<string, number>;
}
export interface MeasureBar { geo: string; name: string; value: number; frac: number; value_str: string; title: string; rank: number; is_lead: boolean }
export interface RankingFacts extends Common {
  kind: "ranking"; answer: Answer; measures: Measure[]; summary: string[]; map: MapFacts; related: Related[];
  two_measures: { key: string; label: string; name: string; figure: string; sub: string }[];
  bars: Record<string, MeasureBar[]>; table: Record<string, string>[];
  links: { geo: string; name: string; href: string; text: string }[];
}

export interface CalcFacts extends Common {
  kind: "calc"; answer: Answer; summary: string[]; map: null; table_heading: string;
  default: { amount: number; from: string; to: string; lead: string; value_str: string; when: string; rate_str: string };
  months: { label: string; value: string }[]; chart: [string, number][]; table: { year: string; value_str: string }[];
}

export type PageFacts = StateFacts | RankingFacts | CalcFacts;
export type Kind = PageFacts["kind"];

export interface SiteFacts {
  schema: 1;
  pages: { kind: Kind; page_id: string; path: string; title: string; last_updated: string; links: string[] }[];
  home: {
    answers: { key: string; label: string; name: string; figure: string; year: string; path: string }[];
    states: { name: string; path: string }[];
    map: { w: number; h: number; units: { geo: string; name: string; d: string; path: string; marker: [number, number] | null }[]; disputed: Disputed[] };
    links: string[];
  };
  corrections: Record<string, string>[];
}

// ---------- required keys (one contract between Python and Astro) ----------
const COMMON = ["schema", "kind", "page_id", "path", "title", "h1", "meta", "crumbs", "last_updated", "jsonld", "csv",
                "sources", "method", "citation", "captions", "notes", "card"];
const BY_KIND: Record<Kind, string[]> = {
  state: ["answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "neighbours"],
  ranking: ["answer", "measures", "two_measures", "bars", "table", "summary", "map", "links"],
  calc: ["default", "months", "chart", "table"],
};
const SITE = ["schema", "pages", "home", "corrections"];
const HOME = ["answers", "states", "map", "links"];

// The site package root, found from this file (also when bundled into a build chunk), never from the working directory.
function siteRoot(): string {
  for (let d = dirname(fileURLToPath(import.meta.url)); ; d = dirname(d)) {
    const pkg = join(d, "package.json");
    if (existsSync(pkg) && JSON.parse(readFileSync(pkg, "utf8")).name === "indicharts-site") return d;
    if (dirname(d) === d) throw new Error("facts: cannot find the site package (package.json named indicharts-site)");
  }
}

export const FACTS_DIR: string = process.env.INDICHARTS_FACTS ? resolve(process.env.INDICHARTS_FACTS) : join(siteRoot(), ".facts");

function read(name: string, dir: string): Record<string, unknown> {
  const file = join(dir, `${name}.json`);
  if (!existsSync(file))
    throw new Error(`facts/${name}.json: not found in ${dir} (run: cd pipeline && uv run indicharts-pipeline facts --out ../site/.facts)`);
  return JSON.parse(readFileSync(file, "utf8"));
}

function need(name: string, o: Record<string, unknown>, keys: string[], prefix = "") {
  for (const k of keys) if (!(k in o)) throw new Error(`facts/${name}.json: missing "${prefix}${k}"`);
}

function checkSchema(name: string, o: Record<string, unknown>) {
  need(name, o, ["schema"]);
  if (o.schema !== SCHEMA) throw new Error(`facts/${name}.json: schema ${JSON.stringify(o.schema)}, expected ${SCHEMA}`);
}

export function loadPage(pageId: string, dir = FACTS_DIR): PageFacts {
  const o = read(pageId, dir);
  checkSchema(pageId, o);
  need(pageId, o, ["kind"]);
  const keys = BY_KIND[o.kind as Kind];
  if (!keys) throw new Error(`facts/${pageId}.json: unknown kind ${JSON.stringify(o.kind)}`);
  need(pageId, o, [...COMMON, ...keys]);
  return o as unknown as PageFacts;
}

export function loadSite(dir = FACTS_DIR): SiteFacts {
  const o = read("site", dir);
  checkSchema("site", o);
  need("site", o, SITE);
  need("site", o.home as Record<string, unknown>, HOME, "home.");
  return o as unknown as SiteFacts;
}

export function pagesOf<K extends Kind>(kind: K, dir = FACTS_DIR): Extract<PageFacts, { kind: K }>[] {
  return loadSite(dir).pages.filter((p) => p.kind === kind)
    .map((p) => loadPage(p.page_id, dir) as Extract<PageFacts, { kind: K }>);
}
