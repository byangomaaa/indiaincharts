// The calculator's index data, served same-origin for calc.js (Ruling R3): site/.facts/cpi.json as the facts step wrote it.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { FACTS_DIR } from "../../../lib/facts.ts";

export function GET() {
  const body = readFileSync(join(FACTS_DIR, "cpi.json"), "utf8");
  JSON.parse(body); // a broken file stops the build here
  return new Response(body, { headers: { "Content-Type": "application/json" } });
}
