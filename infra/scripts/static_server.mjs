// A small static file server for the local browser scripts (design_shots.mjs, browser_checks.mjs): directory URLs
// serve their index.html, paths that would leave the root get 404, and an optional function adds headers per path.
import { createServer } from "node:http";
import { readFileSync, statSync } from "node:fs";
import { join, resolve, sep, extname } from "node:path";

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
    res.writeHead(200, { ...headers(url.split(/[?#]/)[0]), "content-type": contentType(file) }).end(readFileSync(file));
  });
  return new Promise((ok, fail) => {
    server.once("error", (e) =>
      fail(e.code === "EADDRINUSE" ? new Error(`port ${port} is busy: stop whatever is serving on it and run again`) : e));
    server.listen(port, "127.0.0.1", () => ok({ server, origin: `http://127.0.0.1:${server.address().port}` }));
  });
}
