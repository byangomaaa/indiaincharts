// Text widths for laying out the share cards (src/lib/poster.ts, src/cards/card.ts): the advance widths of Anek Latin's
// static instances (src/cards/fonts/), in thousandths of an em, for printable ASCII and ₹ ’ – — ×. Read once from the
// TTFs with fontTools (hmtx advance / unitsPerEm); kerning is ignored, so widths are estimates within a few per cent.
const CHARS = Array.from({ length: 95 }, (_, i) => String.fromCharCode(32 + i)).join("") + "₹’–—×";
const ADV: Record<string, number[]> = {
  "400": [210,232,344,590,521,741,628,179,292,292,382,500,188,407,191,416,566,336,470,492,522,521,540,460,556,540,200,199,516,516,516,446,835,580,581,507,592,523,500,590,620,236,412,566,487,746,620,598,560,599,576,521,531,610,570,818,566,548,518,306,416,306,422,453,284,494,537,434,537,500,376,512,533,216,230,494,218,816,533,520,537,537,373,441,396,533,494,748,488,494,452,338,243,338,540,509,196,520,910,480],
  "500": [208,237,358,590,524,758,640,186,298,300,384,502,198,399,201,425,576,342,475,496,532,526,548,467,561,548,209,208,514,516,514,451,845,590,586,510,598,528,504,598,627,244,411,574,490,754,627,607,567,608,582,524,538,617,578,826,574,556,522,309,425,309,428,450,298,501,543,436,543,506,375,518,540,225,238,506,226,824,540,526,543,543,377,446,396,540,500,756,496,501,456,339,247,339,542,511,204,513,903,479],
  "600": [206,249,386,592,533,773,658,200,314,314,391,506,216,387,221,443,594,356,487,505,554,538,566,481,574,566,228,228,514,517,514,457,851,608,600,516,611,538,514,614,642,260,414,590,499,777,642,622,580,623,594,533,550,632,596,845,589,572,532,315,443,315,444,445,323,516,556,442,556,519,380,525,554,242,252,526,242,840,554,537,556,556,388,457,401,554,514,770,515,515,466,344,256,344,548,516,217,503,894,482],
  "700": [204,258,408,593,540,786,674,210,326,326,396,510,231,377,238,458,610,368,496,512,571,548,580,492,584,580,244,243,514,518,514,462,856,623,610,522,622,546,521,628,653,273,416,604,507,796,653,635,591,635,605,540,561,643,610,860,602,586,539,320,458,320,456,442,344,527,566,447,566,530,384,531,566,256,264,544,256,853,566,546,566,566,396,466,406,566,526,782,530,526,475,348,262,348,552,521,228,496,886,484],
  "700c": [141,210,327,449,345,590,496,168,246,246,323,357,186,284,184,295,430,284,336,340,404,372,404,334,400,404,190,190,360,362,360,288,668,414,418,326,434,352,332,413,451,220,275,427,326,587,473,438,413,440,420,345,364,444,420,620,402,396,358,253,295,253,326,304,287,382,414,308,414,384,280,387,418,208,210,400,208,615,418,404,414,414,281,316,282,418,387,587,382,386,328,278,214,278,421,348,198,353,602,342],
};
const FALLBACK = 620;  // a character outside the table: about the widest lowercase advance

export type Weight = 400 | 500 | 600 | 700;

// Width in px of `s` at `size` px. `condensed` uses the 75% width instance (700 only, as the cards use it).
export function textWidth(s: string, size: number, weight: Weight = 400, condensed = false): number {
  const adv = ADV[condensed ? "700c" : String(weight)];
  let w = 0;
  for (const ch of s) {
    const i = CHARS.indexOf(ch);
    w += i < 0 ? FALLBACK : adv[i];
  }
  return (w / 1000) * size;
}

// The largest size up to `size` at which `s` fits in `maxW` px.
export function fitSize(s: string, size: number, maxW: number, weight: Weight = 400, condensed = false): number {
  const w = textWidth(s, size, weight, condensed);
  return w <= maxW ? size : Math.floor((size * maxW) / w);
}

// Words of `s` in lines no wider than `maxW` px. A unit stays on one line: no break after "₹" or "lakh".
export function wrap(s: string, size: number, maxW: number, weight: Weight = 400): string[] {
  const words: string[] = [];
  for (const w of s.split(" ")) {
    const prev = words[words.length - 1];
    if (prev !== undefined && (prev.endsWith("₹") || prev.endsWith("lakh"))) words[words.length - 1] = `${prev} ${w}`;
    else words.push(w);
  }
  const lines: string[] = [];
  let cur = "";
  for (const word of words) {
    const next = cur ? `${cur} ${word}` : word;
    if (cur && textWidth(next, size, weight) > maxW) { lines.push(cur); cur = word; } else cur = next;
  }
  if (cur) lines.push(cur);
  return lines;
}

// wrap's lines, balanced: the narrowest width that still needs no more lines, so the last line is not one word alone.
export function balance(s: string, size: number, maxW: number, weight: Weight = 400): string[] {
  const n = wrap(s, size, maxW, weight).length;
  if (n < 2) return wrap(s, size, maxW, weight);
  let lo = 0, hi = maxW;
  while (hi - lo > 0.5) { const mid = (lo + hi) / 2; if (wrap(s, size, mid, weight).length <= n) hi = mid; else lo = mid; }
  return wrap(s, size, hi, weight);
}
