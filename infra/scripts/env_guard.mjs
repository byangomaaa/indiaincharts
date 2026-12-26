// Checks a built site for its environment's rules, and the Wrangler configs for disabled spare addresses.
import { readFileSync, readdirSync, existsSync, statSync } from "node:fs";
import { join, relative, extname } from "node:path";
import { fileURLToPath } from "node:url";
import { ENVS } from "./finalize.mjs";
import { KEY } from "./indexnow.mjs";

const TEXT = new Set([".html", ".css", ".js", ".mjs", ".json", ".xml", ".txt", ".svg", ".webmanifest", ".csv", ".map", ".htm", ""]);

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else yield p;
  }
}

export const BEACON_SRC = "https://static.cloudflareinsights.com/beacon.min.js";

export function checkBuild(distDir, env) {
  if (!ENVS.includes(env)) throw new Error(`unknown environment: "${env}"`);
  const problems = [];
  const headersPath = join(distDir, "_headers");
  const robotsPath = join(distDir, "robots.txt");
  const headers = existsSync(headersPath) ? readFileSync(headersPath, "utf8") : null;
  const robots = existsSync(robotsPath) ? readFileSync(robotsPath, "utf8") : null;
  if (headers === null) problems.push("_headers is missing");
  if (robots === null) problems.push("robots.txt is missing");

  for (const h of ["Content-Security-Policy", "Strict-Transport-Security"])
    if (headers !== null && !new RegExp(`^\\/\\*\\n(?:[ \\t].*\\n)*?[ \\t]+${h}: `, "m").test(headers))
      problems.push(`_headers: ${env} must send '${h}' on /*`);

  const keyPath = join(distDir, `${KEY}.txt`);
  if (env === "staging" && existsSync(keyPath)) problems.push(`${KEY}.txt: the IndexNow key file belongs to production only`);
  if (env === "production" && (!existsSync(keyPath) || readFileSync(keyPath, "utf8") !== KEY))
    problems.push(`${KEY}.txt: production must serve the IndexNow key`);

  if (env === "staging") {
    for (const file of walk(distDir)) {
      if (!TEXT.has(extname(file))) continue;
      if (/cloudflareinsights/i.test(readFileSync(file, "utf8")))
        problems.push(`${relative(distDir, file)}: staging must not load Cloudflare Web Analytics (cloudflareinsights)`);
    }
    if (headers !== null && !/^\/\*\n(?:[ \t].*\n)*?[ \t]+X-Robots-Tag: noindex$/m.test(headers))
      problems.push("_headers: staging must send 'X-Robots-Tag: noindex' on /*");
    if (robots !== null && !/^Disallow: \/\s*$/m.test(robots)) problems.push("robots.txt: staging must 'Disallow: /'");
  } else {
    if (robots !== null && /^Disallow: \/\s*$/m.test(robots)) problems.push("robots.txt: production must not 'Disallow: /'");
    if (existsSync(join(distDir, "admin"))) problems.push("admin/: the admin page must never be in a production build");
    // The chart embed page must stay out of search results: its robots meta is required, and the one allowed 'noindex'.
    const embed = join(distDir, "embed", "index.html");
    if (!existsSync(embed) || !/<meta name="robots" content="noindex">/.test(readFileSync(embed, "utf8")))
      problems.push(`${join("embed", "index.html")}: production must carry <meta name="robots" content="noindex">`);
    for (const file of walk(distDir)) {
      if (!TEXT.has(extname(file))) continue;
      const body = readFileSync(file, "utf8");
      const rel = relative(distDir, file);
      if (/noindex/i.test(body) && rel !== join("embed", "index.html")) problems.push(`${rel}: production contains 'noindex'`);
      if (/staging\.indicharts\.com/i.test(body)) problems.push(`${rel}: production contains 'staging.indicharts.com'`);
      if (/class="ad /.test(body)) problems.push(`${rel}: production contains an ad box (class="ad ")`);
      if (/(?:src|href)="\/media\//.test(body)) problems.push(`${rel}: production contains a /media/ path (media is served from the media host)`);
      if (/\.workers\.dev/i.test(body)) problems.push(`${rel}: production contains a '.workers.dev' address`);
      // Every production page but the embed page counts visits (Cloudflare Web Analytics, launch 2026-12-26).
      if (extname(file) === ".html" && rel !== join("embed", "index.html") && !body.includes(BEACON_SRC))
        problems.push(`${rel}: production page without the analytics beacon (${BEACON_SRC})`);
    }
  }
  return problems;
}

export function checkConfigs(paths) {
  const problems = [];
  for (const p of paths) {
    const c = JSON.parse(readFileSync(p, "utf8"));
    if (c.workers_dev !== false) problems.push(`${p}: workers_dev must be false`);
    if (c.preview_urls !== false) problems.push(`${p}: preview_urls must be false`);
    if ("main" in c) problems.push(`${p}: no Worker script allowed (remove "main")`);
    if (!c.assets || !c.assets.directory) problems.push(`${p}: assets.directory is required`);
    // the site's relative links ("../goa/") resolve only if every page address ends in "/" (Task 19)
    if (/(^|\/)site\/dist\/?$/.test(c.assets?.directory ?? "") && c.assets.html_handling !== "auto-trailing-slash")
      problems.push(`${p}: html_handling must be "auto-trailing-slash" (the site's relative links need it)`);
  }
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [mode, ...args] = process.argv.slice(2);
  const problems = mode === "build" ? checkBuild(args[0], args[1]) : mode === "configs" ? checkConfigs(args) : [`unknown mode: ${mode}`];
  for (const p of problems) console.error(`env-guard: ${p}`);
  if (problems.length) process.exit(1);
  console.log(`env-guard: ${mode} OK`);
}
