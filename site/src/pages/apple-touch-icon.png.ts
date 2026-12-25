// /apple-touch-icon.png: the favicon drawing at 180 × 180, full-bleed (src/lib/favicon.ts).
import { iconPng } from "../lib/favicon.ts";

export function GET() {
  return new Response(iconPng(180, false), { headers: { "Content-Type": "image/png" } });
}
