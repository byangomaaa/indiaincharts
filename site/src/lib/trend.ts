// Line charts as SVG text: the state trend (common.line_chart) and the calculator's value line (t_calc.value_chart).
// Layout maths only (axis, positions); every label and number printed comes from the facts. Plain TS, so the embed
// SVG (media embed/{id}.{h8}.svg) draws the same chart. Output has no style attribute: on the page the look comes from
// classes (atlas.css; the text size is .fs12, .fs13); a painted drawing (the embed file, where the embed page's
// style-src blocks a <style> inside it) carries presentation attributes instead and leaves out the tooltip parts.
import { esc } from "./text.ts";
import type { IncomeFacts, StateFacts } from "./facts.ts";
import { ORIGIN, S, SITE_NAME } from "../strings/en.ts";

// Class name to presentation attributes. LIGHT_PAINT repeats atlas.css's chart rules in the light INK palette
// (tokens.css :root), since the embedded file must read on any page.
export type Paint = Record<string, string>;
const L = { ink: "#141414", ink2: "#4b4d4f", muted: "#67686b", line: "#d0d0ce", s1: "#141414", s2: "#828488", surface: "#f9f9f7" };
const LN = 'fill="none" stroke-width="2.5" stroke-linejoin="round"';
export const LIGHT_PAINT: Paint = {
  grid: `stroke="${L.line}"`, axis: `stroke="${L.muted}"`, tick: `fill="${L.muted}"`, unit: `fill="${L.muted}"`,
  wm: `fill="${L.muted}" font-weight="600"`,
  "ln s1": `${LN} stroke="${L.s1}"`, "ln s2": `${LN} stroke="${L.s2}" stroke-dasharray="7 5"`,
  "dot s1f": `fill="${L.s1}" stroke="${L.surface}" stroke-width="2"`, "dot s2f": `fill="${L.s2}" stroke="${L.surface}" stroke-width="2"`,
  lbl: `font-weight="500" fill="${L.ink2}"`, lv: `font-weight="700" fill="${L.ink}"`,
  dipm: `fill="${L.surface}" stroke="${L.ink}" stroke-width="1.5"`, dipl: `fill="${L.ink2}" stroke="${L.surface}" stroke-width="4" paint-order="stroke" font-weight="600"`,
};
const cls = (c: string, p?: Paint) => (p ? p[c] : `class="${c}"`);

export interface Box { W: number; H: number; L: number; R: number; T: number; B: number; fs: number; idp: string; every: number }

// The phone (400 × 300) and desktop (720 × 340) drawings of each chart.
export const TREND_BOXES: Box[] = [
  { W: 400, H: 300, L: 34, R: 96, T: 22, B: 34, fs: 12, idp: "m", every: 4 },
  { W: 720, H: 340, L: 56, R: 128, T: 24, B: 40, fs: 13, idp: "d", every: 2 },
];
export const VALUE_BOXES: Box[] = [
  { W: 400, H: 300, L: 40, R: 56, T: 22, B: 34, fs: 12, idp: "m", every: 4 },
  { W: 720, H: 340, L: 56, R: 72, T: 24, B: 40, fs: 13, idp: "d", every: 2 },
];

// "Nice" value axis (common.nice_max, nice_step): the axis top, and the largest of 1, 2, 2.5, 5 × 10^k that splits it
// into at most six equal parts.
export function niceMax(v: number): number {
  const mag = 10 ** Math.floor(Math.log10(v));
  for (const m of [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10]) if (v <= m * mag) return m * mag;
  return 10 * mag;
}

export function niceStep(ymax: number): [number, number] {
  const mag = 10 ** Math.floor(Math.log10(ymax / 5));
  for (const m of [1, 2, 2.5, 5, 10]) {
    const st = m * mag;
    if (ymax / st <= 6 && Math.abs(ymax / st - Math.round(ymax / st)) < 1e-9) return [st, Math.round(ymax / st)];
  }
  return [ymax / 5, 5];
}

const f1 = (n: number) => n.toFixed(1);
const g = (n: number) => String(parseFloat(n.toPrecision(6)));  // Python's {:g} for axis ticks

// The points that get a year label, for any span: the first and the last, every `every`-th point counted from the
// first, and none closer than `every` points to the last (so a 13-year span ends ..., 10, 13, not 12, 13).
export function xLabelIndices(n: number, every: number): number[] {
  const last = n - 1, out: number[] = [];
  for (let i = 0; i < last; i += every) if (i === 0 || last - i >= every) out.push(i);
  return [...out, last];
}

// Grid, value ticks, x axis and x labels (xLabelIndices).
function frame(b: Box, ymax: number, xs: string[], p?: Paint) {
  const [stepv, ticks] = niceStep(ymax);
  const n = xs.length;
  const x = (i: number) => b.L + (i * (b.W - b.L - b.R)) / (n - 1);
  const y = (v: number) => b.T + (b.H - b.T - b.B) * (1 - v / ymax);
  // one path for the grid and one group per axis for the labels: the shared attributes are written once (byte budget)
  const vs = Array.from({ length: ticks + 1 }, (_, k) => k * stepv);
  let out = `<path ${cls("grid", p)} d="${vs.map((v) => `M${b.L} ${f1(y(v))}H${b.W - b.R}`).join("")}"/>`
    + `<g ${cls("tick", p)} text-anchor="end">${vs.map((v) => `<text x="${b.L - 8}" y="${f1(y(v) + 4)}">${g(v)}</text>`).join("")}</g>`;
  out += `<line ${cls("axis", p)} x1="${b.L}" x2="${b.W - b.R}" y1="${b.H - b.B}" y2="${b.H - b.B}"/>`;
  out += `<g ${cls("tick", p)} text-anchor="middle">${xLabelIndices(n, b.every).map((i) => `<text x="${f1(x(i))}" y="${b.H - b.B + 20}">${esc(xs[i])}</text>`).join("")}</g>`;
  return { out, x, y };
}

const path = (vals: number[], x: (i: number) => number, y: (v: number) => number) =>
  "M" + vals.map((v, i) => `${f1(x(i))},${f1(y(v))}`).join(" L");

const open = (b: Box, title: string, desc: string, p?: Paint, tipUnit = "") =>
  (p ? `<svg viewBox="0 0 ${b.W} ${b.H}" width="${b.W}" height="${b.H}" font-size="${b.fs}" role="img" aria-labelledby="tt-${b.idp} td-${b.idp}">`
    : `<svg viewBox="0 0 ${b.W} ${b.H}" class="chart line fs${b.fs}" role="img" aria-labelledby="tt-${b.idp} td-${b.idp}" data-w="${b.W}"${tipUnit ? ` data-u="${esc(tipUnit)}"` : ""}>`) +
  `<title id="tt-${b.idp}">${esc(title)}</title><desc id="td-${b.idp}">${esc(desc)}</desc>`;

const unitAndBrand = (b: Box, unit: string, brand: string, p?: Paint) =>
  `<text ${cls("unit", p)} x="${b.L}" y="${b.T - 8}">${esc(unit)}</text><text ${cls("wm", p)} x="${b.L + 10}" y="${b.T + 18}">${esc(brand)}</text>`;

export interface TrendInput {
  title: string; desc: string; unit: string; brand: string;
  points: { year: string; cur: number; con: number }[];
  // the tooltip's values per year (facts table strings) and the end labels
  hits: { cur: string; con: string; growth: string }[];
  ends: { value: string; name: string }[];  // [current prices, 2011-12 prices]
  dip: { text: string; year: string } | null;
  tipUnit?: string;  // printed after both amounts in the tooltip (share.js reads data-u)
}

// State page: GSDP at current prices (solid) and at 2011-12 prices (dashed), end values labelled, one contraction
// year marked, invisible hit columns for the tooltip (left out of a painted drawing, which has no tooltip).
export function trendSvg(b: Box, t: TrendInput, p?: Paint): string {
  const cur = t.points.map((p) => p.cur), con = t.points.map((p) => p.con);
  const ymax = niceMax(Math.max(...cur));
  // year ticks print "2011–12" (en dash), as the prototype axis does
  const { out, x, y } = frame(b, ymax, t.points.map((q) => `${q.year.slice(0, 4)}–${q.year.slice(-2)}`), p);
  const n = t.points.length, xe = x(n - 1), colw = (b.W - b.L - b.R) / (n - 1);
  let y1 = y(cur[n - 1]) + 4, y2 = y(con[n - 1]) + 4;
  if (y2 - y1 < 2.4 * b.fs) y2 = y1 + 2.4 * b.fs;  // labels pushed apart when the two ends are close
  const ends = [[y1, t.ends[0]], [y2, t.ends[1]]] as const;
  let s = open(b, t.title, t.desc, p, t.tipUnit) + out + unitAndBrand(b, t.unit, t.brand, p) +
    `<path ${cls("ln s1", p)} d="${path(cur, x, y)}"/><path ${cls("ln s2", p)} d="${path(con, x, y)}"/>` +
    `<circle ${cls("dot s1f", p)} cx="${f1(xe)}" cy="${f1(y(cur[n - 1]))}" r="4"/><circle ${cls("dot s2f", p)} cx="${f1(xe)}" cy="${f1(y(con[n - 1]))}" r="4"/>`;
  for (const [yy, e] of ends)
    s += `<text ${cls("lbl", p)} x="${f1(xe + 10)}" y="${f1(yy)}"><tspan ${cls("lv", p)}>${esc(e.value)}</tspan><tspan x="${f1(xe + 10)}" dy="${f1(b.fs * 1.15)}">${esc(e.name)}</tspan></text>`;
  const di = t.dip ? t.points.findIndex((q) => q.year === t.dip!.year) : -1;
  if (di >= 0)
    s += `<circle ${cls("dipm", p)} cx="${f1(x(di))}" cy="${f1(y(con[di]))}" r="4"/><text ${cls("dipl", p)} x="${f1(x(di))}" y="${f1(y(con[di]) + b.fs * 1.7)}" text-anchor="middle">${esc(t.dip!.text)}</text>`;
  if (p) return s + "</svg>";
  s += `<line class="xhair" x1="0" x2="0" y1="${b.T}" y2="${b.H - b.B}" visibility="hidden"/>` +
    `<circle class="dot s1f hcur" r="5" visibility="hidden"/><circle class="dot s2f hcon" r="5" visibility="hidden"/>`;
  t.points.forEach((q, i) => {
    const h = t.hits[i];
    s += `<rect class="hit" x="${f1(x(i) - colw / 2)}" y="${b.T}" width="${f1(colw)}" height="${b.H - b.T - b.B}" data-v="${esc([q.year, h.cur, h.con, h.growth, f1(y(cur[i])), f1(y(con[i]))].join("|"))}"/>`;
  });
  return s + "</svg>";
}

export interface ValueInput { title: string; desc: string; unit: string; brand: string; points: [string, number][]; end: string }

// Calculator: what ₹100 from the first year is worth in each later year's prices; the line ends on its last value.
export function valueSvg(b: Box, t: ValueInput): string {
  const vals = t.points.map((p) => p[1]);
  const { out, x, y } = frame(b, niceMax(Math.max(...vals)), t.points.map((p) => p[0]));
  const n = vals.length, xe = x(n - 1), last = vals[n - 1];
  return open(b, t.title, t.desc) + out + unitAndBrand(b, t.unit, t.brand) +
    `<path class="ln s1" d="${path(vals, x, y)}"/><circle class="dot s1f" cx="${f1(xe)}" cy="${f1(y(last))}" r="4"/>` +
    `<text class="lbl" x="${f1(xe + 10)}" y="${f1(y(last) + 4)}"><tspan class="lv">${esc(t.end)}</tspan></text></svg>`;
}

// The state page's trend from its facts: GSDP at current and 2011-12 prices, the table's strings for the tooltip.
// Shared by TrendChart on the page and the embed file, so both draw the same chart. An income page's points are in ₹
// thousand (its axis), its tooltip in ₹.
export function stateTrend(f: StateFacts | IncomeFacts): TrendInput {
  const t = f.texts, byYear = new Map<string, { cur: string; con: string; growth: string }>(f.table.map((r) => [r.year, r]));
  return {
    title: t.trend_title, desc: t.trend_desc, unit: t.trend_unit, brand: SITE_NAME,
    points: f.kind === "income" ? f.trend.points : f.trend.points.map((q) => ({ year: q.year, cur: q.nominal_lc, con: q.real_lc })),
    hits: f.trend.points.map((q) => { const r = byYear.get(q.year)!; return { cur: r.cur, con: r.con, growth: r.growth || S.dash }; }),
    ends: [{ value: f.trend.labels.nominal, name: t.trend_ends[0] }, { value: f.trend.labels.real, name: t.trend_ends[1] }],
    dip: f.trend.labels.dip, tipUnit: f.kind === "income" ? undefined : " lakh cr",
  };
}

// The embed file for a state or income page (720 × 408, the size of the embed iframe less its padding): the desktop trend drawing,
// painted, with its title above and the credit (the trend caption and the licence) and the page address, a link to the
// page that opens outside the frame, below.
export function embedSvg(f: StateFacts | IncomeFacts): string {
  const b = TREND_BOXES[1], top = 30, H = top + b.H + 38, href = `${ORIGIN}${f.path}`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${b.W}" height="${H}" viewBox="0 0 ${b.W} ${H}" font-family="Anek Latin, system-ui, sans-serif">`
    + `<rect width="${b.W}" height="${H}" fill="${L.surface}"/>`
    + `<text x="${b.L}" y="20" font-size="17" font-weight="600" fill="${L.ink}">${esc(f.texts.trend_title)}</text>`
    + `<g transform="translate(0 ${top})">${trendSvg(b, stateTrend(f), LIGHT_PAINT)}</g>`
    + `<text x="${b.L}" y="${H - 24}" font-size="12" fill="${L.muted}">${esc(`${f.captions.trend} ${S.licence2}`)}</text>`
    + `<a href="${esc(href)}" target="_blank"><text x="${b.L}" y="${H - 8}" font-size="12" font-weight="600" fill="${L.ink2}">${esc(href.replace(/^https?:\/\//, ""))}</text></a>`
    + "</svg>";
}
