// The house promo for Pulse, the owner's business card scanner app (owner approved 2026-12-26; docs/decisions.md and
// docs/design-system.md "House promo (Pulse)"). The wording is the approved wording, word for word: each array item is
// one line on the page. B's headline names the page's state or UT ({State}, from the facts).
export type PromoId = "A" | "B" | "C" | "D" | "E";

export const PROMO = {
  name: "Pulse",
  label: "From the makers of IndiCharts",
  aria: "Pulse, from the makers of IndiCharts",
  icon: "Pulse app icon",
  web: "Visit pulsecardscanner.com",
  qr: "Scan to get the app",
  qrAlt: "QR code for pulsecardscanner.com",
  shot: "Pulse home screen: contacts due for a follow-up and a live expo",
  appStore: "Download on the App Store",
  play: "Get it on Google Play",
} as const;

// A Conferences, B State business, C Follow-up, D Expo stall, E Before a meeting.
export const VARIANTS: Record<PromoId, { h: string[]; b: string[] }> = {
  A: {
    h: ["Back from a conference", "with a pocket of visiting cards."],
    b: ["Lay them on a table and take one photo.", "Pulse turns each card into a phone contact,", "ready to call or WhatsApp."],
  },
  B: {
    h: ["Meeting businesses", "in {State}."],
    b: ["Pulse reads Indian visiting cards in seconds:", "+91 added to mobiles,", "landlines kept with their STD code,", "GSTIN checked."],
  },
  C: {
    h: ["Every card you collect", "gets a follow-up date."],
    b: ["Pulse marks each contact", "New, Contacted or Follow-up,", "and reminds you on the day a call is due."],
  },
  D: {
    h: ["Running a stall", "at an expo."],
    b: ["Visitors scan your QR", "and type their own details.", "Each lead is filed under the event,", "ready for Excel or your CRM."],
  },
  E: {
    h: ["Know who you are meeting."],
    b: ["Pulse Brief searches the web", "on the person and their company", "before you call, with sources."],
  },
};

// The lines of one variant; state fills B's {State} (required for B).
export function promoLines(v: PromoId, state?: string): { h: string[]; b: string[] } {
  const w = VARIANTS[v];
  if (v === "B" && !state) throw new Error("promo B needs the page's state or UT name");
  return { h: w.h.map((l) => l.replace("{State}", state ?? "")), b: w.b };
}
