// The build environment and the media address built from it (constraints: "Environment", "Media").
export type BuildEnv = "staging" | "production";

export function buildEnv(): BuildEnv {
  const v = process.env.INDICHARTS_ENV;
  if (v === "staging" || v === "production") return v;
  throw new Error(`INDICHARTS_ENV must be staging or production, got "${v ?? ""}"`);
}

// Staging serves media inside its own Worker; production from the media host.
export const MEDIA_BASE: string = buildEnv() === "staging" ? "/media" : "https://media.indicharts.com";

// Absolute media addresses for og:image and JSON-LD: production's media host as it is; staging's /media under the
// staging origin (Access-locked, so link previews of staging pages stay blank).
export const STAGING_ORIGIN = "https://staging.indicharts.com";
export const MEDIA_ORIGIN: string = MEDIA_BASE.startsWith("https://") ? MEDIA_BASE : `${STAGING_ORIGIN}${MEDIA_BASE}`;

// Visit counting (launch 2026-12-26): Cloudflare Web Analytics, cookieless, on production pages only (staging is never
// counted). The site token is public by design: it is printed in every page's source. Allowed in the production CSP
// (infra/scripts/finalize.mjs); env_guard checks every production page carries it and no staging page does.
export const ANALYTICS: { src: string; beacon: string } | null = buildEnv() === "production"
  ? { src: "https://static.cloudflareinsights.com/beacon.min.js", beacon: '{"token": "05d5974c93d2435085b8b08f896ba1fc"}' }
  : null;
