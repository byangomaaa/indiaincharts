// Writes the environment's _headers and robots.txt into a built site directory; production loses /admin, staging gets
// the media build under /media/ (its MEDIA_BASE).
import { writeFileSync, existsSync, rmSync, cpSync } from "node:fs";
import { isAbsolute, join } from "node:path";
import { fileURLToPath } from "node:url";
import { KEY } from "./indexnow.mjs";

export const ENVS = ["staging", "production"];
const MEDIA_HOST = "https://media.indicharts.com";
// blob: lets share.js draw images from SVG (Ruling R1); the media host serves cards and CSVs that share.js fetches.
// Production pages (not the embed page) load the Cloudflare Web Analytics beacon, which posts to cloudflareinsights.com
// (launch 2026-12-26); staging is never counted.
const BEACON_SCRIPT = "https://static.cloudflareinsights.com";
const BEACON_REPORT = "https://cloudflareinsights.com";
const policy = (frameAncestors, analytics = false) =>
  `default-src 'self'; img-src 'self' ${MEDIA_HOST} data: blob:; style-src 'self'; ` +
  `script-src 'self'${analytics ? ` ${BEACON_SCRIPT}` : ""}; font-src 'self'; ` +
  `connect-src 'self' ${MEDIA_HOST}${analytics ? ` ${BEACON_REPORT}` : ""}; frame-ancestors ${frameAncestors}; base-uri 'self'; form-action 'self'`;
export const CSP = policy("'none'");
export const PRODUCTION_CSP = policy("'none'", true);
// The embed page may be framed anywhere. Cloudflare joins every matching rule's headers, so the /* policy (and its
// frame-ancestors 'none') is detached first; otherwise the browser would apply both policies.
export const EMBED_CSP = policy("*");
export const SITEMAP = "https://indicharts.com/sitemap-index.xml";
export const MEDIA_OUT = fileURLToPath(new URL("../../site/.media/", import.meta.url));

// The media build directory: MEDIA_OUT from the environment, which must be absolute (site/scripts/media.ts runs in
// site/, this script in the repository root, so a relative path would name two places), else site/.media.
export function mediaOutDir(env = process.env) {
  if (!env.MEDIA_OUT) return MEDIA_OUT;
  if (!isAbsolute(env.MEDIA_OUT)) throw new Error(`MEDIA_OUT must be an absolute path, got "${env.MEDIA_OUT}"`);
  return env.MEDIA_OUT;
}
const COMMON = [
  "Strict-Transport-Security: max-age=31536000; includeSubDomains",
  "X-Content-Type-Options: nosniff",
  "Referrer-Policy: strict-origin-when-cross-origin",
  "Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()",
];

function check(env) {
  if (!ENVS.includes(env)) throw new Error(`unknown environment: "${env}"`);
}

export function headersFor(env) {
  check(env);
  const csp = env === "production" ? PRODUCTION_CSP : CSP;
  const lines = ["/*", `  Content-Security-Policy: ${csp}`, ...COMMON.map((h) => `  ${h}`)];
  if (env === "staging") lines.push("  X-Robots-Tag: noindex");
  lines.push("/embed/*", "  ! Content-Security-Policy", `  Content-Security-Policy: ${EMBED_CSP}`);
  return lines.join("\n") + "\n";
}

export function robotsFor(env) {
  check(env);
  return env === "staging" ? "User-agent: *\nDisallow: /\n" : `User-agent: *\nAllow: /\nSitemap: ${SITEMAP}\n`;
}

// mediaDir: the media build (site/scripts/media.ts output). Staging serves it inside its own Worker under /media/;
// production deploys it to the media host instead.
export function finalize(distDir, env, mediaDir) {
  for (const own of ["_headers", "_redirects"])
    if (existsSync(join(distDir, own)))
      throw new Error(`${own} already exists in ${distDir}: add its rules to finalize.mjs instead of site/public`);
  writeFileSync(join(distDir, "_headers"), headersFor(env));
  writeFileSync(join(distDir, "robots.txt"), robotsFor(env));
  if (env === "production") {
    rmSync(join(distDir, "admin"), { recursive: true, force: true });
    writeFileSync(join(distDir, `${KEY}.txt`), KEY); // IndexNow's proof that the host is ours (indexnow.mjs)
  }
  if (env === "staging" && mediaDir !== undefined) {
    if (!existsSync(mediaDir))
      throw new Error(`media build not found at ${mediaDir} (npm run build writes it)`);
    cpSync(mediaDir, join(distDir, "media"), { recursive: true });
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [distDir, env] = process.argv.slice(2);
  const mediaDir = mediaOutDir();
  finalize(distDir, env, mediaDir);
  console.log(`finalize: wrote _headers and robots.txt for ${env} into ${distDir}` + (env === "staging" ? `; copied ${mediaDir} to media/` : ""));
}
