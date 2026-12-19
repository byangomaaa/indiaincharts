// Per-page byte budget: HTML+CSS < 100,000 bytes and scripts < 50,000 bytes (CLAUDE.md §4).
import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

function* htmlFiles(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* htmlFiles(p);
    else if (p.endsWith(".html")) yield p;
  }
}

const isLocal = (href) => href.startsWith("/") && !href.startsWith("//");

export function pageWeights(distDir) {
  const out = [];
  for (const file of htmlFiles(distDir)) {
    const html = readFileSync(file, "utf8");
    const missing = [];
    const size = (href) => {
      const p = join(distDir, href.split(/[?#]/)[0]);
      if (!existsSync(p)) { missing.push(href); return 0; }
      return statSync(p).size;
    };
    let htmlCss = Buffer.byteLength(html);
    for (const m of html.matchAll(/<link\b[^>]*rel=["']?stylesheet["']?[^>]*>/gi)) {
      const href = /href=["']([^"']+)["']/i.exec(m[0])?.[1];
      if (href && isLocal(href)) htmlCss += size(href);
    }
    let scripts = 0;
    for (const m of html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
      const src = /src=["']([^"']+)["']/i.exec(m[1])?.[1];
      if (src) { if (isLocal(src)) scripts += size(src); }
      else scripts += Buffer.byteLength(m[2]);
    }
    out.push({ page: relative(distDir, file), htmlCss, scripts, missing });
  }
  return out;
}

export function checkBudget(distDir, { htmlCss = 100000, scripts = 50000 } = {}) {
  const problems = [];
  for (const w of pageWeights(distDir)) {
    if (w.htmlCss >= htmlCss) problems.push(`${w.page}: HTML+CSS ${w.htmlCss} bytes (limit under ${htmlCss})`);
    if (w.scripts >= scripts) problems.push(`${w.page}: scripts ${w.scripts} bytes (limit under ${scripts})`);
    for (const m of w.missing) problems.push(`${w.page}: linked file ${m} is missing`);
  }
  return problems;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const dir = process.argv[2];
  for (const w of pageWeights(dir)) console.log(`budget: ${w.page} html+css=${w.htmlCss} scripts=${w.scripts}`);
  const problems = checkBudget(dir);
  for (const p of problems) console.error(`budget: ${p}`);
  if (problems.length) process.exit(1);
}
