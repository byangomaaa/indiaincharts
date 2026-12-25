// Media addresses and the content-hashed file names they use (cards/{id}.{h8}.png and the like).
import { createHash } from "node:crypto";
import { MEDIA_BASE, MEDIA_ORIGIN } from "./env.ts";

export function mediaUrl(rel: string): string {
  return `${MEDIA_BASE}/${rel}`;
}

// The same file as an absolute address (og:image, JSON-LD), on staging and production alike.
export function mediaAbs(rel: string): string {
  return `${MEDIA_ORIGIN}/${rel}`;
}

export function hashName(prefix: string, id: string, ext: string, bytes: Uint8Array): string {
  const h8 = createHash("sha256").update(bytes).digest("hex").slice(0, 8);
  return `${prefix}/${id}.${h8}.${ext}`;
}
