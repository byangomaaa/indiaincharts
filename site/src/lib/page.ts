// What every page takes from the media manifest: the absolute card address for og:image, the card name for share.js,
// the CSV address for the CSV controls, and the JSON-LD with the CSV and card filled in (the facts leave them null).
import { loadMedia, type Media, type PageFacts } from "./facts.ts";
import { mediaAbs, mediaUrl } from "./media.ts";

let MEDIA: Media | null = null;
const media = () => (MEDIA ??= loadMedia());

export interface PageMediaUrls { card: string; ogImage: string; csvUrl: string; jsonld: Record<string, unknown> }

export function mediaOf(f: PageFacts): PageMediaUrls {
  const m = media().pages[f.page_id];
  if (!m) throw new Error(`media.json: no entry for ${f.page_id}`);
  return { card: m.card, ogImage: mediaAbs(m.card), csvUrl: mediaUrl(m.csv), jsonld: withMedia(f, mediaAbs(m.csv), mediaAbs(m.card)) };
}

// The home and site pages share the brand card.
export function brandImage(): string {
  return mediaAbs(media().site.card);
}

// A copy of the page's JSON-LD whose Dataset names the CSV (distribution.contentUrl) and the card (image).
function withMedia(f: PageFacts, csv: string, card: string): Record<string, unknown> {
  const ld = structuredClone(f.jsonld) as { "@graph"?: Record<string, unknown>[] };
  const ds = (ld["@graph"] ?? []).find((n) => n["@type"] === "Dataset");
  if (!ds) throw new Error(`facts/${f.page_id}.json: JSON-LD has no Dataset`);
  ds.distribution = { ...(ds.distribution as object), contentUrl: csv };
  ds.image = card;
  return ld as Record<string, unknown>;
}
