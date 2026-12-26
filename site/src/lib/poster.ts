// The state page's share card in the Poster layout (common.poster_card), as SVG text. Layout only: the title, figure,
// unit, claim, bar names and labels come from the facts `card`; the credit is the card caption plus the fixed licence.
// The site address sits directly under the number, so cropping it off also crops the figure.
// With `png`, the same drawing is a standalone file for resvg (src/cards/card.ts): namespace, size, no class, and
// font-stretch as a keyword, the only form resvg reads.
import type { CardBar, IncomeFacts, StateFacts } from "./facts.ts";
import { esc } from "./text.ts";
import { balance, fitSize, textWidth } from "./textwidth.ts";
import { ORIGIN, S, SITE_NAME } from "../strings/en.ts";

// Fixed image colours (design-system "Build-time card"): ink field, light text, the dark theme's red, bars #343434.
export const C = { field: "#141414", on: "#f1f1ef", on2: "#a9a9a6", hi: "#e54f3d", bar: "#343434", font: "Anek Latin, sans-serif" };

const LAYOUT = {
  land: { W: 1200, H: 675, m: 64, title: [96, 30], num: [278, 196], unit: [334, 34], url: [382, 28], claim: [470, 42, 50], cap: [214, 22],
          bars: [700, 236, 64, 44, 24, 420], foot: [626, 20, 28] },
  port: { W: 1080, H: 1350, m: 72, title: [124, 46], num: [404, 280], unit: [480, 50], url: [540, 38], claim: [650, 62, 70], cap: [870, 36],
          bars: [72, 900, 62, 48, 36, 760], foot: [1310, 28, 44] },
} as const;

// Defaults are left out to keep the page light (common.poster_card t()).
export function t(x: number | string, y: number | string, size: number, txt: string, fill: string, weight = 400, anchor = "start", stretch = "100%") {
  const extra = (weight !== 400 ? ` font-weight="${weight}"` : "") + (anchor !== "start" ? ` text-anchor="${anchor}"` : "")
    + (stretch !== "100%" ? ` font-stretch="${stretch}"` : "");
  return `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}"${extra}>${txt}</text>`;
}

const num = (n: number) => String(+n.toFixed(2));
const PAD = 12, GAP = 10;

// The bars of a card. A name goes inside its bar when it fits there, otherwise after the bar, with the label (the
// state's rank, or another bar's value) after it. The bar scale shrinks from `bwMax` until every label ends by `right`.
// A bar with `break` (the state's own, ranked below the bars before it) has a dotted line in the gap above it.
export function barsSvg(bars: CardBar[], bx: number, by: number, rh: number, bh: number, fs: number, bwMax: number, right: number): string {
  const lab = (b: CardBar) => (b.is_self ? b.rank_label : b.value_str);
  const nameW = (b: CardBar) => textWidth(b.name, fs, b.is_self ? 700 : 500);
  const width = (b: CardBar, bw: number) => Math.max(bw * b.frac, 8);
  const inside = (b: CardBar, bw: number) => nameW(b) + 2 * PAD <= width(b, bw);
  const tail = (b: CardBar, bw: number) => (inside(b, bw) ? 0 : nameW(b) + (lab(b) ? GAP : 0))
    + (lab(b) ? textWidth(lab(b), fs, b.is_self ? 700 : 400) : 0);
  let bw = bwMax;
  for (let k = 0; k < 8; k++) {
    let fit = bw;
    for (const b of bars) {
      const tl = tail(b, bw);
      if (tl && bx + width(b, bw) + PAD + tl > right) fit = Math.min(fit, (right - bx - PAD - tl) / b.frac);
    }
    if (fit >= bw) break;
    bw = Math.floor(fit);
  }
  return bars.map((b, i) => {
    const w = width(b, bw), yy = by + i * rh, ty = num(yy + bh / 2 + fs * 0.36), weight = b.is_self ? 700 : 500;
    const inBar = inside(b, bw), nx = inBar ? bx + PAD : bx + w + PAD, lx = inBar ? bx + w + PAD : nx + nameW(b) + GAP;
    // the state's own bar carries its rank, not a second ₹ figure (one figure per image)
    const gy = num(yy - (rh - bh) / 2);
    return (b.break ? `<line x1="${bx}" x2="${right}" y1="${gy}" y2="${gy}" stroke="${C.on2}" stroke-width="3" stroke-dasharray="0 9" stroke-linecap="round"/>` : "")
      + `<rect x="${bx}" y="${yy}" width="${Math.round(w)}" height="${bh}" rx="3" fill="${b.is_self ? C.hi : C.bar}"/>`
      + t(num(nx), ty, fs, esc(b.name), C.on, weight)
      + (lab(b) ? t(num(lx), ty, fs, esc(lab(b)), b.is_self ? C.on : C.on2, b.is_self ? 700 : 400) : "");
  }).join("");
}

// A caption over the bar column at `y`: one line, made up to about 10% smaller to fit its width (20 px for the 22 px
// caption), as on the approved card. A caption that does not fit even then wraps at full size into balanced lines,
// the last at `y`, earlier lines above it.
export function capSvg(text: string, x: number, y: number, size: number, maxW: number): string {
  const fit = fitSize(text, size, maxW);
  if (fit >= Math.ceil(size * 0.9)) return t(x, y, fit, esc(text), C.on2);
  const lines = balance(text, size, maxW), lh = Math.round(size * 1.25);
  return lines.map((l, k) => t(x, y - (lines.length - 1 - k) * lh, size, esc(l), C.on2)).join("");
}

// The root of a standalone card file (resvg): namespace and pixel size, no class.
export const pngRoot = (W: number, H: number, label: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" font-family="${C.font}">`;

export function posterSvg(f: StateFacts | IncomeFacts, orient: "land" | "port", png = false): string {
  const c = f.card, L = LAYOUT[orient], { W, H, m } = L;
  const narrow = (pct: string) => (png ? "condensed" : pct);
  const [bx, by, rh, bh, fs, bw] = L.bars;
  // the left column ends before the bar column in landscape; in portrait it is the full width
  const colW = (orient === "land" ? bx - 24 : W - m) - m;
  const url = ORIGIN.replace(/^https?:\/\//, "") + f.path;
  const out = [`<rect width="${W}" height="${H}" fill="${C.field}"/>`,
    t(m, L.title[0], fitSize(c.title, L.title[1], colW, 600), esc(c.title), C.on2, 600),
    t(m - 6, L.num[0], L.num[1], esc(c.figure), C.on, 700, "start", narrow("75%")),
    t(m, L.unit[0], fitSize(c.unit, L.unit[1], colW), esc(c.unit), C.on),
    t(m, L.url[0], fitSize(url, L.url[1], colW, 600), esc(url), C.on2, 600)];
  const [y0, size, lh] = L.claim;
  (c.claim ?? []).forEach((line, k) => {  // the ratio phrase is red where a line starts with it
    const hi = c.claim_ratio && line.startsWith(c.claim_ratio) ? c.claim_ratio : "";
    const body = hi ? `<tspan fill="${C.hi}">${esc(hi)}</tspan>${esc(line.slice(hi.length))}` : esc(line);
    // sized on the 75% instance with room for the page's 80%
    const sz = fitSize(line, size, colW / 1.07, 700, true);
    out.push(`<text x="${m}" y="${y0 + k * lh}" font-size="${sz}" font-weight="700" fill="${C.on}" font-stretch="${narrow("80%")}">${body}</text>`);
  });
  out.push(capSvg(c.bars_title ?? "", bx, L.cap[0], L.cap[1], W - m - bx));
  out.push(barsSvg(c.bars ?? [], bx, by, rh, bh, fs, bw, W - m));
  const [fy, fs1, fs2] = L.foot;
  const src = esc(f.captions.card), lic = esc(S.licence2);
  if (orient === "land") {
    out.push(`<line x1="${m}" x2="${W - m}" y1="${fy - fs2 - 14}" y2="${fy - fs2 - 14}" stroke="${C.bar}" stroke-width="1.5"/>`);
    out.push(t(m, fy, fs1, `${src} ${lic}`, C.on2));
  } else {  // portrait is narrower: the credit on two lines, the brand beside the short second line
    out.push(`<line x1="${m}" x2="${W - m}" y1="${fy - 2 * fs1 - 34}" y2="${fy - 2 * fs1 - 34}" stroke="${C.bar}" stroke-width="1.5"/>`);
    out.push(t(m, fy - fs1 - 10, fs1, src, C.on2));
    out.push(t(m, fy, fs1, lic, C.on2));
  }
  out.push(t(W - m, fy, fs2, SITE_NAME, C.on, 700, "end", narrow("75%")));
  if (png) return pngRoot(W, H, c.label) + out.join("") + "</svg>";
  return `<svg viewBox="0 0 ${W} ${H}" class="card ${orient}" role="img" aria-label="${esc(c.label)}" font-family="${C.font}">` + out.join("") + "</svg>";
}
