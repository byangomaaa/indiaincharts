// Card layout: on every card (the 35 build-time PNG cards, the brand card, and the page's portrait and landscape
// ShareCard drawings) each label fits its box. Text stays inside the side margins; no two labels overlap; a label that
// starts inside a bar ends inside it, and no other label runs into a bar. Widths are estimated from the fonts' advance
// widths (textwidth.ts), which the first test checks against resvg's own text layout.
import { test } from "node:test";
import assert from "node:assert/strict";
import { Resvg } from "@resvg/resvg-js";
import { loadPage, loadSite, type StateFacts } from "../src/lib/facts.ts";
import { brandSvg, cardSvg, CARD_FONTS } from "../src/cards/card.ts";
import { capSvg, posterSvg } from "../src/lib/poster.ts";
import { textWidth, type Weight } from "../src/lib/textwidth.ts";

const built = process.env.INDICHARTS_ENV
  ? {} : { skip: "INDICHARTS_ENV is not set: no generated facts to read (CI generates them before a build)" };

interface Box { x0: number; x1: number; y0: number; y1: number; txt: string }

const attr = (a: string, k: string) => a.match(new RegExp(`(?:^|\\s)${k}="([^"]*)"`))?.[1];
const unesc = (s: string) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&amp;/g, "&");

function texts(svg: string): Box[] {
  return [...svg.matchAll(/<text ([^>]*)>([\s\S]*?)<\/text>/g)].map(([, a, body]) => {
    const txt = unesc(body.replace(/<[^>]+>/g, ""));
    const size = +attr(a, "font-size")!, x = +attr(a, "x")!, y = +attr(a, "y")!;
    const stretch = attr(a, "font-stretch");
    // the page draws 80% stretch, a little wider than the 75% instance
    const w = textWidth(txt, size, (+(attr(a, "font-weight") ?? 400)) as Weight, !!stretch) * (stretch === "80%" ? 1.07 : 1);
    const anchor = attr(a, "text-anchor") ?? "start";
    const x0 = anchor === "end" ? x - w : anchor === "middle" ? x - w / 2 : x;
    // ink above and below the baseline, as resvg draws Anek Latin: capitals and figures reach 0.68 em; descenders
    // 0.19 em, a comma 0.11 em, other text sits on the baseline
    const down = /[gjpqy()]/.test(txt) ? 0.2 : /[,;]/.test(txt) ? 0.12 : 0.03;
    return { x0, x1: x0 + w, y0: y - 0.7 * size, y1: y + down * size, txt };
  });
}

function bars(svg: string) {
  return [...svg.matchAll(/<rect ([^>]*rx="3"[^>]*)\/>/g)].map(([, a]) => {
    const x = +attr(a, "x")!, y = +attr(a, "y")!;
    return { x0: x, x1: x + +attr(a, "width")!, y0: y, y1: y + +attr(a, "height")! };
  });
}

const hit = (a: { x0: number; x1: number; y0: number; y1: number }, b: typeof a) => a.x0 < b.x1 && b.x0 < a.x1 && a.y0 < b.y1 && b.y0 < a.y1;

function problems(name: string, svg: string): string[] {
  const W = +svg.match(/viewBox="0 0 (\d+) \d+"/)![1], M = W === 1200 ? 64 : 72;
  const out: string[] = [];
  const ts = texts(svg), bs = bars(svg);
  for (const t of ts) if (t.x0 < M - 6.5 || t.x1 > W - M) out.push(`${name}: "${t.txt}" spans ${t.x0.toFixed(0)}–${t.x1.toFixed(0)}, outside ${M}–${W - M}`);
  ts.forEach((a, i) => ts.slice(i + 1).forEach((b) => { if (hit(a, b)) out.push(`${name}: "${a.txt}" overlaps "${b.txt}"`); }));
  for (const t of ts) for (const b of bs) {
    const starts = t.x0 >= b.x0 && t.x0 < b.x1 && t.y0 < b.y1 && b.y0 < t.y1;
    if (starts && t.x1 > b.x1 - 4) out.push(`${name}: "${t.txt}" starts inside its bar but ends at ${t.x1.toFixed(0)}, past ${b.x1}`);
    if (!starts && hit(t, b)) out.push(`${name}: "${t.txt}" runs into a bar`);
  }
  return out;
}

test("the advance-width estimate matches resvg's text layout within 3%", () => {
  for (const [s, size, weight, cond] of [["Andhra Pradesh", 24, 700, false], ["indicharts.com/economy/gsdp/goa/", 28, 600, false],
    ["₹51.01", 196, 700, true], ["Data: 2011-12 to 2025-26. Source: MoSPI.", 20, 400, false]] as [string, number, Weight, boolean][]) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="3000" height="400" font-family="Anek Latin"><text x="0" y="300" font-size="${size}" font-weight="${weight}"${cond ? ' font-stretch="condensed"' : ""}>${s}</text></svg>`;
    const bb = new Resvg(svg, { font: { fontFiles: CARD_FONTS, loadSystemFonts: false, defaultFontFamily: "Anek Latin" } }).getBBox()!;
    const est = textWidth(s, size, weight, cond);
    assert.ok(Math.abs(bb.x + bb.width - est) / est < 0.03, `${s}: resvg ${(bb.x + bb.width).toFixed(1)}, estimate ${est.toFixed(1)}`);
  }
});

test("every build-time card: labels inside the margins, no overlaps, bar labels inside or after their bars", built, () => {
  const site = loadSite();
  const out = site.pages.flatMap((p) => problems(p.page_id, cardSvg(loadPage(p.page_id))));
  out.push(...problems("brand", brandSvg(site)));
  assert.deepEqual(out, []);
});

test("the page's ShareCard (portrait and landscape) fits every state too", built, () => {
  const out = loadSite().pages.filter((p) => p.kind === "state").flatMap((p) => {
    const f = loadPage(p.page_id) as StateFacts;
    return [...problems(`${p.page_id} port`, posterSvg(f, "port")), ...problems(`${p.page_id} land`, posterSvg(f, "land"))];
  });
  assert.deepEqual(out, []);
});

test("a wrapped caption keeps its unit on one line", async () => {
  const { wrap } = await import("../src/lib/textwidth.ts");
  const lines = wrap("Five largest state economies, 2024-25, ₹ lakh crore", 22, 436);
  assert.ok(lines.some((l) => l.includes("₹ lakh crore")), lines.join(" | "));
});

const capLines = (svg: string) => [...svg.matchAll(/<text [^>]*font-size="(\d+)"[^>]*>([^<]*)<\/text>/g)].map((m) => ({ size: +m[1], txt: unesc(m[2]) }));

test("a bar caption stays on one line, down to 20 px, as on the approved card", () => {
  const one = capLines(capSvg("Five largest state economies, 2024-25, ₹ lakh crore", 700, 214, 22, 436));
  assert.equal(one.length, 1);
  assert.equal(one[0].size, 20);
  assert.ok(textWidth(one[0].txt, 20) <= 436);
  assert.deepEqual(capLines(capSvg("Value by year, 2013–2025", 700, 214, 22, 436)), [{ size: 22, txt: "Value by year, 2013–2025" }]);
});

test("a caption too long at 20 px wraps at full size, keeping its unit whole", () => {
  const two = capLines(capSvg("Four largest state economies and Andaman and Nicobar Islands, 2024-25, ₹ lakh crore", 700, 214, 22, 436));
  assert.equal(two.length, 2);
  for (const l of two) { assert.equal(l.size, 22); assert.ok(textWidth(l.txt, 22) <= 436, l.txt); }
  assert.ok(two.some((l) => l.txt.includes("₹ lakh crore")));
});

test("a wrapped caption is balanced: never one word alone on its last line", () => {
  const lines = capLines(capSvg("Lowest income per person, 2024-25, ₹ per person", 700, 214, 22, 400));
  assert.equal(lines.length, 2);
  assert.ok(lines[1].txt.split(" ").length > 1, lines.map((l) => l.txt).join(" | "));
  for (const l of lines) assert.ok(textWidth(l.txt, 22) <= 400, l.txt);
});
