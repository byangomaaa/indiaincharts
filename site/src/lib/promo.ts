// The house promo for Pulse (docs/design-system.md "House promo (Pulse)"): which variant a page shows, the tagged
// links, and the in-content promo's QR code (drawn at build time into a static SVG, /p/qr-{v}.svg).
import qrcode from "qrcode-generator";
import type { PromoId } from "../strings/promo.ts";

const SITE = "https://pulsecardscanner.com/";
export const APP_STORE = "https://apps.apple.com/app/id6845108338";  // worldwide; Apple's short form of the listing address
const PLAY = "https://play.google.com/store/apps/details?id=in.pulsecardscanner.app";  // India only
const id = (v: PromoId) => v.toLowerCase();

export const webUrl = (v: PromoId) => `${SITE}?utm_source=indicharts&utm_medium=promo&utm_campaign=${id(v)}`;
export const playUrl = (v: PromoId) => `${PLAY}&referrer=utm_source%3Dindicharts%26utm_medium%3Dpromo%26utm_campaign%3D${id(v)}`;
export const qrPath = (v: PromoId) => `/p/qr-${id(v)}.svg`;

// The in-content promo (the page's first in-content space) by page; null: none on that page (Privacy, Terms, Contact,
// Corrections, the embed page, 404, admin).
const FIXED: Record<string, PromoId> = {
  "/": "A", "/economy/richest-state/": "A", "/economy/poorest-state/": "E", "/tools/inflation-calculator/": "C",
  "/economy/gsdp/ranking/": "C", "/economy/per-capita-income/ranking/": "A", "/economy/gdp-base-year/": "E",
  "/about/": "C", "/methodology/": "E",
};
export function inVariant(path: string): PromoId | null {
  if (FIXED[path]) return FIXED[path];
  if (/^\/economy\/(gsdp|per-capita-income)\/[^/]+\/$/.test(path)) return "B";
  return null;
}

// The sidebar promo (pages with a rail): the rotation by the page's place in the sorted list of rail pages, skipping
// the page's own in-content variant, so a page never shows one variant twice and neighbouring state pages differ.
// D runs in the sidebar only.
export const SIDE_ROTATION: PromoId[] = ["D", "E", "C", "A"];
export function sideVariant(path: string, railPaths: string[]): PromoId {
  const all = [...new Set([...railPaths, path])].sort();
  const i = all.indexOf(path), own = inVariant(path);
  const v = SIDE_ROTATION[i % SIDE_ROTATION.length];
  return v === own ? SIDE_ROTATION[(i + 1) % SIDE_ROTATION.length] : v;
}

// The QR code of a text as an SVG: dark modules on white, a 4-module quiet zone, one path of horizontal runs.
export function qrSvg(text: string): string {
  const q = qrcode(0, "M");
  q.addData(text, "Byte");
  q.make();
  const n = q.getModuleCount(), m = 4, size = n + 2 * m;
  let d = "";
  for (let r = 0; r < n; r++) {
    for (let c = 0; c < n; c++) {
      if (!q.isDark(r, c)) continue;
      let w = 1;
      while (c + w < n && q.isDark(r, c + w)) w++;
      d += `M${c + m} ${r + m}h${w}v1h-${w}z`;
      c += w - 1;
    }
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}" shape-rendering="crispEdges">` +
    `<rect width="${size}" height="${size}" fill="#fff"/><path d="${d}" fill="#000"/></svg>\n`;
}

// Every page with a rail (the content pages), from the facts.
export const railPaths = (pages: { kind: string; path: string }[]) => pages.filter((p) => p.kind !== "site").map((p) => p.path);
