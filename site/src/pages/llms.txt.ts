// /llms.txt (spec §4): what the site is and where its data comes from, then every content page with its answer.
import { loadPage, loadSite } from "../lib/facts.ts";
import { llmsTxt } from "../lib/seo.ts";

export const GET = () => new Response(llmsTxt(loadSite().pages.map((p) => loadPage(p.page_id))), { headers: { "Content-Type": "text/plain; charset=utf-8" } });
