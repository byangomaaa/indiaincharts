// Sitemaps and llms.txt from the facts (spec §4): absolute addresses, lastmod from "Last updated", the embed page in none.
import { test } from "node:test";
import assert from "node:assert/strict";
import { llmsTxt, sitemapGroups, sitemapIndex, urlset } from "../src/lib/seo.ts";
import type { PageFacts, SiteFacts } from "../src/lib/facts.ts";

const page = (kind: string, page_id: string, path: string, last_updated: string) => ({ kind, page_id, path, title: page_id, last_updated, links: [] });
const SITE = {
  schema: 1,
  pages: [page("state", "gsdp-goa", "/economy/gsdp/goa/", "2026-12-20"), page("state", "gsdp-bihar", "/economy/gsdp/bihar/", "2026-12-21"),
          page("ranking", "richest-state", "/economy/richest-state/", "2026-12-19"), page("calc", "inflation-calculator", "/tools/inflation-calculator/", "2026-12-18")],
  home: {}, corrections: [],
} as unknown as SiteFacts;

const facts = (kind: string, page_id: string, path: string, h1: string, meta: string, creators: string[]) =>
  ({ kind, page_id, path, h1, meta, jsonld: { "@graph": [{ "@type": "Dataset", creator: creators.map((name) => ({ "@type": "Organization", name })) }] } }) as unknown as PageFacts;
const PAGES = [
  facts("state", "gsdp-goa", "/economy/gsdp/goa/", "GDP of Goa", "Goa's GDP was ₹1.17 lakh crore in 2024-25 & more.", ["MoSPI"]),
  facts("state", "gsdp-bihar", "/economy/gsdp/bihar/", "GDP of Bihar", "Bihar's GDP was ₹9.9 lakh crore.", ["MoSPI", "Reserve Bank of India"]),
  facts("ranking", "richest-state", "/economy/richest-state/", "Richest state in India", "Maharashtra has the largest economy.", ["MoSPI"]),
  facts("calc", "inflation-calculator", "/tools/inflation-calculator/", "Inflation calculator", "₹100 in 2013 = ₹190.54 in Nov 2026.", ["MoSPI", "NITI Aayog"]),
];

test("content holds the state and ranking pages, tools the calculator, site the home and six site pages", () => {
  const g = sitemapGroups(SITE);
  assert.deepEqual(g.content.map((e) => e.loc), ["https://indicharts.com/economy/gsdp/goa/", "https://indicharts.com/economy/gsdp/bihar/", "https://indicharts.com/economy/richest-state/"]);
  assert.deepEqual(g.content.map((e) => e.lastmod), ["2026-12-20", "2026-12-21", "2026-12-19"]);
  assert.deepEqual(g.tools, [{ loc: "https://indicharts.com/tools/inflation-calculator/", lastmod: "2026-12-18" }]);
  assert.deepEqual(g.site.map((e) => e.loc.replace("https://indicharts.com", "")), ["/", "/about/", "/contact/", "/methodology/", "/corrections/", "/privacy/", "/terms/"]);
  for (const e of g.site) assert.equal(e.lastmod, "2026-12-21", "site pages: the newest Last updated of the content they show");
  for (const e of [...g.content, ...g.tools, ...g.site]) assert.doesNotMatch(e.loc, /\/embed\//);
});

test("urlset and the index are sitemap XML with absolute addresses and lastmod", () => {
  const g = sitemapGroups(SITE);
  const x = urlset(g.tools);
  assert.ok(x.startsWith('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'));
  assert.ok(x.includes("<url><loc>https://indicharts.com/tools/inflation-calculator/</loc><lastmod>2026-12-18</lastmod></url>"));
  const i = sitemapIndex(g);
  assert.ok(i.includes('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'));
  assert.ok(i.includes("<sitemap><loc>https://indicharts.com/sitemap-content.xml</loc><lastmod>2026-12-21</lastmod></sitemap>"));
  assert.ok(i.includes("<sitemap><loc>https://indicharts.com/sitemap-tools.xml</loc><lastmod>2026-12-18</lastmod></sitemap>"));
  assert.ok(i.includes("<sitemap><loc>https://indicharts.com/sitemap-site.xml</loc><lastmod>2026-12-21</lastmod></sitemap>"));
});

test("llms.txt: a paragraph naming the data sources, then Economy and Tools with one line per page", () => {
  const t = llmsTxt(PAGES);
  const [head, economy, tools] = t.split(/\n## /);
  assert.match(head, /^# IndiCharts\n\n> .+\n$/);
  assert.ok(head.includes("Data sources: MoSPI; Reserve Bank of India; NITI Aayog."));
  assert.equal(economy, "Economy\n\n- [Richest state in India](https://indicharts.com/economy/richest-state/): Maharashtra has the largest economy.\n"
    + "- [GDP of Goa](https://indicharts.com/economy/gsdp/goa/): Goa's GDP was ₹1.17 lakh crore in 2024-25 & more.\n"
    + "- [GDP of Bihar](https://indicharts.com/economy/gsdp/bihar/): Bihar's GDP was ₹9.9 lakh crore.\n");
  assert.equal(tools, "Tools\n\n- [Inflation calculator](https://indicharts.com/tools/inflation-calculator/): ₹100 in 2013 = ₹190.54 in Nov 2026.\n");
  assert.doesNotMatch(t, /\bwe\b|\bour\b/i);
});
