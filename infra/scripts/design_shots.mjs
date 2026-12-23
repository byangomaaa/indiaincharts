// Full-page screenshots of the built site beside the approved prototypes, for the design check (Task 13).
//
//   node infra/scripts/design_shots.mjs site/dist site/prototype/options design-report [site/.facts]
//
// Serves the built site and the prototype folder on two local ports and shoots every page at 390 x 844 and
// 1280 x 800, in light and dark (prefers-color-scheme, a fresh browser context per shot), after fonts and network
// are idle, with animations off. File names in the report folder:
//   built-{page}-{width}-{theme}.png   built page; {page} is "home", "gsdp-{state}" or the last path part
//                                      (built-gsdp-maharashtra-390-light.png, built-richest-state-1280-dark.png)
//   proto-{file}-{width}-{theme}.png   prototype page; {file} is its HTML name without .html (proto-a-atlas-390-light.png)
//   card-{page id}.png                 share card copied from the media build (card-gsdp-maharashtra.png)
//   heights.json                       { shots: {file: full height}, cards: {file: {width, height}},
//                                        pairs: {"{page} vs {file}": {"{width}-{theme}": {built, proto, diff_pct}}} }
// diff_pct is (built - proto) / proto x 100, one decimal. The card names come from {facts}/media.json; the cards
// themselves from {dist}/media/ (finalize.mjs copies them there for staging).
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { readFileSync, writeFileSync, mkdirSync, statSync, copyFileSync } from "node:fs";
import { join, resolve, sep, extname } from "node:path";
import { fileURLToPath } from "node:url";

export const WIDTHS = [
  { width: 390, height: 844 },
  { width: 1280, height: 800 },
];
export const THEMES = ["light", "dark"];
export const PAIRS = [
  { built: "/economy/gsdp/maharashtra/", proto: "a-atlas.html" },
  { built: "/economy/richest-state/", proto: "richest-state.html" },
  { built: "/economy/poorest-state/", proto: "poorest-state.html" },
  { built: "/tools/inflation-calculator/", proto: "inflation-calculator.html" },
];
export const EXTRA = ["/economy/gsdp/assam/", "/"];
export const CARDS = ["gsdp-maharashtra", "richest-state", "poorest-state", "inflation-calculator"];
const DEFAULT_FACTS = fileURLToPath(new URL("../../site/.facts/", import.meta.url));

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".woff2": "font/woff2",
  ".json": "application/json",
  ".csv": "text/csv; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml",
};
export const contentType = (file) => TYPES[extname(file).toLowerCase()] ?? "application/octet-stream";

const isFile = (p) => statSync(p, { throwIfNoEntry: false })?.isFile() ?? false;
const isDir = (p) => statSync(p, { throwIfNoEntry: false })?.isDirectory() ?? false;

// The file a URL path names under root: a directory serves its index.html. Null when there is none, or when the
// decoded path would leave root.
export function resolveFile(root, urlPath) {
  let path;
  try {
    path = decodeURIComponent(urlPath.split(/[?#]/)[0]);
  } catch {
    return null;
  }
  const base = resolve(root);
  const full = resolve(base, "." + path);
  if (full !== base && !full.startsWith(base + sep)) return null;
  if (isDir(full)) return isFile(join(full, "index.html")) ? join(full, "index.html") : null;
  return isFile(full) ? full : null;
}

export const shotName = (side, name, width, theme) => `${side}-${name}-${width}-${theme}.png`;
// "/" -> "home"; "/economy/gsdp/{state}/" -> "gsdp-{state}"; else the last path part.
export function builtName(path) {
  const parts = path.split("/").filter(Boolean);
  if (parts.length === 0) return "home";
  if (parts[0] === "economy" && parts[1] === "gsdp") return `gsdp-${parts[2]}`;
  return parts.at(-1);
}
const protoName = (file) => file.replace(/\.html$/, "");

// Every page shot: side ("built" | "proto"), URL path on that side's server, file name, viewport, theme.
export function plan() {
  const pages = [
    ...PAIRS.flatMap((p) => [
      { side: "built", path: p.built, name: builtName(p.built) },
      { side: "proto", path: "/" + p.proto, name: protoName(p.proto) },
    ]),
    ...EXTRA.map((path) => ({ side: "built", path, name: builtName(path) })),
  ];
  return pages.flatMap((p) =>
    WIDTHS.flatMap((v) =>
      THEMES.map((theme) => ({ side: p.side, path: p.path, file: shotName(p.side, p.name, v.width, theme), width: v.width, height: v.height, theme })),
    ),
  );
}

// Built vs prototype height per pair and per {width}-{theme}; heights maps shot file names to full heights.
export function pairDiffs(heights) {
  const out = {};
  for (const p of PAIRS) {
    const b = builtName(p.built), q = protoName(p.proto), row = {};
    for (const v of WIDTHS)
      for (const theme of THEMES) {
        const built = heights[shotName("built", b, v.width, theme)], proto = heights[shotName("proto", q, v.width, theme)];
        row[`${v.width}-${theme}`] = { built, proto, diff_pct: Math.round(((built - proto) / proto) * 1000) / 10 };
      }
    out[`${b} vs ${q}`] = row;
  }
  return out;
}

// Width and height from a PNG's IHDR chunk.
export function pngSize(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error("not a PNG");
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function serve(root) {
  const server = createServer((req, res) => {
    const file = resolveFile(root, req.url ?? "/");
    if (!file) {
      res.writeHead(404, { "content-type": "text/plain" }).end("not found");
      return;
    }
    res.writeHead(200, { "content-type": contentType(file) }).end(readFileSync(file));
  });
  return new Promise((ok, fail) => {
    server.once("error", fail);
    server.listen(0, "127.0.0.1", () => ok({ server, origin: `http://127.0.0.1:${server.address().port}` }));
  });
}

async function shoot(browser, url, shot, outPath) {
  const context = await browser.newContext({
    viewport: { width: shot.width, height: shot.height },
    deviceScaleFactor: 1,
    colorScheme: shot.theme,
    reducedMotion: "reduce",
  });
  const problems = [];
  try {
    const page = await context.newPage();
    page.on("pageerror", (e) => problems.push(`page error: ${e.message}`));
    page.on("requestfailed", (r) => problems.push(`request failed: ${r.url()}`));
    page.on("response", (r) => { if (r.status() >= 400) problems.push(`${r.status()}: ${r.url()}`); });
    await page.goto(url, { waitUntil: "networkidle" });
    // Scroll through once so lazy images load, then back to the top.
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight) {
        scrollTo(0, y);
        await new Promise((r) => setTimeout(r, 50));
      }
      scrollTo(0, 0);
    });
    await page.waitForLoadState("networkidle");
    await page.evaluate(() => document.fonts.ready);
    const png = await page.screenshot({ path: outPath, fullPage: true, animations: "disabled" });
    return { height: pngSize(png).height, problems };
  } finally {
    await context.close();
  }
}

export async function run(distDir, protoDir, outDir, factsDir = DEFAULT_FACTS) {
  const { chromium } = createRequire(new URL("../../site/package.json", import.meta.url))("playwright");
  mkdirSync(outDir, { recursive: true });
  const media = JSON.parse(readFileSync(join(factsDir, "media.json"), "utf8"));
  const cards = {};
  for (const id of CARDS) {
    const rel = media[id]?.card;
    if (!rel) throw new Error(`no card for ${id} in ${join(factsDir, "media.json")}`);
    const src = join(distDir, "media", rel);
    if (!isFile(src)) throw new Error(`card ${src} not found (build staging and run finalize.mjs first)`);
    const file = `card-${id}.png`;
    copyFileSync(src, join(outDir, file));
    cards[file] = pngSize(readFileSync(src));
  }
  const servers = [];
  let browser;
  const shots = {};
  try {
    const built = await serve(distDir);
    servers.push(built.server);
    const proto = await serve(protoDir);
    servers.push(proto.server);
    browser = await chromium.launch();
    for (const shot of plan()) {
      const origin = shot.side === "built" ? built.origin : proto.origin;
      const { height, problems } = await shoot(browser, origin + shot.path, shot, join(outDir, shot.file));
      shots[shot.file] = height;
      for (const p of problems) console.warn(`${shot.file}: ${p}`);
    }
  } finally {
    if (browser) await browser.close();
    for (const s of servers) s.close();
  }
  const report = { shots, cards, pairs: pairDiffs(shots) };
  writeFileSync(join(outDir, "heights.json"), JSON.stringify(report, null, 1) + "\n");
  return report;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const [distDir, protoDir, outDir, factsDir] = process.argv.slice(2);
  if (!distDir || !protoDir || !outDir) {
    console.error("usage: node infra/scripts/design_shots.mjs <site dist> <prototype folder> <report folder> [facts folder]");
    process.exit(2);
  }
  const report = await run(distDir, protoDir, outDir, factsDir);
  console.log(`design_shots: ${Object.keys(report.shots).length} page shots and ${Object.keys(report.cards).length} cards in ${outDir}`);
}
