// The house promo for Pulse, the owner's business card scanner app (owner approved 2026-12-26; docs/decisions.md and
// docs/design-system.md "House promo (Pulse)"). The wording is the approved short copy (Ink redesign, owner approved
// 2026-12-26), word for word: h the headline, its plain part then its highlighted part; b one short line; t three tags.
// B's headline names the page's state or UT ({State}, from the facts).
export type PromoId = "A" | "B" | "C" | "D" | "E";

export const PROMO = {
  name: "Pulse",
  label: "From the makers of IndiCharts",
  aria: "Pulse, from the makers of IndiCharts",
  shot: "Pulse app home screen",
  web: "Visit pulsecardscanner.com",
  get: "Get the app",
  qr: "Scan to get the app",
  qrAlt: "QR code for pulsecardscanner.com",
  appStore: "Download on the App Store",
  play: "Get it on Google Play",
} as const;

type Wording = { h: [string, string]; b: string; t: [string, string, string] };

// A Conferences, B State business, C Follow-up, D Expo stall, E Before a meeting.
export const VARIANTS: Record<PromoId, Wording> = {
  A: { h: ["A stack of cards.", "One photo."], b: "Each card becomes a contact, ready to call or WhatsApp.", t: ["Call", "WhatsApp", "Save to phone"] },
  B: { h: ["Doing business in", "{State}."], b: "Indian visiting cards, read right in seconds.", t: ["+91 added", "STD codes kept", "GSTIN checked"] },
  C: { h: ["Follow up on", "the right day."], b: "A reminder on each day a call is due.", t: ["New", "Contacted", "Follow-up"] },
  D: { h: ["Your stall.", "Every visitor."], b: "Visitors scan your QR. Each lead is filed under the event.", t: ["Excel", "CSV", "CRM export"] },
  E: { h: ["Know them", "before you call."], b: "Pulse Brief: the person and the company, with sources.", t: ["Person", "Company", "Sources"] },
};

// The wording of one variant; state fills B's {State} (required for B).
export function promoLines(v: PromoId, state?: string): Wording {
  const w = VARIANTS[v];
  if (v === "B" && !state) throw new Error("promo B needs the page's state or UT name");
  return { ...w, h: [w.h[0], w.h[1].replace("{State}", state ?? "")] };
}
