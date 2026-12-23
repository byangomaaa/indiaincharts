// Restores the reader's theme before the page draws (from the prototype iic.js); share.js keeps the switch.
(function () {
  var root = document.documentElement;
  var h = location.hash.match(/theme=(light|dark)/);  // #theme=dark forces a theme (comparison pages, screenshots)
  if (h) root.setAttribute("data-theme", h[1]);
  else try { var s = localStorage.getItem("iic-theme"); if (s === "light" || s === "dark") root.setAttribute("data-theme", s); } catch (e) {}
})();
