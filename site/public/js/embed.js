// The embed page: reads ?chart=, checks the id against the media manifest ({MEDIA}/embed/index.json: chart id to the
// SVG's path under the media address), fetches that SVG and puts it into #chart with DOM calls only.
(function () {
  var box = document.getElementById("chart");
  var missing = document.getElementById("missing");
  var media = box.getAttribute("data-media");
  function notFound() { missing.hidden = false; }
  var id = new URLSearchParams(location.search).get("chart");
  if (!id) return notFound();
  fetch(media + "/embed/index.json")
    .then(function (r) { if (!r.ok) throw new Error("manifest"); return r.json(); })
    .then(function (m) {
      if (!Object.prototype.hasOwnProperty.call(m, id) || typeof m[id] !== "string") throw new Error("unknown chart");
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
    .catch(notFound);
})();
