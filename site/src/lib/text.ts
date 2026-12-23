// Places facts strings in HTML. The text is escaped first, then the facts' **bold** markers become <strong>,
// so source text can never inject markup. Used with set:html.
export function esc(s: string): string {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

export function strong(s: string): string {
  return esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
}

// Map outlines with the redundant spaces taken out (budget lever 2): a space before ".5" can go when the number before
// it already has a decimal point, since SVG reads "1.6.1" as 1.6 then .1. The outline itself is unchanged.
export function tidyPath(d: string): string {
  return d.replace(/(\d*\.\d+) (?=\.)/g, "$1");
}

// The embed code readers copy: an iframe of the shared embed page (/embed/?chart=), fixed size; the title is escaped
// for its attribute so the copied snippet stays valid HTML.
export function embedCode(origin: string, chart: string, title: string): string {
  return `<iframe src="${origin}/embed/?chart=${encodeURIComponent(chart)}" width="720" height="420" style="border:0"`
    + ` loading="lazy" title="${esc(title)}"></iframe>`;
}

// Pieces of `s`, with the financial years ("2024-25") and the licence name ("CC BY 4.0") marked `whole`: the page
// sets each in a no-wrap span (.nw) so a narrow column does not break it. The pieces join back to `s`.
const WHOLE = /\b\d{4}-\d{2}\b|CC BY 4\.0/g;
export function keepWhole(s: string): { text: string; whole: boolean }[] {
  const out: { text: string; whole: boolean }[] = [];
  let at = 0;
  for (const m of s.matchAll(WHOLE)) {
    if (m.index > at) out.push({ text: s.slice(at, m.index), whole: false });
    out.push({ text: m[0], whole: true });
    at = m.index + m[0].length;
  }
  if (at < s.length) out.push({ text: s.slice(at), whole: false });
  return out;
}

// The address of page `to` as written on page `from` (both site paths ending in "/"): the relative form ("../goa/")
// where it is shorter than the absolute one, which keeps the state pages inside the byte budget with a link on every
// state name (Task 19). page_checks resolves both forms. The Worker adds the trailing slash to every page address
// (html_handling auto-trailing-slash), so a relative address always resolves from the page's own directory.
export function relHref(from: string, to: string): string {
  const a = from.split("/").slice(1, -1), b = to.split("/").slice(1, -1);
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++;
  const rel = "../".repeat(a.length - i) + b.slice(i).map((x) => x + "/").join("");
  return i < a.length && rel.length < to.length ? rel : to;   // relative only upwards: "../", never "economy/..."
}
