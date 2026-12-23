// Sortable table headers (from the prototype iic.js): click or Enter/Space sorts; gaps (a dash) stay last.
(function () {
  var table = document.getElementById("data-table");
  if (table) table.querySelectorAll("thead th").forEach(function (th) {
    var col = th.cellIndex;
    var sort = function () {
      var dir = th.getAttribute("aria-sort") === "descending" ? "ascending" : "descending";
      table.querySelectorAll("thead th").forEach(function (h) { h.removeAttribute("aria-sort"); });
      th.setAttribute("aria-sort", dir);
      var rows = Array.prototype.slice.call(table.tBodies[0].rows);
      var key = function (tr) { var t = tr.cells[col].textContent.replace(/[,%₹+]/g, "").replace("−", "-"); var n = parseFloat(t); return isNaN(n) ? t : n; };
      var gap = function (tr) { return tr.cells[col].textContent.trim().charAt(0) === "\u2014"; };  // a dash: no figure
      rows.sort(function (a, b) { if (gap(a) || gap(b)) return gap(a) - gap(b);  // gaps last, in both directions
        var x = key(a), y = key(b); return (x > y ? 1 : x < y ? -1 : 0) * (dir === "ascending" ? 1 : -1); });
      rows.forEach(function (r) { table.tBodies[0].appendChild(r); });
    };
    th.addEventListener("click", sort);
    th.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); sort(); } });
  });
})();
