// Restores the reader's theme before the page draws, and drives the masthead's theme switch on every page (from the
// prototype iic.js).
(function () {
  var root = document.documentElement;
  var h = location.hash.match(/theme=(light|dark)/);  // #theme=dark forces a theme (comparison pages, screenshots)
  if (h) root.setAttribute("data-theme", h[1]);
  else try { var s = localStorage.getItem("iic-theme"); if (s === "light" || s === "dark") root.setAttribute("data-theme", s); } catch (e) {}
  document.addEventListener("DOMContentLoaded", function () {
    var tb = document.getElementById("theme-toggle");
    if (!tb) return;
    var eff = function () { var t = root.getAttribute("data-theme"); return t || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"); };
    var label = function () { var next = eff() === "dark" ? "light" : "dark"; tb.setAttribute("aria-label", "Switch to " + next + " theme"); tb.title = "Switch to " + next + " theme"; };
    label();
    tb.addEventListener("click", function () { var n = eff() === "dark" ? "light" : "dark"; root.setAttribute("data-theme", n); label(); try { localStorage.setItem("iic-theme", n); } catch (e) {} });
  });
})();
