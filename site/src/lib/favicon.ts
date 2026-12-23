// The favicon (owner review 2026-12-23): "IC" in light text on an ink tile, with a red dot in the mouth of the C, drawn
// as shapes (no font) so every tab, light or dark, shows the same mark. One drawing makes /favicon.svg, the 32 × 32
// /favicon.ico and the 180 × 180 /apple-touch-icon.png (full-bleed: iOS rounds the corners itself).
import { Resvg } from "@resvg/resvg-js";

const INK = "#141414", ON = "#f1f1ef", RED = "#ca3324";  // tokens.css --ink, --bg and --hl (light theme)

export function iconSvg(rounded = true, size?: number): string {
  const wh = size ? ` width="${size}" height="${size}"` : "";
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"${wh}>`
    + `<rect width="32" height="32"${rounded ? ' rx="7"' : ""} fill="${INK}"/>`
    + `<rect x="5" y="8" width="4" height="16" fill="${ON}"/>`
    + `<path d="M23.24 11.76A6 6 0 1 0 23.24 20.24" fill="none" stroke="${ON}" stroke-width="4"/>`
    + `<circle cx="25.6" cy="16" r="2.4" fill="${RED}"/></svg>`;
}

export function iconPng(size: number, rounded = true): Uint8Array {
  return new Resvg(iconSvg(rounded, size), { font: { loadSystemFonts: false } }).render().asPng();
}

// An ICO file holding one PNG image (the form every current browser reads).
export function ico(png: Uint8Array, size: number): Uint8Array {
  const head = new Uint8Array(22), v = new DataView(head.buffer);
  v.setUint16(2, 1, true); v.setUint16(4, 1, true);                 // type 1 (icon), one image
  head[6] = size; head[7] = size;                                   // width, height (0 means 256)
  v.setUint16(10, 1, true); v.setUint16(12, 32, true);              // planes, bits per pixel
  v.setUint32(14, png.length, true); v.setUint32(18, 22, true);     // image size, offset after the directory
  const out = new Uint8Array(22 + png.length);
  out.set(head); out.set(png, 22);
  return out;
}
