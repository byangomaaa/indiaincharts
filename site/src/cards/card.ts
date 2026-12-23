// The build-time share cards (spec §3, docs/design-system.md "Build-time card"): one 1200 × 675 PNG per content page
// plus the brand card for the home and site pages. Same field, colours, type and grid as the approved state card.
// Layout only: every word and figure comes from the facts `card`, `captions` and `texts` (or fixed interface strings
// for the brand card); this file places strings and composes no data sentence. One ₹ figure per card; red marks only
// the page's own subject (the state, the ranking's leader, the calculator's value line).
import { Resvg } from "@resvg/resvg-js";
import { fileURLToPath } from "node:url";
import type { CalcFacts, PageFacts, RankingFacts, SiteFacts } from "../lib/facts.ts";
import { C, pngRoot, posterSvg, t } from "../lib/poster.ts";
import { esc } from "../lib/text.ts";
import { HOME, ORIGIN, S, SITE_NAME } from "../strings/en.ts";

export const W = 1200, H = 675;
const M = 64;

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

// The left column: title, (name), figure, unit and the page address directly under the figure.
function head(title: string, figure: string, unit: string, path: string, name?: string): string {
  const y = name ? 64 : 0;  // a ranking card names its leader between the title and the figure
  return t(M, 96, 30, esc(title), C.on2, 600)
    + (name ? t(M, 166, 56, esc(name), C.on, 700, "start", "condensed") : "")
    + t(M - 6, 278 + y, 196, esc(figure), C.on, 700, "start", "condensed")
    + t(M, 334 + y, 34, esc(unit), C.on) + t(M, 382 + y, 28, esc(addr(path)), C.on2, 600);
}

// Ranking: the leader's figure, the five bars of the card with the leader red; the others carry their value strings.
function rankingSvg(f: RankingFacts): string {
  const c = f.card, bx = 700, by = 236, rh = 64, bh = 44, fs = 24, bw = 320;
  let bars = t(bx, 214, 22, esc(c.bars_title ?? ""), C.on2);
  (c.bars ?? []).forEach((b, i) => {
    const w = Math.max(bw * b.frac, 8), yy = by + i * rh, ty = r1(yy + bh / 2 + fs * 0.36);
    bars += `<rect x="${bx}" y="${yy}" width="${Math.round(w)}" height="${bh}" rx="3" fill="${b.is_self ? C.hi : C.bar}"/>`
      + t(bx + 12, ty, fs, esc(b.name), C.on, b.is_self ? 700 : 500)
      + (b.value_str ? t(r1(bx + w + 12), ty, fs, esc(b.value_str), C.on2) : "");
  });
  return pngRoot(W, H, c.label) + `<rect width="${W}" height="${H}" fill="${C.field}"/>`
    + head(c.title, c.figure, c.unit, f.path, c.name) + bars + foot(`${f.captions.card} ${S.licence2}`) + "</svg>";
}

// Calculator: the figure and a small value line by year (the chart points), labelled with its first and last year only,
// so the card keeps one ₹ figure (the title names the amount converted, ₹100, as the spec's card sentence does).
function calcSvg(f: CalcFacts): string {
  const c = f.card, x0 = 700, x1 = W - M, y0 = 252, y1 = 520;
  const vals = f.chart.map((p) => p[1]), top = Math.max(...vals);
  const x = (i: number) => x0 + (i * (x1 - x0)) / (vals.length - 1), y = (v: number) => y1 - ((y1 - y0) * v) / top;
  const pts = vals.map((v, i) => `${r1(x(i))},${r1(y(v))}`).join(" ");
  const n = vals.length - 1;
  const line = t(x0, 214, 22, esc(f.texts.share.chart.sub), C.on2)
    + `<line x1="${x0}" x2="${x1}" y1="${y1}" y2="${y1}" stroke="${C.bar}" stroke-width="2"/>`
    + `<polyline points="${pts}" fill="none" stroke="${C.hi}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>`
    + `<circle cx="${r1(x(n))}" cy="${r1(y(vals[n]))}" r="8" fill="${C.hi}"/>`
    + t(x0, y1 + 34, 22, esc(f.chart[0][0]), C.on2) + t(x1, y1 + 34, 22, esc(f.chart[n][0]), C.on2, 400, "end");
  return pngRoot(W, H, c.label) + `<rect width="${W}" height="${H}" fill="${C.field}"/>`
    + head(c.title, c.figure, c.unit, f.path) + line + foot(`${f.captions.card} ${S.licence2}`) + "</svg>";
}

// The page's card as a standalone SVG for resvg.
export function cardSvg(f: PageFacts): string {
  if (f.kind === "state") return posterSvg(f, "land", true);
  if (f.kind === "ranking") return rankingSvg(f);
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
