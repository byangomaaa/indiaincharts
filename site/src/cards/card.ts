// The build-time share cards (spec §3, docs/design-system.md "Build-time card"): one 1200 × 675 PNG per content page
// plus the brand card for the home and site pages. Same field, colours, type and grid as the approved state card.
// Layout only: every word and figure comes from the facts `card`, `captions` and `texts` (or fixed interface strings
// for the brand card); this file places strings and composes no data sentence. One ₹ figure per card; red marks only
// the page's own subject (the state, the ranking's leader); nothing on the calculator card is red.
import { Resvg } from "@resvg/resvg-js";
import { fileURLToPath } from "node:url";
import type { BaseYearFacts, CalcFacts, PageFacts, RankingFacts, SiteFacts, StatewiseFacts } from "../lib/facts.ts";
import { barsSvg, C, capSvg, pngRoot, posterSvg, t } from "../lib/poster.ts";
import { fitSize } from "../lib/textwidth.ts";
import { esc } from "../lib/text.ts";
import { HOME, ORIGIN, S, SITE_NAME } from "../strings/en.ts";

export const W = 1200, H = 675;
const M = 64, BX = 700, COL = BX - 24 - M;  // the left column ends 24 px before the bar column

// Static instances of Anek Latin (src/cards/fonts/README.md): resvg reads TTF, one file per weight and width.
export const CARD_FONTS: string[] = ["regular", "medium", "semibold", "bold", "bold-condensed"]
  .map((n) => fileURLToPath(new URL(`./fonts/anek-latin-${n}.ttf`, import.meta.url)));

const addr = (path: string) => ORIGIN.replace(/^https?:\/\//, "") + path;
const r1 = (n: number) => String(Math.round(n * 10) / 10);

// The footer every card shares with the state card: a rule, the credit (caption plus licence), the brand.
function foot(credit: string): string {
  const fy = 626;
  return `<line x1="${M}" x2="${W - M}" y1="${fy - 42}" y2="${fy - 42}" stroke="${C.bar}" stroke-width="1.5"/>`
    + t(M, fy, 20, esc(credit), C.on2) + t(W - M, fy, 28, SITE_NAME, C.on, 700, "end", "condensed");
}

// The left column: title, (name), figure, unit and the page address directly under the figure, each sized to fit.
function head(title: string, figure: string, unit: string, path: string, name?: string): string {
  const y = name ? 64 : 0;  // a ranking card names its leader between the title and the figure
  return t(M, 96, fitSize(title, 30, COL, 600), esc(title), C.on2, 600)
    + (name ? t(M, 166, fitSize(name, 56, COL, 700, true), esc(name), C.on, 700, "start", "condensed") : "")
    + t(M - 6, 278 + y, 196, esc(figure), C.on, 700, "start", "condensed")
    + t(M, 334 + y, fitSize(unit, 34, COL), esc(unit), C.on)
    + t(M, 382 + y, fitSize(addr(path), 28, COL, 600), esc(addr(path)), C.on2, 600);
}

// The facts claim lines under the address, in the state card's claim type (bold, narrow, light text: never red here).
function claim(lines: string[] | undefined, y: number): string {
  return (lines ?? []).map((l, k) => t(M, y + k * 50, fitSize(l, 42, COL, 700, true), esc(l), C.on, 700, "start", "condensed")).join("");
}

// Ranking and state-wise pages: the leader's figure, one claim line (the gap to the next unit), the five bars of the card with the leader
// red and labelled with its place; the others carry their value strings. Bars and caption as on the state card
// (poster.ts barsSvg, capSvg).
function rankingSvg(f: RankingFacts | StatewiseFacts): string {
  const c = f.card;
  const bars = capSvg(c.bars_title ?? "", BX, 214, 22, W - M - BX) + barsSvg(c.bars ?? [], BX, 236, 64, 44, 24, 420, W - M);
  return pngRoot(W, H, c.label) + `<rect width="${W}" height="${H}" fill="${C.field}"/>`
    + head(c.title, c.figure, c.unit, f.path, c.name) + claim(c.claim, 530) + bars + foot(`${f.captions.card} ${S.licence2}`) + "</svg>";
}

// Calculator: the figure, the claim line (the page's average rate) and a small value line by year (the chart points),
// in the light text colour as the page chart draws it in ink (no red), labelled with its first and last year only, so
// the card keeps one ₹ figure (the title names the amount converted, ₹100, as the spec's card sentence does).
function calcSvg(f: CalcFacts): string {
  const c = f.card, x0 = BX, x1 = W - M, y0 = 252, y1 = 520;
  const vals = f.chart.map((p) => p[1]), top = Math.max(...vals);
  const x = (i: number) => x0 + (i * (x1 - x0)) / (vals.length - 1), y = (v: number) => y1 - ((y1 - y0) * v) / top;
  const pts = vals.map((v, i) => `${r1(x(i))},${r1(y(v))}`).join(" ");
  const n = vals.length - 1;
  const line = capSvg(c.chart_label ?? "", x0, 214, 22, x1 - x0)
    + `<line x1="${x0}" x2="${x1}" y1="${y1}" y2="${y1}" stroke="${C.bar}" stroke-width="2"/>`
    + `<polyline points="${pts}" fill="none" stroke="${C.on}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>`
    + `<circle cx="${r1(x(n))}" cy="${r1(y(vals[n]))}" r="8" fill="${C.on}"/>`
    + t(x0, y1 + 34, 22, esc(f.chart[0][0]), C.on2) + t(x1, y1 + 34, 22, esc(f.chart[n][0]), C.on2, 400, "end");
  return pngRoot(W, H, c.label) + `<rect width="${W}" height="${H}" fill="${C.field}"/>`
    + head(c.title, c.figure, c.unit, f.path) + claim(c.claim, 470) + line + foot(`${f.captions.card} ${S.licence2}`) + "</svg>";
}

// Base-year page: the year, when it replaced the old one, and the map of the states on the new base in the light text
// colour against the bar grey (no red: no state is the page's subject).
function baseYearSvg(f: BaseYearFacts): string {
  const c = f.card, map = f.map, on = new Set(f.status.filter((r) => r.label === f.status[0].label).map((r) => r.geo));
  const bw = W - M - BX, bh = 420, by = 140, k = Math.min(bw / map.w, bh / map.h), ox = BX + (bw - map.w * k) / 2;
  const shape = (d: string, fill: string) => `<path d="${d}" fill="${fill}"/>`;
  const shapes = map.disputed.map((d) => shape(d.d, C.bar)).join("") + map.units.map((u) => shape(u.d, on.has(u.geo) ? C.on : C.bar)).join("");
  return pngRoot(W, H, c.label) + `<rect width="${W}" height="${H}" fill="${C.field}"/>`
    + t(M, 96, fitSize(c.title, 30, COL, 600), esc(c.title), C.on2, 600)
    + t(M - 6, 278, fitSize(c.figure, 196, COL, 700, true), esc(c.figure), C.on, 700, "start", "condensed")
    + t(M, 334, fitSize(c.unit, 34, COL), esc(c.unit), C.on) + t(M, 382, fitSize(addr(f.path), 28, COL, 600), esc(addr(f.path)), C.on2, 600)
    + claim(c.claim, 530) + capSvg(c.bars_title ?? "", BX, 96, 22, bw)
    + `<g transform="translate(${r1(ox)} ${by}) scale(${k.toFixed(4)})" stroke="${C.field}" stroke-width="${(1 / k).toFixed(3)}">${shapes}</g>`
    + foot(`${f.captions.card} ${S.licence2}`) + "</svg>";
}

// The page's card as a standalone SVG for resvg.
export function cardSvg(f: PageFacts): string {
  if (f.kind === "state" || f.kind === "income") return posterSvg(f, "land", true);
  if (f.kind === "ranking" || f.kind === "statewise") return rankingSvg(f);
  if (f.kind === "baseyear") return baseYearSvg(f);
  return calcSvg(f);
}

// The brand card (home and site pages): the name, the home heading, the address and the licence beside the outline
// of India (all units and disputed areas, as on the home map) in the bar grey. No figure and no red.
export function brandSvg(site: SiteFacts): string {
  const map = site.home.map, bx = 690, by = 48, bw = W - M - bx, bh = 520;
  const k = Math.min(bw / map.w, bh / map.h), ox = bx + (bw - map.w * k) / 2, oy = by + (bh - map.h * k) / 2;
  const shapes = [...map.units.map((u) => u.d), ...map.disputed.map((d) => d.d)]
    .map((d) => `<path d="${d}"/>`).join("");
  return pngRoot(W, H, `${SITE_NAME}: ${HOME.title}`) + `<rect width="${W}" height="${H}" fill="${C.field}"/>`
    + `<g transform="translate(${r1(ox)} ${r1(oy)}) scale(${k.toFixed(4)})" fill="${C.bar}" stroke="${C.field}" stroke-width="${(1 / k).toFixed(3)}">${shapes}</g>`
    + t(M - 4, 300, 150, SITE_NAME, C.on, 700, "start", "condensed")
    + t(M, 370, 40, esc(HOME.title), C.on, 600)
    + t(M, 424, 28, esc(addr("")), C.on2, 600)
    + `<line x1="${M}" x2="${W - M}" y1="584" y2="584" stroke="${C.bar}" stroke-width="1.5"/>`
    + t(M, 626, 20, esc(`${S.licencePre}${S.licence}. ${S.dataNote}`), C.on2) + "</svg>";
}

// SVG text to PNG bytes, with the card fonts only (no system fonts, nothing fetched).
export function cardPng(svg: string, fonts: string | string[] = CARD_FONTS): Uint8Array {
  const fontFiles = typeof fonts === "string" ? [fonts] : fonts;
  const r = new Resvg(svg, { font: { fontFiles, loadSystemFonts: false, defaultFontFamily: "Anek Latin" } });
  return r.render().asPng();
}
