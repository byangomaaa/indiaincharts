// /sitemap-index.xml: the three sitemaps, each with the newest lastmod it lists (spec §4).
import { loadSite } from "../lib/facts.ts";
import { sitemapGroups, sitemapIndex } from "../lib/seo.ts";

export const GET = () => new Response(sitemapIndex(sitemapGroups(loadSite())), { headers: { "Content-Type": "application/xml" } });
