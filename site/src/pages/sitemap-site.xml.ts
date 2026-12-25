// /sitemap-site.xml (spec §4): absolute addresses, lastmod from "Last updated".
import { loadSite } from "../lib/facts.ts";
import { sitemapGroups, urlset } from "../lib/seo.ts";

export const GET = () => new Response(urlset(sitemapGroups(loadSite()).site), { headers: { "Content-Type": "application/xml" } });
