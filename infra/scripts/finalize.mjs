// Writes the environment's _headers and robots.txt into a built site directory; production loses /admin.
import { writeFileSync, existsSync, rmSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

export const ENVS = ["staging", "production"];
export const CSP =
  "default-src 'self'; img-src 'self' https://media.indicharts.com data:; style-src 'self'; " +
  "script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'";
const COMMON = [
  `Content-Security-Policy: ${CSP}`,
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
  const lines = ["/*", ...COMMON.map((h) => `  ${h}`)];
  if (env === "staging") lines.push("  X-Robots-Tag: noindex");
  return lines.join("\n") + "\n";
}

export function robotsFor(env) {
  check(env);
  return env === "staging" ? "User-agent: *\nDisallow: /\n" : "User-agent: *\nAllow: /\n";
}

export function finalize(distDir, env) {
  for (const own of ["_headers", "_redirects"])
    if (existsSync(join(distDir, own)))
      throw new Error(`${own} already exists in ${distDir}: add its rules to finalize.mjs instead of site/public`);
  writeFileSync(join(distDir, "_headers"), headersFor(env));
  writeFileSync(join(distDir, "robots.txt"), robotsFor(env));
  if (env === "production") rmSync(join(distDir, "admin"), { recursive: true, force: true });
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [distDir, env] = process.argv.slice(2);
  finalize(distDir, env);
  console.log(`finalize: wrote _headers and robots.txt for ${env} into ${distDir}`);
}
