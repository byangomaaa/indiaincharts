// The calculator's page wiring in public/js/calc.js, run against a small stand-in for the form: a failed index
// fetch shows the page's fixed label in .cerr; Enter (submit) recalculates in place instead of reloading.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const SRC = readFileSync(new URL("../public/js/calc.js", import.meta.url), "utf8");
const LOAD_ERR = "fixed label from the page";
const CPI = { months: Object.fromEntries(
  ["2013", "2014"].flatMap((y, i) => Array.from({ length: 12 }, (_, m) => [`${y}-${String(m + 1).padStart(2, "0")}`, 100 + 10 * i]))) };

function setup(fetchOk: boolean) {
  const el = (o: object = {}) => ({ value: "", textContent: "", hidden: true, dataset: {} as Record<string, string>, ...o });
  const sel = (v: string) => el({ value: v, options: [{ text: v }], selectedIndex: 0 });
  const els: Record<string, ReturnType<typeof el>> = {
    "#c-amount": el({ value: "100" }), "#c-from": sel("2013"), "#c-to": sel("2014"),
    "#c-lead": el(), "#c-when": el(), "#c-result": el({ textContent: "default" }), "#c-rate": el(),
    ".cerr": el({ dataset: { load: LOAD_ERR } }),
  };
  const on: Record<string, (e?: unknown) => void> = {};
  const form = { querySelector: (s: string) => els[s] ?? null, addEventListener: (t: string, fn: () => void) => { on[t] = fn; } };
  let fetches = 0;
  const fetch = () => { fetches++; return Promise.resolve(fetchOk
    ? { ok: true, status: 200, json: () => Promise.resolve(CPI) } : { ok: false, status: 404, json: () => Promise.reject() }); };
  vm.runInNewContext(SRC, {
    document: { getElementById: (id: string) => (id === "calc" ? form : null) },
    fetch, location: { search: "" }, history: { replaceState() {} }, URLSearchParams,
  });
  return { els, on, fetches: () => fetches };
}
const settle = () => new Promise((r) => setTimeout(r, 0));

test("a failed index fetch shows the page's fixed label in .cerr", async () => {
  const { els, on } = setup(false);
  on.input();
  await settle();
  assert.equal(els[".cerr"].textContent, LOAD_ERR);
  assert.equal(els[".cerr"].hidden, false);
});

test("Enter (submit) is stopped and the result is recalculated in place", async () => {
  const { els, on, fetches } = setup(true);
  let stopped = false;
  assert.ok(on.submit, "a submit listener");
  on.submit({ preventDefault() { stopped = true; } });
  await settle();
  assert.ok(stopped);
  assert.equal(fetches(), 1);
  assert.equal(els["#c-result"].textContent, "₹110.00");
  assert.equal(els[".cerr"].hidden, true);
});
