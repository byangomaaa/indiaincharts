// IndexNow (https://www.indexnow.org): tells Bing and the other participating search engines which pages changed.
//   before <file>            before a production deploy: saves the live sitemaps' addresses and dates
//   announce <file> <dist>   after it: announces the pages whose date changed, new pages and removed pages
//   all                      announces every address of the live sitemaps (once at set-up, by hand)
// "Changed" means the sitemap's lastmod, a page's "Last updated": a design change alone announces nothing.
// The key is public by design: it is served at /{KEY}.txt (finalize.mjs, production only) to prove the host is ours.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

export const KEY = "81f2e4537c8d789002eafe9dc4506c0d";
export const ENDPOINT = "https://api.indexnow.org/indexnow";
const HOST = "indicharts.com";
const ORIGIN = `https://${HOST}`;
const INDEX = "sitemap-index.xml";
const UA = { "user-agent": "IndiCharts-deploy (+https://indicharts.com)" };
const opts = () => ({ redirect: "manual", headers: UA, signal: AbortSignal.timeout(20_000) });

const locs = (xml) => [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
const dates = (xml) => Object.fromEntries([...xml.matchAll(/<url><loc>([^<]+)<\/loc><lastmod>([^<]+)<\/lastmod><\/url>/g)].map((m) => [m[1], m[2]]));

// {address: lastmod} of every page, through read(file name).
async function pages(read) {
  const maps = locs(await read(INDEX));
  if (!maps.length) throw new Error(`${INDEX} lists no sitemaps`);
  const all = Object.assign({}, ...(await Promise.all(maps.map(async (m) => dates(await read(m.slice(ORIGIN.length + 1)))))));
  if (!Object.keys(all).length) throw new Error("the sitemaps list no pages");
  return all;
}

export const readLive = (f) => pages(async (name) => {
  const r = await f(`${ORIGIN}/${name}`, opts());
  if (r.status !== 200) throw new Error(`${ORIGIN}/${name}: expected 200, got ${r.status}`);
  return r.text();
});
export const readBuild = (dist) => pages(async (name) => readFileSync(join(dist, name), "utf8"));

export const changed = (before, after) =>
  [...new Set([...Object.keys(after), ...Object.keys(before)])].filter((u) => before[u] !== after[u]).sort();

export async function submit(urls, f, { wait = (ms) => new Promise((r) => setTimeout(r, ms)), log = console.log } = {}) {
  if (!urls.length) return log("indexnow: no page changed, nothing announced");
  for (const u of urls) if (!u.startsWith(`${ORIGIN}/`)) throw new Error(`${u} is not a production address`);
  const keyLocation = `${ORIGIN}/${KEY}.txt`;
  for (let i = 1; ; i++) {
    const r = await f(keyLocation, opts());
    if (r.status === 200 && (await r.text()).trim() === KEY) break;
    if (i === 6) throw new Error(`the key file ${keyLocation} is not live (${r.status})`);
    await wait(5000);
  }
  const r = await f(ENDPOINT, { ...opts(), method: "POST", headers: { ...UA, "content-type": "application/json; charset=utf-8" },
    body: JSON.stringify({ host: HOST, key: KEY, keyLocation, urlList: urls }) });
  if (r.status !== 200 && r.status !== 202) throw new Error(`IndexNow answered ${r.status}: ${(await r.text()).slice(0, 200)}`);
  log(`indexnow: announced ${urls.length} page(s), answer ${r.status}`);
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [mode, file, dist] = process.argv.slice(2);
  try {
    if (mode === "before") writeFileSync(file, JSON.stringify(await readLive(fetch)));
    else if (mode === "announce") await submit(changed(JSON.parse(readFileSync(file, "utf8")), await readBuild(dist)), fetch);
    else if (mode === "all") await submit(Object.keys(await readLive(fetch)), fetch);
    else throw new Error("usage: indexnow.mjs before <file> | announce <file> <dist> | all");
  } catch (e) {
    console.error(`${process.env.GITHUB_ACTIONS ? "::warning::" : ""}indexnow: ${e.message}`);
    process.exit(1);
  }
}
