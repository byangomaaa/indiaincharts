// The build environment and the media address built from it (constraints: "Environment", "Media").
export type BuildEnv = "staging" | "production";

export function buildEnv(): BuildEnv {
  const v = process.env.INDICHARTS_ENV;
  if (v === "staging" || v === "production") return v;
  throw new Error(`INDICHARTS_ENV must be staging or production, got "${v ?? ""}"`);
}

// Staging serves media inside its own Worker; production from the media host.
export const MEDIA_BASE: string = buildEnv() === "staging" ? "/media" : "https://media.indicharts.com";
