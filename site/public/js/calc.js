(function (root) {
  "use strict";
  function fromMonths(m) {
    var keys = Object.keys(m).sort(), years = {}, out = { months: {}, years: {} };
    keys.forEach(function (k) { out.months[k] = m[k]; (years[k.slice(0, 4)] = years[k.slice(0, 4)] || []).push(m[k]); });
    Object.keys(years).forEach(function (y) { if (years[y].length === 12) out.years[y] = years[y].reduce(function (a, b) { return a + b; }, 0) / 12; });
    out.first = keys[0]; out.latest = keys[keys.length - 1];
    return out;
  }
  function range(s) { return "Choose a year from " + s.first.slice(0, 4) + " to " + s.latest.slice(0, 4) + "."; }
  function indexAt(s, w) {
    var v = w.length === 7 ? s.months[w] : s.years[w];
    if (typeof v !== "number") throw new Error(range(s));
    return v;
  }
  function t(w) { return +w.slice(0, 4) + (w.length === 7 ? (+w.slice(5, 7) - 0.5) / 12 : 0.5); }
  function round(x, d) { // matches Python round(): exact value, ties to even
    var a = Math.abs(x), r;
    if (a >= 1e21) r = a;
    else {
      var s = a.toFixed(100), i = s.indexOf("."), tail = s.slice(i + 1 + d);
      if (/^50*$/.test(tail)) {
        var base = s.slice(0, d > 0 ? i + 1 + d : i);
        r = /[02468]$/.test(base) ? +base : +a.toFixed(d);
      } else r = +a.toFixed(d);
    }
    return x < 0 && r !== 0 ? -r : r; // sign applied once; zero is never negative
  }
  function convert(s, amount, frm, to) {
    if (typeof amount !== "number" || !(amount > 0) || amount > MAX) throw new Error("Enter an amount above zero.");
    var i0 = indexAt(s, frm), i1 = indexAt(s, to), span = t(to) - t(frm);
    if (span === 0) throw new Error("Choose two different dates.");
    var years = Math.abs(span), ratio = i1 / i0, chrono = span > 0 ? i1 / i0 : i0 / i1;  // later over earlier: positive when prices rose, either direction
    return { value: round(amount * ratio, 2), ratio: ratio, annual_rate: years >= 1 ? round((Math.pow(chrono, 1 / years) - 1) * 100, 1) : null, years: years, reverse: span < 0 };
  }
  var MAX = 1e15;
  function parseAmount(txt) {
    var c = String(txt).replace(/[\s,₹]/g, "");
    var n = /^\d+(\.\d+)?$/.test(c) ? parseFloat(c) : NaN;
    return n <= MAX ? n : NaN;  // too large (or Infinity) is invalid, as for any other bad amount
  }
  function readParams(q) {
    var p = new URLSearchParams(q), out = {}, a = parseAmount(p.get("amount") || ""), f = p.get("from") || "", t = p.get("to") || "";
    if (a > 0) out.amount = a;
    if (/^\d{4}(-\d{2})?$/.test(f)) out.from = f;
    if (/^\d{4}(-\d{2})?$/.test(t)) out.to = t;
    return out;
  }
  var api = { fromMonths: fromMonths, convert: convert, parseAmount: parseAmount, readParams: readParams, _round: round };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.IICCalc = api;
  if (typeof document === "undefined" || !document.getElementById("calc")) return;
  // ---- page wiring (form: #c-amount, #c-from, #c-to, #c-swap, #c-result, #c-rate, .cerr) ----
  // The index data is fetched on first input (or at once when the address carries inputs); until then the HTML default stands.
  var s = null, loading = null, f = document.getElementById("calc");
  function load() {
    return loading || (loading = fetch("/tools/inflation-calculator/cpi.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) { s = fromMonths(d.months); }, function (e) { loading = null; throw e; }));
  }
  function go() { load().then(run, failed); }
  function failed() { var err = f.querySelector(".cerr"); err.textContent = err.dataset.load; err.hidden = false; }  // fixed text from the page
  function run() {
    var amt = parseAmount(f.querySelector("#c-amount").value), frm = f.querySelector("#c-from").value, to = f.querySelector("#c-to").value;
    var err = f.querySelector(".cerr");
    try {
      if (Number.isNaN(amt)) throw new Error("Enter an amount above zero.");
      var r = convert(s, amt, frm, to);
      var lab = function (id) { var o = f.querySelector(id); return o.options[o.selectedIndex].text; };
      var lead = f.querySelector("#c-lead"), when = f.querySelector("#c-when");
      if (lead) lead.textContent = "₹" + amt.toLocaleString("en-IN", { maximumFractionDigits: 2 }) + " in " + lab("#c-from") + " =";
      if (when) when.textContent = "in " + lab("#c-to");
      f.querySelector("#c-result").textContent = "₹" + r.value.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      f.querySelector("#c-rate").textContent = r.annual_rate === null ? "" : "Average inflation " + r.annual_rate.toFixed(1) + "% a year";
      err.textContent = ""; err.hidden = true;
      history.replaceState(null, "", "?amount=" + amt + "&from=" + frm + "&to=" + to);
    } catch (e) {
      ["#c-lead", "#c-when", "#c-result", "#c-rate"].forEach(function (id) { var n = f.querySelector(id); if (n) n.textContent = ""; });
      err.textContent = e.message; err.hidden = false;
    }
  }
  var p = readParams(location.search);
  if (p.amount) f.querySelector("#c-amount").value = p.amount;
  if (p.from && f.querySelector('#c-from option[value="' + p.from + '"]')) f.querySelector("#c-from").value = p.from;
  if (p.to && f.querySelector('#c-to option[value="' + p.to + '"]')) f.querySelector("#c-to").value = p.to;
  f.addEventListener("input", go);
  f.addEventListener("submit", function (e) { e.preventDefault(); go(); });  // Enter: in place; GET stays the no-script path
  var sw = f.querySelector("#c-swap");
  if (sw) sw.addEventListener("click", function () {
    var a = f.querySelector("#c-from"), b = f.querySelector("#c-to"), v = a.value;
    a.value = b.value; b.value = v; go();
  });
  if (p.amount || p.from || p.to) go();
})(typeof window !== "undefined" ? window : globalThis);
