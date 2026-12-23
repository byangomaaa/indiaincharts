// The state page's share card in the Poster layout (common.poster_card), as SVG text. Layout only: the title, figure,
// unit, claim, bar names and labels come from the facts `card`; the credit is the card caption plus the fixed licence.
// The site address sits directly under the number, so cropping it off also crops the figure.
// With `png`, the same drawing is a standalone file for resvg (src/cards/card.ts): namespace, size, no class, and
// font-stretch as a keyword, the only form resvg reads.
import type { StateFacts } from "./facts.ts";
import { esc } from "./text.ts";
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

// The root of a standalone card file (resvg): namespace and pixel size, no class.
export const pngRoot = (W: number, H: number, label: string) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" font-family="${C.font}">`;

export function posterSvg(f: StateFacts, orient: "land" | "port", png = false): string {
  const c = f.card, L = LAYOUT[orient], { W, H, m } = L;
  const narrow = (pct: string) => (png ? "condensed" : pct);
  const out = [`<rect width="${W}" height="${H}" fill="${C.field}"/>`,
    t(m, L.title[0], L.title[1], esc(c.title), C.on2, 600),
    t(m - 6, L.num[0], L.num[1], esc(c.figure), C.on, 700, "start", narrow("75%")),
    t(m, L.unit[0], L.unit[1], esc(c.unit), C.on),
    t(m, L.url[0], L.url[1], esc(ORIGIN.replace(/^https?:\/\//, "") + f.path), C.on2, 600)];
  const [y0, size, lh] = L.claim;
  (c.claim ?? []).forEach((line, k) => {  // the ratio phrase is red where a line starts with it
    const hi = c.claim_ratio && line.startsWith(c.claim_ratio) ? c.claim_ratio : "";
    const body = hi ? `<tspan fill="${C.hi}">${esc(hi)}</tspan>${esc(line.slice(hi.length))}` : esc(line);
    out.push(`<text x="${m}" y="${y0 + k * lh}" font-size="${size}" font-weight="700" fill="${C.on}" font-stretch="${narrow("80%")}">${body}</text>`);
  });
  const [bx, by, rh, bh, fs, bw] = L.bars;
  out.push(t(bx, L.cap[0], L.cap[1], esc(c.bars_title ?? ""), C.on2));
  (c.bars ?? []).forEach((b, i) => {
    const w = Math.max(bw * b.frac, 8), yy = by + i * rh, ty = num(yy + bh / 2 + fs * 0.36);
    // the state's own bar carries its rank, not a second ₹ figure (one figure per image)
    out.push(`<rect x="${bx}" y="${yy}" width="${Math.round(w)}" height="${bh}" rx="3" fill="${b.is_self ? C.hi : C.bar}"/>`
      + t(bx + 12, ty, fs, esc(b.name), C.on, b.is_self ? 700 : 500)
      + t(num(bx + w + 12), ty, fs, esc(b.is_self ? b.rank_label : b.value_str), b.is_self ? C.on : C.on2, b.is_self ? 700 : 400));
  });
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
