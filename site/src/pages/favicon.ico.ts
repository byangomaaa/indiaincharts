// /favicon.ico: the favicon drawing at 32 × 32 inside an ICO file (src/lib/favicon.ts).
import { ico, iconPng } from "../lib/favicon.ts";

export function GET() {
  return new Response(ico(iconPng(32), 32), { headers: { "Content-Type": "image/x-icon" } });
}
