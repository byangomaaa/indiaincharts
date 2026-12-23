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
