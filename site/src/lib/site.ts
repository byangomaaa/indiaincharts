// Pieces the site pages share: the breadcrumb markup for JSON-LD, and lookups into the content pages' facts so that
// Methodology repeats a figure (base year, link factor, RBI table numbers) from the facts and never types it.
import type { PageFacts } from "./facts.ts";
import { ORIGIN } from "../strings/en.ts";

export function breadcrumbLd(trail: { name: string; path: string }[]) {
  return {
    "@type": "BreadcrumbList",
    itemListElement: trail.map((c, i) => ({ "@type": "ListItem", position: i + 1, name: c.name, item: `${ORIGIN}${c.path}` })),
  };
}

export function methodRows(f: PageFacts, labels: string[]): [string, string][] {
  return labels.map((l) => {
    const row = f.method.find((r) => r[0] === l);
    if (!row) throw new Error(`${f.page_id}: no method row "${l}"`);
    return row;
  });
}

export function sourceLine(f: PageFacts, startsWith: string): string {
  const s = f.sources.find((x) => x.startsWith(startsWith) || x.includes(startsWith));
  if (!s) throw new Error(`${f.page_id}: no source line with "${startsWith}"`);
  return s;
}

// Organization and WebSite for the home page's JSON-LD.
export function homeLd(name: string, description: string) {
  return [
    { "@type": "Organization", name, url: ORIGIN },
    { "@type": "WebSite", name, url: ORIGIN, description },
  ];
}
