import { test } from "node:test";
import assert from "node:assert/strict";

process.env.INDICHARTS_ENV = "staging";
const { hashName, mediaUrl } = await import("../src/lib/media.ts");

test("hashName adds the first 8 hex characters of the SHA-256", () => {
  // SHA-256 of "x" begins 2d711642.
  assert.equal(hashName("cards", "gsdp-goa", "png", new TextEncoder().encode("x")), "cards/gsdp-goa.2d711642.png");
});

test("mediaUrl builds every address from MEDIA_BASE", () => {
  assert.equal(mediaUrl("cards/gsdp-goa.2d711642.png"), "/media/cards/gsdp-goa.2d711642.png");
});
