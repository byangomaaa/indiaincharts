// The embed page: reads ?chart=, checks the id against the media manifest ({MEDIA}/embed/index.json: chart id to the
// SVG's path under the media address), fetches that SVG and puts it into #chart with DOM calls only.
// An unknown or missing id shows #missing; a network, manifest or SVG failure shows #failed (its label is on #chart).
(function () {
  var box = document.getElementById("chart");
  var missing = document.getElementById("missing");
  var failed = document.getElementById("failed");
  var media = box.getAttribute("data-media");
  var UNKNOWN = "unknown chart";
  function notFound() { missing.hidden = false; }
  function loadFailed() { failed.textContent = box.getAttribute("data-failed"); failed.hidden = false; }
  var id = new URLSearchParams(location.search).get("chart");
  if (!id) return notFound();
  fetch(media + "/embed/index.json")
    .then(function (r) { if (!r.ok) throw new Error("manifest"); return r.json(); })
    .then(function (m) {
      if (!Object.prototype.hasOwnProperty.call(m, id) || typeof m[id] !== "string") throw new Error(UNKNOWN);
      return fetch(media + "/" + m[id]);
    })
    .then(function (r) { if (!r.ok) throw new Error("svg"); return r.text(); })
    .then(function (text) {
      var doc = new DOMParser().parseFromString(text, "image/svg+xml");
      var svg = doc.documentElement;
      if (!svg || svg.localName !== "svg" || doc.getElementsByTagName("parsererror").length) throw new Error("not an svg");
      svg.querySelectorAll("script,foreignObject").forEach(function (n) { n.remove(); });
      box.appendChild(document.importNode(svg, true));
    })
    .catch(function (e) { if (e && e.message === UNKNOWN) notFound(); else loadFailed(); });
})();
