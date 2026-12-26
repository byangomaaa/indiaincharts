// A small static file server for the local browser scripts (design_shots.mjs, browser_checks.mjs): directory URLs
// serve their index.html, paths that would leave the root get 404, and an optional function adds headers per path.
// Text files (html, css, js, svg, json) are compressed as Cloudflare serves them: br, else gzip, by accept-encoding.
import { createServer } from "node:http";
import { readFileSync, statSync } from "node:fs";
import { join, resolve, sep, extname } from "node:path";
import { brotliCompressSync, gzipSync, constants } from "node:zlib";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".webp": "image/webp",
  ".woff2": "font/woff2",
  ".json": "application/json",
  ".csv": "text/csv; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".xml": "application/xml",
};
const COMPRESS = new Set([".html", ".css", ".js", ".mjs", ".svg", ".json"]);

// The encoding to send for an accept-encoding header: "br", then "gzip", else null. A coding with q=0 is refused.
export function pickEncoding(accept = "") {
  const ok = new Set(accept.split(",").map((x) => x.trim().split(";")).filter(([, q]) => !/^\s*q=0(\.0*)?\s*$/.test(q ?? ""))
    .map(([c]) => c.trim().toLowerCase()));
  return ["br", "gzip"].find((c) => ok.has(c)) ?? null;
}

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

// Serves root on 127.0.0.1:port (0 = any free port). headers(path) gives extra response headers for a URL path
// (query removed). Resolves to {server, origin}; rejects with a clear message when the port is taken.
export function serve(root, { port = 0, headers = () => ({}) } = {}) {
  const server = createServer((req, res) => {
    const url = req.url ?? "/";
    const file = resolveFile(root, url);
    if (!file) {
      res.writeHead(404, { "content-type": "text/plain" }).end("not found");
      return;
    }
    const head = { ...headers(url.split(/[?#]/)[0]), "content-type": contentType(file) };
    let body = readFileSync(file);
    if (COMPRESS.has(extname(file).toLowerCase())) {
      head.vary = "accept-encoding";
      const enc = pickEncoding(req.headers["accept-encoding"]);
      if (enc === "br") body = brotliCompressSync(body, { params: { [constants.BROTLI_PARAM_QUALITY]: 5 } });
      else if (enc === "gzip") body = gzipSync(body);
      if (enc) head["content-encoding"] = enc;
    }
    res.writeHead(200, head).end(body);
  });
  return new Promise((ok, fail) => {
    server.once("error", (e) =>
      fail(e.code === "EADDRINUSE" ? new Error(`port ${port} is busy: stop whatever is serving on it and run again`) : e));
    server.listen(port, "127.0.0.1", () => ok({ server, origin: `http://127.0.0.1:${server.address().port}` }));
  });
}
