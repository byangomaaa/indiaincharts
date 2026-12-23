// Minimal CSV reader for the pipeline's own tables (RFC 4180 quoting, \n line ends).
import { existsSync, readFileSync } from "node:fs";

export type Row = Record<string, string>;

export function parseCsv(text: string): Row[] {
  const records: string[][] = [];
  let field = "", rec: string[] = [], quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = false;
      else field += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ",") { rec.push(field); field = ""; }
    else if (ch === "\n") { rec.push(field); records.push(rec); rec = []; field = ""; }
    else if (ch !== "\r") field += ch;
  }
  if (field || rec.length) { rec.push(field); records.push(rec); }
  const [head, ...rows] = records;
  if (!head) return [];
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
}

export function readTable(path: string): Row[] {
  return existsSync(path) ? parseCsv(readFileSync(path, "utf8")) : [];
}

// RFC 4180 text from a header and rows: a field is quoted only when it holds a comma, quote or line end; \n line ends.
export function toCsv(header: string[], rows: string[][]): string {
  const field = (v: string) => (/[",\n\r]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v);
  return [header, ...rows].map((r) => r.map(field).join(",")).join("\n") + "\n";
}
