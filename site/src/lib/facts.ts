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

export interface CardBar { geo: string; name: string; value: number; frac: number; value_str: string; rank_label: string; is_self: boolean; break: boolean }
export interface Card {
  title: string; figure: string; unit: string; label: string;
  bars?: CardBar[]; bars_title?: string; claim?: string[]; claim_ratio?: string | null; name?: string; year?: string;
  chart_label?: string;
}

export interface MapLabel { text: string; x: number; y: number; size: number }
export interface MapLayer { key: string; lead: string; bins: Record<string, number>; labels: Record<string, MapLabel>; legend: { lo: string; hi: string }[] }
// path: the unit's GDP page; null for the page's own state and the units without a page (not links).
export interface MapUnit { geo: string; name: string; d: string; title: string; classes: Record<string, string>; mine: boolean; marker: [number, number] | null; path: string | null }
export interface Disputed { d: string; title: string }
export interface MapFacts { w: number; h: number; units: MapUnit[]; disputed: Disputed[]; layers: MapLayer[] }

export interface Related { q: string; a: string; href: string | null }

// Page texts (Ruling P26): headings, ledes, captions, legend headings, aria-labels, chart titles, share-strip titles,
// contents entries and sibling links, composed in Python (pipeline text.py texts_for). Ranking pages key the
// per-measure strings by measure key.
export interface TocItem { id: string; label: string }
export interface Sibling { name: string; path: string; label: string }
// shades: the map shade of each item, where the items are not the five shades in order (the base-year page).
export interface Legend { h: string; items: string[]; nd: string; shades?: number[] }
export interface Share { title: string; sub: string; link: string; source: string; credit?: string }
export interface MeasureShare { title: Record<string, string>; sub: Record<string, string>; source: Record<string, string>; link: string; credit?: string }
// all_states: the block near the foot of every content page; the page's own state has no path (plain text).
export interface AllStates { h2: string; items: { name: string; path: string | null }[] }
interface TextsCommon { toc: TocItem[]; table_h2: string; table_caption: string; table_cols: string[]; siblings: Sibling[]; credit: string; updated_long: string; all_states: AllStates }
// The state's own figures on the 2022-23 base; `cells` follow `cols` after the year; `status` is the document's ("provisional").
export interface NewBase { h2: string; lede: string; cols: string[]; rows: { year: string; status: string; cells: string[] }[]; apart: string; source: string }
export interface StateTexts extends TextsCommon {
  new_base?: NewBase;
  stand_h2: string; map_aria: string; map_hint: string; legend: Legend;
  trend_h2: string; trend_lede: string; trend_title: string; trend_desc: string; trend_unit: string; trend_ends: [string, string];
  rank_h2: string; rank_lede: string; rank_all: { text: string; href: string }; bars_aria: string;
  share: { map: Share; card: Share; trend: Share; rank: Share; table: Share };
}
export interface RankingTexts extends TextsCommon {
  stand_h2: string; map_aria: string; map_hint: string; legend: Record<string, Legend>;
  bars_h2: Record<string, string>; lede: Record<string, string>; bars_aria: Record<string, string>;
  share: { map: MeasureShare; rank: MeasureShare; table: Share };
}
export interface CalcTexts extends TextsCommon {
  chart_h2: string; chart_title: string; chart_desc: string; chart_unit: string;
  share: { chart: Share; table: Share };
}
export interface PageLink { geo: string; name: string; path: string }

interface Common {
  schema: 1; page_id: string; path: string; title: string; h1: string; meta: string; crumbs: Crumb[];
  last_updated: string; jsonld: Record<string, unknown>; csv: Csv; sources: string[]; method: MethodRow[];
  citation: string; captions: Record<string, string>; notes: string[]; card: Card; values: Record<string, string>;
}

export interface StandItem { label: string; figure: string; sub: string; link?: { text: string; path: string } }
export interface TrendPoint { year: string; nominal_lc: number; real_lc: number }
export interface RankBar { geo: string; name: string; value: number; frac: number; value_str: string; title: string; rank: number; is_self: boolean; break: boolean; path: string | null }
export interface StateRow { year: string; cur: string; con: string; growth: string; pc: string }
export interface StateFacts extends Common {
  kind: "state"; geo: string; name: string; slug: string; first: string; latest: string; prev: string;
  rank_year: string; pc_rank_year: string; n_rank: number; note_keys: string[];
  answer: Answer; stand: StandItem[]; summary: string[]; table: StateRow[]; map: MapFacts; related: Related[];
  trend: { points: TrendPoint[]; labels: { nominal: string; real: string; dip: { text: string; year: string } | null } };
  rank_bars: RankBar[]; neighbours: { above: PageLink | null; below: PageLink | null }; texts: StateTexts;
}

// "Per capita income of {State}": the state page's layout with income figures; `differ` is its own section.
export interface IncomeRow { year: string; cur: string; con: string; growth: string; rank: string }
export interface IncomeTexts extends Omit<StateTexts, "all_states"> { all_states: AllStates; differ_h2: string; differ: [string, string][] }
export interface IncomeFacts extends Common {
  kind: "income"; geo: string; name: string; slug: string; first: string; latest: string; prev: string;
  rank_year: string; n_rank: number; note_keys: string[];
  answer: Answer; stand: StandItem[]; summary: string[]; table: IncomeRow[]; map: MapFacts; related: Related[];
  trend: { points: { year: string; cur: number; con: number }[]; labels: StateFacts["trend"]["labels"] };
  rank_bars: (Omit<RankBar, "rank"> & { rank: number | null })[]; texts: IncomeTexts;
}

export interface Measure {
  key: string; label: string; option: string; unit: string; year: string; fmt: string; lead: "max" | "min";
  ranked: [string, number][]; values: Record<string, number>;
}
export interface MeasureBar { geo: string; name: string; value: number; frac: number; value_str: string; title: string; rank: number; is_lead: boolean; path: string | null }
export interface RankingFacts extends Common {
  kind: "ranking"; answer: Answer; measures: Measure[]; summary: string[]; map: MapFacts; related: Related[];
  two_measures: { key: string; label: string; name: string; figure: string; sub: string }[];
  bars: Record<string, MeasureBar[]>; table: Record<string, string | null>[];  // a row: geo, name, path (null: no page), value_{k}, rank_{k}
  links: { geo: string; name: string; href: string; text: string }[]; texts: RankingTexts;
}

export interface CalcFacts extends Common {
  kind: "calc"; answer: Answer; summary: string[]; map: null; table_heading: string;
  default: { amount: number; from: string; to: string; lead: string; value_str: string; when: string; rate_str: string };
  months: { label: string; value: string }[]; chart: [string, number][]; table: { year: string; value_str: string }[];
  texts: CalcTexts;
}

// "State-wise GDP of India" and "State-wise per capita income of India": every ranked unit in every year.
// cells: one figure per entry of `years` (latest first), "—" where the source has none.
export interface StatewiseTexts extends TextsCommon {
  stand_h2: string; map_aria: string; map_hint: string; legend: Legend; table_lede: string;
  rank_h2: string; rank_lede: string; bars_aria: string; share: { map: Share; rank: Share; table: Share };
}
export interface StatewiseFacts extends Common {
  kind: "statewise"; measure: "g" | "p"; first: string; latest: string; rank_year: string; n_rank: number; years: string[];
  answer: Answer; stand: StandItem[]; summary: string[]; map: MapFacts; related: Related[]; bars: { growth: MeasureBar[] };
  table: { geo: string; name: string; path: string | null; rank: string; cells: string[] }[]; texts: StatewiseTexts;
}

// "GDP base year of India": the status of every state and UT, and the same year on both bases where a state has published.
export interface ChangeBar { name: string; value: number; frac: number; neg: boolean; value_str: string; title: string }
export interface BaseYearTexts extends TextsCommon {
  stand_h2: string; map_aria: string; map_hint: string; legend: Legend; rank_h2: string; rank_lede: string; bars_aria: string;
  status_h2: string; status_cols: string[]; about_h2: string; about: [string, string][]; share: { map: Share; rank: Share; table: Share };
}
export interface BaseYearFacts extends Common {
  kind: "baseyear"; first: string; latest: string; checked: string; finding: string;
  answer: Answer; stand: StandItem[]; summary: string[]; map: MapFacts; related: Related[]; bars: { change: ChangeBar[] };
  table: { label: string; cells: string[] }[]; status: { geo: string; name: string; label: string; note: string }[]; texts: BaseYearTexts;
}

export type PageFacts = StateFacts | IncomeFacts | RankingFacts | StatewiseFacts | BaseYearFacts | CalcFacts;
export type Kind = PageFacts["kind"];

export interface SiteFacts {
  schema: 1;
  pages: { kind: Kind; page_id: string; path: string; title: string; last_updated: string; links: string[] }[];
  home: {
    answers: { key: string; label: string; name: string; figure: string; year: string; path: string; caption: string }[];
    state_count: number;
    states: { name: string; path: string }[];
    map: { w: number; h: number; units: { geo: string; name: string; d: string; path: string; marker: [number, number] | null; shade: string }[]; disputed: Disputed[] };
    legend: Legend; map_caption: string; map_hint: string;
    links: string[];
  };
  corrections: Record<string, string>[];
}

// ---------- required keys (one contract between Python and Astro) ----------
const COMMON = ["schema", "kind", "page_id", "path", "title", "h1", "meta", "crumbs", "last_updated", "jsonld", "csv",
                "sources", "method", "citation", "captions", "notes", "card"];
const BY_KIND: Record<Kind, string[]> = {
  state: ["answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "neighbours", "texts"],
  income: ["answer", "stand", "trend", "rank_bars", "table", "summary", "map", "related", "texts"],
  ranking: ["answer", "measures", "two_measures", "bars", "table", "summary", "map", "links", "texts"],
  statewise: ["answer", "stand", "bars", "table", "years", "summary", "map", "related", "texts"],
  baseyear: ["answer", "stand", "bars", "table", "status", "summary", "map", "related", "texts"],
  calc: ["default", "months", "chart", "table", "texts"],
};
const SITE = ["schema", "pages", "home", "corrections"];
const HOME = ["answers", "states", "state_count", "map", "legend", "map_caption", "map_hint", "links"];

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

// The media manifest (site/.facts/media.json, written by scripts/media.ts before astro build): the hashed card, CSV
// and embed names of every page ({page_id: {card, csv, embed?}}) and the brand card ({site: {card}}). Required: a
// missing file, page entry or name fails the build.
export interface PageMedia { card: string; csv: string; embed?: string }
export interface Media { site: { card: string }; pages: Record<string, PageMedia> }

export function loadMedia(dir = FACTS_DIR): Media {
  const file = join(dir, "media.json");
  if (!existsSync(file)) throw new Error(`facts/media.json: not found in ${dir} (run: node scripts/media.ts, part of npm run build)`);
  const { site, ...pages } = JSON.parse(readFileSync(file, "utf8")) as Record<string, PageMedia>;
  for (const p of loadSite(dir).pages) {
    const m = pages[p.page_id];
    if (!m) throw new Error(`facts/media.json: no entry for ${p.page_id}`);
    for (const k of p.kind === "state" || p.kind === "income" ? ["card", "csv", "embed"] : ["card", "csv"])
      if (typeof (m as unknown as Record<string, unknown>)[k] !== "string") throw new Error(`facts/media.json: ${p.page_id} has no ${k}`);
  }
  if (typeof site?.card !== "string") throw new Error("facts/media.json: no entry for site (the brand card)");
  return { site: { card: site.card }, pages };
}

export function pagesOf<K extends Kind>(kind: K, dir = FACTS_DIR): Extract<PageFacts, { kind: K }>[] {
  return loadSite(dir).pages.filter((p) => p.kind === kind)
    .map((p) => loadPage(p.page_id, dir) as Extract<PageFacts, { kind: K }>);
}
