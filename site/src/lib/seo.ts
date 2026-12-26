// Sitemaps and llms.txt (spec §4). Production addresses on every build (staging stays locked and disallowed).
// The embed page is in no sitemap, so it never competes with the state pages in search.
import type { PageFacts, SiteFacts } from "./facts.ts";
import { esc } from "./text.ts";
import { FOOTER_LINKS, LLMS, ORIGIN, SITE_NAME } from "../strings/en.ts";

export interface SitemapEntry { loc: string; lastmod: string }
export type SitemapGroups = { content: SitemapEntry[]; tools: SitemapEntry[]; site: SitemapEntry[] };

const newest = (dates: string[]) => dates.reduce((a, b) => (b > a ? b : a));

// content: state, income and ranking pages; tools: the calculator; site: home and the six site pages. lastmod is the page's
// "Last updated"; the home and site pages, which carry no data date of their own, take the newest one on the site.
export function sitemapGroups(site: SiteFacts): SitemapGroups {
  const entry = (p: { path: string; last_updated: string }) => ({ loc: `${ORIGIN}${p.path}`, lastmod: p.last_updated });
  const latest = newest(site.pages.map((p) => p.last_updated));
  return {
    content: site.pages.filter((p) => p.kind === "state" || p.kind === "income" || p.kind === "ranking").map(entry),
    tools: site.pages.filter((p) => p.kind === "calc").map(entry),
    site: ["/", ...FOOTER_LINKS.map((l) => l.href)].map((path) => ({ loc: `${ORIGIN}${path}`, lastmod: latest })),
  };
}

const XML = '<?xml version="1.0" encoding="UTF-8"?>\n';
const NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"';

export function urlset(entries: SitemapEntry[]): string {
  return `${XML}<urlset ${NS}>\n${entries.map((e) => `<url><loc>${esc(e.loc)}</loc><lastmod>${e.lastmod}</lastmod></url>`).join("\n")}\n</urlset>\n`;
}

export function sitemapIndex(groups: SitemapGroups): string {
  const items = Object.entries(groups).map(([name, entries]) =>
    `<sitemap><loc>${ORIGIN}/sitemap-${name}.xml</loc><lastmod>${newest(entries.map((e) => e.lastmod))}</lastmod></sitemap>`);
  return `${XML}<sitemapindex ${NS}>\n${items.join("\n")}\n</sitemapindex>\n`;
}

// The data's publishers, in order of first appearance, from the pages' Dataset creators.
function publishers(pages: PageFacts[]): string[] {
  const names = pages.flatMap((f) => ((f.jsonld["@graph"] ?? []) as { "@type": string; creator?: { name: string }[] }[])
    .filter((n) => n["@type"] === "Dataset").flatMap((n) => (n.creator ?? []).map((c) => c.name)));
  return [...new Set(names)];
}

// llms.txt (llmstxt.org form): the name, one paragraph on the site and its sources, then Economy (ranking pages, then
// state and income pages) and Tools, one line per page: its heading, address and the answer (the meta description).
export function llmsTxt(pages: PageFacts[]): string {
  const line = (f: PageFacts) => `- [${f.h1}](${ORIGIN}${f.path}): ${f.meta}`;
  const economy = [...pages.filter((f) => f.kind === "ranking"), ...pages.filter((f) => f.kind === "state"), ...pages.filter((f) => f.kind === "income")];
  return `# ${SITE_NAME}\n\n> ${LLMS.about} Data sources: ${publishers(pages).join("; ")}. ${LLMS.licence}\n\n`
    + `## ${LLMS.economy}\n\n${economy.map(line).join("\n")}\n\n`
    + `## ${LLMS.tools}\n\n${pages.filter((f) => f.kind === "calc").map(line).join("\n")}\n`;
}
