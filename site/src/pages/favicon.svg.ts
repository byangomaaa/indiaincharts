// /favicon.svg (src/lib/favicon.ts).
import { iconSvg } from "../lib/favicon.ts";

export function GET() {
  return new Response(iconSvg(), { headers: { "Content-Type": "image/svg+xml" } });
}
