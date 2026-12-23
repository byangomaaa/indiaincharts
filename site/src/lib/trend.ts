// Line charts as SVG text: the state trend (common.line_chart) and the calculator's value line (t_calc.value_chart).
// Layout maths only (axis, positions); every label and number printed comes from the facts. Plain TS, so the embed
// SVG (Task 12) can draw the same chart. Output has no style attribute: the text size is a class (.fs12, .fs13).
import { esc } from "./text.ts";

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

// Grid, value ticks, x axis and x labels (first and last label, evenly spaced: the smallest step that divides the span).
function frame(b: Box, ymax: number, xs: string[]) {
  const [stepv, ticks] = niceStep(ymax);
  const n = xs.length;
  const x = (i: number) => b.L + (i * (b.W - b.L - b.R)) / (n - 1);
  const y = (v: number) => b.T + (b.H - b.T - b.B) * (1 - v / ymax);
  let out = "";
  for (let k = 0; k <= ticks; k++) {
    const yy = y(k * stepv);
    out += `<line class="grid" x1="${b.L}" x2="${b.W - b.R}" y1="${f1(yy)}" y2="${f1(yy)}"/><text class="tick" x="${b.L - 8}" y="${f1(yy + 4)}" text-anchor="end">${g(k * stepv)}</text>`;
  }
  out += `<line class="axis" x1="${b.L}" x2="${b.W - b.R}" y1="${b.H - b.B}" y2="${b.H - b.B}"/>`;
  const span = n - 1;
  let step = span;
  for (let d = b.every; d <= span; d++) if (span % d === 0) { step = d; break; }
  xs.forEach((t, i) => { if (i % step === 0) out += `<text class="tick" x="${f1(x(i))}" y="${b.H - b.B + 20}" text-anchor="middle">${esc(t)}</text>`; });
  return { out, x, y };
}

const path = (vals: number[], x: (i: number) => number, y: (v: number) => number) =>
  "M" + vals.map((v, i) => `${f1(x(i))},${f1(y(v))}`).join(" L");

const open = (b: Box, title: string, desc: string) =>
  `<svg viewBox="0 0 ${b.W} ${b.H}" class="chart line fs${b.fs}" role="img" aria-labelledby="tt-${b.idp} td-${b.idp}" data-w="${b.W}">` +
  `<title id="tt-${b.idp}">${esc(title)}</title><desc id="td-${b.idp}">${esc(desc)}</desc>`;

const unitAndBrand = (b: Box, unit: string, brand: string) =>
  `<text class="unit" x="${b.L}" y="${b.T - 8}">${esc(unit)}</text><text class="wm" x="${b.L + 10}" y="${b.T + 18}">${esc(brand)}</text>`;

export interface TrendInput {
  title: string; desc: string; unit: string; brand: string;
  points: { year: string; cur: number; con: number }[];
  // the tooltip's values per year (facts table strings) and the end labels
  hits: { cur: string; con: string; growth: string }[];
  ends: { value: string; name: string }[];  // [current prices, 2011-12 prices]
  dip: { text: string; year: string } | null;
}

// State page: GSDP at current prices (solid) and at 2011-12 prices (dashed), end values labelled, one contraction
// year marked, invisible hit columns for the tooltip.
export function trendSvg(b: Box, t: TrendInput): string {
  const cur = t.points.map((p) => p.cur), con = t.points.map((p) => p.con);
  const ymax = niceMax(Math.max(...cur));
  // year ticks print "2011–12" (en dash), as the prototype axis does
  const { out, x, y } = frame(b, ymax, t.points.map((p) => `${p.year.slice(0, 4)}–${p.year.slice(-2)}`));
  const n = t.points.length, xe = x(n - 1), colw = (b.W - b.L - b.R) / (n - 1);
  let y1 = y(cur[n - 1]) + 4, y2 = y(con[n - 1]) + 4;
  if (y2 - y1 < 2.4 * b.fs) y2 = y1 + 2.4 * b.fs;  // labels pushed apart when the two ends are close
  const ends = [[y1, t.ends[0]], [y2, t.ends[1]]] as const;
  let s = open(b, t.title, t.desc) + out + unitAndBrand(b, t.unit, t.brand) +
    `<path class="ln s1" d="${path(cur, x, y)}"/><path class="ln s2" d="${path(con, x, y)}"/>` +
    `<circle class="dot s1f" cx="${f1(xe)}" cy="${f1(y(cur[n - 1]))}" r="4"/><circle class="dot s2f" cx="${f1(xe)}" cy="${f1(y(con[n - 1]))}" r="4"/>`;
  for (const [yy, e] of ends)
    s += `<text class="lbl" x="${f1(xe + 10)}" y="${f1(yy)}"><tspan class="lv">${esc(e.value)}</tspan><tspan x="${f1(xe + 10)}" dy="${f1(b.fs * 1.15)}">${esc(e.name)}</tspan></text>`;
  const di = t.dip ? t.points.findIndex((p) => p.year === t.dip!.year) : -1;
  if (di >= 0)
    s += `<circle class="dipm" cx="${f1(x(di))}" cy="${f1(y(con[di]))}" r="4"/><text class="dipl" x="${f1(x(di))}" y="${f1(y(con[di]) + b.fs * 1.7)}" text-anchor="middle">${esc(t.dip!.text)}</text>`;
  s += `<line class="xhair" x1="0" x2="0" y1="${b.T}" y2="${b.H - b.B}" visibility="hidden"/>` +
    `<circle class="dot s1f hcur" r="5" visibility="hidden"/><circle class="dot s2f hcon" r="5" visibility="hidden"/>`;
  t.points.forEach((p, i) => {
    const h = t.hits[i];
    s += `<rect class="hit" x="${f1(x(i) - colw / 2)}" y="${b.T}" width="${f1(colw)}" height="${b.H - b.T - b.B}" data-year="${esc(p.year)}" data-cur="${esc(h.cur)}" data-con="${esc(h.con)}" data-g="${esc(h.growth)}" data-ycur="${f1(y(cur[i]))}" data-ycon="${f1(y(con[i]))}"/>`;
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
