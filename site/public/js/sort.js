// Sortable table headers (from the prototype iic.js): click or Enter/Space sorts; gaps (a dash) stay last.
// A table with a show-all button (.tmore, ranking pages, more than 12 rows) lists its first 10 rows in the current
// order (class "clip", CSS) until the button is pressed; the button's labels come from the page. A sort while
// expanded keeps every row; collapsing brings the button back into view.
(function () {
  var table = document.getElementById("data-table");
  var more = document.querySelector('.tmore[aria-controls="data-table"]');
  if (table && more && table.tBodies[0].rows.length > 12) {
    var label = more.textContent;
    var set = function (open) {
      table.classList.toggle("clip", !open);
      more.setAttribute("aria-expanded", open ? "true" : "false");
      more.textContent = open ? more.getAttribute("data-less") : label;
    };
    set(false);
    more.hidden = false;
    more.addEventListener("click", function () {
      var open = more.getAttribute("aria-expanded") !== "true";
      set(open);
      if (!open) more.scrollIntoView({ block: "nearest" });
    });
  }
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
