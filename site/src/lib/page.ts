// What every content page takes from the media manifest: the og:image and the card's build-time download.
import { loadMedia } from "./facts.ts";
import { mediaUrl } from "./media.ts";

const MEDIA = loadMedia();

export function mediaOf(pageId: string): { card: string | null; ogImage: string | null } {
  const files = MEDIA?.[pageId];
  return { card: files?.card ?? null, ogImage: files ? mediaUrl(files.card) : null };
}
