
(function () {
  var root = document.documentElement;
  document.querySelectorAll(".chartbox").forEach(function (box) {
    var svg = box.querySelector("svg.line"), tip = box.querySelector(".tip");
    if (!svg || !tip) return;
    var u = svg.dataset.u || "", W = +svg.dataset.w, xh = svg.querySelector(".xhair"), hc = svg.querySelector(".hcur"), hk = svg.querySelector(".hcon");
    var show = function (r) {
      var v = r.dataset.v.split("|");  // year, current prices, 2011-12 prices, growth, heights of the two points (trend.ts)
      var s = svg.getBoundingClientRect().width / W, cx = +r.getAttribute("x") + r.getAttribute("width") / 2;  // the bar's centre
      xh.setAttribute("x1", cx); xh.setAttribute("x2", cx);
      hc.setAttribute("cx", cx); hc.setAttribute("cy", v[4]);
      hk.setAttribute("cx", cx); hk.setAttribute("cy", v[5]);
      [xh, hc, hk].forEach(function (n) { n.setAttribute("visibility", "visible"); });
      tip.innerHTML = "<strong>" + v[0] + "</strong><br>Current prices: ₹" + v[1] + u + "<br>2011-12 prices: ₹" + v[2] + u + "<br>Real growth: " + v[3];
      tip.style.left = Math.min(Math.max(cx * s, 96), box.clientWidth - 96) + "px";
      tip.style.top = (v[4] * s) + "px"; tip.hidden = false;
    };
    svg.querySelectorAll(".hit").forEach(function (r) { r.addEventListener("mouseenter", function () { show(r); }); r.addEventListener("touchstart", function () { show(r); }, { passive: true }); });
    svg.addEventListener("mouseleave", function () { tip.hidden = true; [xh, hc, hk].forEach(function (n) { n.setAttribute("visibility", "hidden"); }); });
  });
  var toast = function (msg, ms) {
    var t = document.getElementById("toast");
    if (!t) { t = document.createElement("div"); t.id = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add("on"); clearTimeout(t._h);
    t._h = setTimeout(function () { t.classList.remove("on"); }, ms || Math.min(8000, 2000 + msg.length * 55));
  };
  // ---------- share strip under every picture ----------
  // Hybrid plan (2026-12-17): the 1200 x 675 card is made at build time for link previews; every other image is
  // drawn here, on demand, from the page's own SVG and table, with the page address on it.
  var phone = matchMedia("(pointer: coarse)").matches, canFiles = false;
  try { canFiles = !!(navigator.canShare && navigator.canShare({ files: [new File(["x"], "t.png", { type: "image/png" })] })); } catch (e) {}
  var SIZES = { "1080x1350": [1080, 1350], "1200x675": [1200, 675], "1080x1920": [1080, 1920] };
  var made = {}, blobs = {}, fontCss = null;
  var SD = document.getElementById("share-data"), CSVURL = SD ? SD.dataset.csvUrl : "", MEDIA = SD ? SD.dataset.media : "";  // page data: CSV address, media base
  // the page's CSV is fetched once, when a menu opens or a CSV control is used; csvText holds it once it has arrived,
  // so "Copy CSV" can copy at once, inside the click
  var csvText = "", csvReq = null;
  var getCsv = function () {
    if (!csvReq) csvReq = fetch(CSVURL).then(function (r) { if (!r.ok) throw 0; return r.text(); })
      .then(function (t) { return (csvText = t); }, function (e) { csvReq = null; throw e; });
    return csvReq;
  };
  var withCsv = function (fn) { if (csvText) fn(csvText); else getCsv().then(fn, function () { toast("Couldn’t load the CSV. Check the connection and try again.", 6000); }); };
  var canon = (document.querySelector('link[rel="canonical"]') || location).href.split("#")[0];
  var addr = canon.replace(/^https?:\/\//, "");
  var linkOf = function (sb) { return sb.dataset.link || canon + "#" + sb.dataset.fig; };
  // a picture whose text depends on the checked measure switch (ranking pages) has data-title-g, data-sub-p ...; others use data-title
  var cacheKey = function (sb, size) { var c = document.querySelector("input[name=m]:checked"); return sb.dataset.fig + "|" + size + "|" + (c ? c.id : ""); };  // a finished picture depends on the checked measure
  var ds = function (sb, k) { var c = document.querySelector("input[name=m]:checked"); return (c && sb.dataset[k + c.id.slice(2).toUpperCase()]) || sb.dataset[k]; };
  var copy = function (text, ok) {  // confirm only when the copy really happened
    var fail = function () { toast("Couldn’t copy. Select and copy this instead: " + text, 9000); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(function () { toast(ok); }, fail);
    else { var ta = document.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta); ta.select();
      var done = false; try { done = document.execCommand("copy"); } catch (e) {} ta.remove(); if (done) toast(ok); else fail(); }
  };
  var withLight = function (fn) {  // images are always drawn in the light palette, whatever theme the reader uses
    var r = root.getAttribute("data-theme"); root.setAttribute("data-theme", "light");
    try { return fn(); } finally { if (r === null) root.removeAttribute("data-theme"); else root.setAttribute("data-theme", r); }
  };
  var pal = function () { return withLight(function () { var cs = getComputedStyle(root), g = function (v) { return cs.getPropertyValue(v).trim(); };
    return { bg: g("--bg"), ink: g("--ink"), ink2: g("--ink2"), muted: g("--muted"), line: g("--line"), nd: g("--nd") }; }); };
  var FF = getComputedStyle(document.body).fontFamily;
  var font = function (ctx, w, px, cond) { ctx.font = w + " " + Math.round(px) + "px " + FF; if ("fontStretch" in ctx) ctx.fontStretch = cond ? "condensed" : "normal"; };
  var wrap = function (ctx, txt, maxW, balance) {  // a non-breaking space (U+00A0) keeps words together; balance: never leave one word alone on the last line
    var out = [], line = "";
    txt.split(" ").forEach(function (w) { var t = line ? line + " " + w : w; if (ctx.measureText(t).width > maxW && line) { out.push(line); line = w; } else line = t; });
    if (line) out.push(line);
    var n = out.length;
    if (balance && n > 1 && out[n - 1].indexOf(" ") < 0) {
      var prev = out[n - 2].split(" ");
      if (prev.length > 2 && ctx.measureText(prev[prev.length - 1] + " " + out[n - 1]).width <= maxW) { out[n - 1] = prev.pop() + " " + out[n - 1]; out[n - 2] = prev.join(" "); }
    }
    return out;
  };
  var fontFaces = function () {  // the page's own font files, embedded so text inside the pictures keeps the typeface
    if (fontCss) return fontCss;
    var srcs = [];
    [].forEach.call(document.styleSheets, function (s) { try { [].forEach.call(s.cssRules, function (r) {
      if (r.type === 5) { var m = r.cssText.match(/url\(["']?([^"')]+)["']?\)/); if (m) srcs.push([r.cssText, new URL(m[1], s.href || location.href).href, m[0]]); }
    }); } catch (e) {} });
    if (!srcs.length || !window.fetch) return (fontCss = Promise.resolve(""));
    return (fontCss = Promise.all(srcs.map(function (f) {
      return fetch(f[1]).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) {
        return new Promise(function (ok) { var fr = new FileReader(); fr.onload = function () { ok(f[0].replace(f[2], "url(" + fr.result + ")")); }; fr.readAsDataURL(b); });
      });
    })).then(function (rules) { return rules.join("\n"); }).catch(function () { return ""; }));
  };
  if ("requestIdleCallback" in window) requestIdleCallback(function () { fontFaces(); }, { timeout: 4000 });  // ready before the first tap
  var PROPS = ["fill", "stroke", "stroke-width", "paint-order", "stroke-dasharray", "stroke-linejoin", "stroke-linecap", "opacity", "font-family",
               "font-size", "font-weight", "font-stretch", "font-variant-numeric", "text-anchor", "visibility"];
  var svgXml = function (svg, w, h, css) {  // copy a chart with its computed (light) styles written in, so it draws on its own
    return withLight(function () {
      var c = svg.cloneNode(true), a = svg.querySelectorAll("*"), b = c.querySelectorAll("*");
      var put = function (s, d) { var cs = getComputedStyle(s), v = ""; PROPS.forEach(function (p) { var x = cs.getPropertyValue(p); if (x) v += p + ":" + x + ";"; }); d.style.cssText = v; };
      put(svg, c);
      for (var i = 0; i < a.length; i++) if (!(a[i].closest("defs") && !a[i].closest("pattern"))) put(a[i], b[i]);
      c.querySelectorAll(".hit,.xhair,.hcur,.hcon,.wm,.hov,title,desc").forEach(function (n) { n.remove(); });
      var rk = svg.closest(".rk"), on = rk && rk.querySelector("input[name=m]:checked"), lv = (svg.getAttribute("data-lf") || "").split(",").map(Number);
      if (on) c.querySelectorAll("[data-m]").forEach(function (g) { if (g.getAttribute("data-m") !== on.id.slice(2)) g.remove(); });  // other measures: figures, leader rings
      c.querySelectorAll("use").forEach(function (u) {  // a <use> becomes its own path: the inline styles written on the shape it names would win
        var src = c.querySelector(u.getAttribute("href")), p = document.createElementNS("http://www.w3.org/2000/svg", "path");
        if (!src || !src.getAttribute("d")) return;
        p.setAttribute("d", src.getAttribute("d")); p.setAttribute("fill-rule", "evenodd"); p.style.cssText = u.style.cssText; u.parentNode.replaceChild(p, u);
      });
      if (lv.length === 3) {  // figures: the selected measure only, about 11 px in the picture (never below the smallest size, where every label fits)
        var f = Math.max(lv[2], Math.min(lv[0], 11 * svg.viewBox.baseVal.width / w));
        c.querySelectorAll("g.lb").forEach(function (g) {
          var i = g.classList.contains("x3") ? 2 : g.classList.contains("x2") ? 1 : 0;
          if (lv[i] < f) { g.remove(); return; }
          [].forEach.call(g.children, function (t) { t.style.fontSize = f + "px"; t.setAttribute("dy", (f * 0.34).toFixed(1)); });
        });
      }
      if (css) { var st = document.createElementNS("http://www.w3.org/2000/svg", "style"); st.textContent = css; c.insertBefore(st, c.firstChild); }
      c.setAttribute("xmlns", "http://www.w3.org/2000/svg"); c.setAttribute("width", w); c.setAttribute("height", h); c.removeAttribute("class");
      return new XMLSerializer().serializeToString(c);
    });
  };
  var loadImg = function (xml) {
    return new Promise(function (ok, no) {
      var i = new Image(), u = URL.createObjectURL(new Blob([xml], { type: "image/svg+xml" }));
      i.onload = function () { setTimeout(function () { ok(i); URL.revokeObjectURL(u); }, 60); }; i.onerror = no; i.src = u;
    });
  };
  var drawSvg = function (ctx, svg, box, css, center) {
    var vb = svg.viewBox.baseVal, ar = vb.width / vb.height, w = box.w, h = w / ar;
    if (h > box.h) { h = box.h; w = h * ar; }
    var x = box.x + (box.w - w) / 2, y = center ? box.y + (box.h - h) / 2 : box.y;
    return loadImg(svgXml(svg, w, h, css)).then(function (img) { ctx.drawImage(img, x, y, w, h); });
  };
  var pick = function (shot, box) {  // phone (.m) or desktop (.d) version of a chart, whichever suits the image's shape
    var best = null, d = 1e9;
    shot.querySelectorAll("svg.chart,svg.indiamap,svg.tilemap").forEach(function (s) {
      var vb = s.viewBox.baseVal, k = Math.abs(Math.log((vb.width / vb.height) / (box.w / box.h)));
      if (k < d) { d = k; best = s; }
    });
    return best;
  };
  var visible = function (el) { return el.offsetParent !== null && !el.closest("[hidden]"); };  // not hidden, not display:none (a hidden bar list or table is never drawn)
  var inShot = function (shot, sel) { return [].filter.call(shot.querySelectorAll(sel), visible)[0] || null; };
  var drawTable = function (ctx, P, box, u, shot) {
    var t = inShot(shot, "table"), heads = [].map.call(t.tHead.rows[0].cells, function (c) { return c.textContent; }), asis = t.hasAttribute("data-asis");
    var rows = [].map.call(t.tBodies[0].rows, function (r) { return [].map.call(r.cells, function (c) { return c.textContent; }); });
    var all = heads.length, keep = +t.getAttribute("data-pic") || all;  // a table wider than a picture: its first columns only
    heads = heads.slice(0, keep); rows = rows.map(function (r) { return r.slice(0, keep); });
    if (!asis) rows.sort(function (a, b) { return a[0] < b[0] ? 1 : -1; });  // year tables: latest year first
    var fs = Math.max(18, Math.min(34 * u, box.h / (rows.length * 1.9 + 4.2))), hh = fs * (asis ? 3.7 : 2.6), room = box.h - hh - fs * 1.6;
    var rh = Math.min(fs * 2.6, Math.max(fs * 1.75, room / rows.length)), n = Math.min(rows.length, Math.floor(room / rh));
    var cw0 = box.w * (asis ? 0.29 : 0.17), cw = (box.w - cw0) / (heads.length - 1);
    var W = heads.map(function (h, j) { return j ? cw : cw0; });
    var need = heads.map(function (h, j) { font(ctx, j ? 400 : 600, fs); return Math.max.apply(null, rows.slice(0, n).map(function (r) { return ctx.measureText(r[j]).width; })); });
    if (need[0] + need[1] + fs * 0.6 + 4 > cw0 + cw) {  // a first column too long for its place: every column by its content, a gap of one letter height between
      var sum = need.reduce(function (a, b) { return a + b; }, 4), fit = Math.min(1, box.w / (sum + fs * (heads.length - 1)));
      fs *= fit; var gap = (box.w - sum * fit) / (heads.length - 1);
      W = need.map(function (w, j) { return w * fit + (j ? gap : 4 * fit); });
    }
    var xr = function (j) { return j === 0 ? box.x : box.x + W.slice(0, j + 1).reduce(function (a, b) { return a + b; }) - 4; };
    font(ctx, 600, fs * 0.86); ctx.fillStyle = P.muted;
    heads.forEach(function (h, j) { ctx.textAlign = j ? "right" : "left"; wrap(ctx, h, W[j] - 10).slice(0, asis ? 3 : 2).forEach(function (l, k) { ctx.fillText(l, xr(j), box.y + fs + k * fs); }); });
    ctx.fillStyle = P.ink; ctx.fillRect(box.x, box.y + hh, box.w, 2);
    rows.slice(0, n).forEach(function (r, i) {
      var y = box.y + hh + rh * (i + 1) - rh * 0.32;
      r.forEach(function (v, j) { font(ctx, j ? 400 : 600, fs); ctx.fillStyle = P.ink; ctx.textAlign = j ? "right" : "left"; ctx.fillText(v, xr(j), y); });
      ctx.fillStyle = P.line; ctx.fillRect(box.x, box.y + hh + rh * (i + 1), box.w, 1);
    });
    ctx.textAlign = "left";
    if (n < rows.length || keep < all) { font(ctx, 400, fs * 0.8); ctx.fillStyle = P.muted; ctx.fillText(keep < all ? (n < rows.length ? "First " + n + " of " + rows.length + " states and UTs. " : "") + "Every state and year at the address above." : asis ? "First " + n + " of " + rows.length + " states and UTs. Every one at the address above." : "Latest " + n + " of " + rows.length + " years. Every year at the address above.", box.x, box.y + hh + rh * n + fs * 1.4); }
  };
  var drawBars = function (ctx, P, box, u, shot) {
    var list = inShot(shot, ".hbars"), gap = list.querySelector(".gap"), brk = gap ? [].indexOf.call(list.children, gap) : -1;
    var items = [].map.call(list.querySelectorAll("li:not(.gap)"), function (li) {
      return [li.querySelector(".hn").textContent, li.querySelector("b").textContent, parseFloat(li.querySelector("svg").getAttribute("width")) / 82, li.classList.contains("mine")]; });
    var dv = list.classList.contains("dv");  // bars either side of a zero line: the signed share of half the track
    if (dv) [].forEach.call(list.querySelectorAll("li"), function (li, i) { items[i][2] = parseFloat(li.querySelector("rect").getAttribute("width")) / 50 * (li.classList.contains("neg") ? -1 : 1); });
    var hl = withLight(function () { return getComputedStyle(root).getPropertyValue("--hl").trim(); }), bar = withLight(function () { return getComputedStyle(root).getPropertyValue("--bar").trim(); });
    var rh = Math.min(box.h / items.length, (box.tall ? 104 : 64) * u), fs = Math.max(16, Math.min((box.tall ? 34 : 26) * u, rh * 0.42)), lw = box.w * 0.3, vw = fs * 4;
    font(ctx, 700, fs); items.forEach(function (it) { vw = Math.max(vw, ctx.measureText(it[1]).width + 6 * u); });  // the widest value label always fits
    var y0 = box.tall ? box.y + (box.h - rh * items.length) / 2 : box.y;  // a story centres the bars in the free space
    items.forEach(function (it, i) {
      var y = y0 + i * rh, bw = Math.max(2, (box.w - lw - vw - 16 * u) * it[2]);
      font(ctx, it[3] ? 700 : 400, fs); ctx.fillStyle = it[3] ? P.ink : P.ink2; ctx.textAlign = "right";
      var nm = wrap(ctx, it[0], lw - 12 * u);  // a long name takes two lines
      nm.forEach(function (l, k) { ctx.fillText(l, box.x + lw - 12 * u, y + rh / 2 + fs * (0.35 + 1.05 * (k - (nm.length - 1) / 2))); });
      if (dv) {
        var half = (box.w - lw - vw - 16 * u) / 2, mid = box.x + lw + half, len = Math.max(2, half * Math.abs(it[2]));
        ctx.fillStyle = it[2] < 0 ? P.ink : bar; ctx.fillRect(it[2] < 0 ? mid - len : mid, y + rh * 0.22, len, rh * 0.56);
        ctx.fillStyle = P.muted; ctx.fillRect(mid - 1, y + rh * 0.1, 2, rh * 0.8);
        font(ctx, 600, fs); ctx.fillStyle = P.ink; ctx.fillText(it[1], box.x + box.w, y + rh / 2 + fs * 0.35);
        return;
      }
      ctx.textAlign = "left"; ctx.fillStyle = it[3] ? hl : bar; ctx.fillRect(box.x + lw, y + rh * 0.22, bw, rh * 0.56);
      font(ctx, it[3] ? 700 : 500, fs); ctx.fillStyle = it[3] ? P.ink : P.ink2; ctx.fillText(it[1], box.x + lw + bw + 8 * u, y + rh / 2 + fs * 0.35);
    });
    if (brk > 0) {  // the dotted break before a state's own bar when it ranks below the bars shown
      ctx.save(); ctx.setLineDash([0, 9 * u]); ctx.lineCap = "round"; ctx.lineWidth = 3 * u; ctx.strokeStyle = P.muted;
      ctx.beginPath(); ctx.moveTo(box.x + lw, y0 + brk * rh); ctx.lineTo(box.x + box.w, y0 + brk * rh); ctx.stroke(); ctx.restore();
    }
  };
  var drawLegend = function (ctx, P, box, u, shot) {  // the map's HTML legend, redrawn above the map, with its unit
    var lgEl = inShot(shot, ".mlegend");
    var lg = withLight(function () { return { head: (lgEl.querySelector("p") || {}).textContent || "",
      items: [].map.call(lgEl.querySelectorAll("li"), function (li) { var i = li.querySelector("i"); return [getComputedStyle(i).backgroundColor, li.textContent, i.classList.contains("hatch")]; }) }; });
    var fs = 22 * u, x = box.x, y = box.y + fs, sw = fs * 0.9;
    font(ctx, 400, fs); ctx.fillStyle = P.muted; ctx.fillText(lg.head, x, y); y += fs * 1.7;
    lg.items.forEach(function (it) {
      var w = sw + 8 * u + ctx.measureText(it[1]).width + 22 * u;
      if (x + w > box.x + box.w) { x = box.x; y += fs * 1.6; }
      if (it[2]) { ctx.fillStyle = P.nd; ctx.fillRect(x, y - sw + 2, sw, sw); ctx.save(); ctx.beginPath(); ctx.rect(x, y - sw + 2, sw, sw); ctx.clip(); ctx.strokeStyle = P.muted; ctx.lineWidth = 1.5 * u; for (var k = -sw; k < sw; k += 5 * u) { ctx.moveTo(x + k, y + 2); ctx.lineTo(x + k + sw, y - sw + 2); } ctx.stroke(); ctx.restore(); }
      else { ctx.fillStyle = it[0]; ctx.fillRect(x, y - sw + 2, sw, sw); }
      ctx.fillStyle = P.ink2; ctx.fillText(it[1], x + sw + 8 * u, y); x += w;
    });
    return y - box.y + fs * 0.6;
  };
  var drawImage = function (sb, size) {
    var wh = SIZES[size], W = wh[0], H = wh[1], fig = sb.dataset.fig, shot = sb.closest(".shot");
    var cv = document.createElement("canvas"); cv.width = W; cv.height = H;
    var ctx = cv.getContext("2d");
    return Promise.all([fontFaces(), document.fonts ? document.fonts.ready : 0]).then(function (r) {
      var css = r[0], P = pal();
      if (fig === "card") {  // the card is already a finished image in two shapes; the story puts the portrait on a tall field
        if (size === "1200x675") return drawSvg(ctx, shot.querySelector(".d svg.card"), { x: 0, y: 0, w: W, h: H }, css);
        var port = shot.querySelector(".m svg.card");
        if (size === "1080x1350") return drawSvg(ctx, port, { x: 0, y: 0, w: W, h: H }, css);
        ctx.fillStyle = port.querySelector("rect").getAttribute("fill"); ctx.fillRect(0, 0, W, H);
        return drawSvg(ctx, port, { x: 0, y: (H - 1350) / 2, w: 1080, h: 1350 }, css);
      }
      var land = W / H > 1.4, tall = H / W > 1.6, u = land ? H / 760 : W / 1080, pad = Math.round(64 * u);
      // a story keeps clear of Instagram's own top bar (~220 px) and reply bar (~250 px)
      var colW = land ? Math.round(W * 0.34) : W - 2 * pad, y = tall ? 220 * u : pad, foot = tall ? 250 * u : pad;
      ctx.fillStyle = P.bg; ctx.fillRect(0, 0, W, H);
      // The text column, laid out from measured heights: brand, title, sub, address from the top; the credit under a
      // rule at the foot. When they would meet (or, on a portrait picture, leave the chart less than half the width in
      // height), the credit shrinks first (to a readable floor), then the title, then the sub; the title and sub never lose a line.
      var title = ds(sb, "title"), sub = ds(sb, "sub"), link = linkOf(sb).replace(/^https?:\/\//, ""), as = 26 * u; font(ctx, 600, as);
      while (ctx.measureText(link).width > colW && as > 14) { as -= 1; font(ctx, 600, as); }  // the address sits right under the title, sized to fit
      var credit = (ds(sb, "source") || "Source: MoSPI (eSankhyiki), state GSDP, 2011-12 base.") + (sb.dataset.credit ? " " + sb.dataset.credit : "") + " Chart:\u00A0IndiCharts,\u00A0CC\u00A0BY\u00A04.0";
      var lines = function (txt, wt, sz, cond, bal) { font(ctx, wt, sz, cond); return wrap(ctx, txt, colW, bal); };
      var plan = function (C, T, S) {
        var L = { C: C, T: T, S: S, tl: lines(title, 700, T, true, true), sl: lines(sub, 400, S, false, true), fl: lines(credit, 400, C, false, false) };
        L.top = y + 32 * u + 30 * u + L.tl.length * T * 1.02 + 8 * u + L.sl.length * S * 1.35 + 10 * u + as * 1.3;  // baseline of the address
        L.fy = H - foot - (L.fl.length - 1) * C * 1.4; L.rule = L.fy - C - 18 * u;
        L.ok = L.tl.length <= 4 && L.sl.length <= 4 && (land ? L.top + as * 0.4 + 24 * u <= L.rule : L.top + 44 * u + (W - 2 * pad) * 0.5 <= L.rule - 40 * u);
        return L;
      };
      var C = 21 * u, T = 60 * u, S = 26 * u, L = plan(C, T, S);
      while (!L.ok && C > 17 * u) L = plan(C = Math.max(17 * u, C - u), T, S);
      while (!L.ok && T > 40 * u) L = plan(C, T = Math.max(40 * u, T - 2 * u), S);
      while (!L.ok && S > 20 * u) L = plan(C, T, S = Math.max(20 * u, S - u));
      var put = function (ls, wt, sz, col, cond, lh) { font(ctx, wt, sz, cond); ctx.fillStyle = col; ls.forEach(function (l) { y += sz * lh; ctx.fillText(l, pad, y); }); };
      put(["IndiCharts"], 700, 32 * u, P.ink, true, 1);
      y += 30 * u; put(L.tl, 700, T, P.ink, true, 1.02);
      y += 8 * u; put(L.sl, 400, S, P.ink2, false, 1.35);
      y += 10 * u; put([link], 600, as, P.ink, false, 1.3);
      font(ctx, 400, C); ctx.fillStyle = P.muted; L.fl.forEach(function (l, i) { ctx.fillText(l, pad, L.fy + i * C * 1.4); });
      ctx.fillStyle = P.line; ctx.fillRect(pad, L.rule, colW, 2 * u);
      var box = land ? { x: pad + colW + 56 * u, y: pad, w: W - pad * 2 - colW - 56 * u, h: H - pad * 2 }
                     : { x: pad, y: y + 44 * u, w: W - pad * 2, h: L.rule - 40 * u - (y + 44 * u), tall: tall };
      if (fig === "table") return drawTable(ctx, P, box, u, shot);
      if (fig === "rank") return drawBars(ctx, P, box, u, shot);
      if (fig === "map" && inShot(shot, ".mlegend")) { var lgh = drawLegend(ctx, P, box, u, shot) + 18 * u; box.y += lgh; box.h -= lgh; }
      return drawSvg(ctx, pick(shot, box), box, css, fig === "map" || land || tall);
    }).then(function () { return new Promise(function (ok, no) { cv.toBlob(function (b) { if (b) ok(b); else no(new Error("toBlob")); }, "image/png"); }); });
  };
  var built = function (sb, size) {  // the 1200 x 675 card is the build-time PNG on the media host when the page names it (data-card); else drawn
    if (sb.dataset.fig !== "card" || size !== "1200x675" || !sb.dataset.card || !window.fetch) return null;
    return fetch(MEDIA + "/" + sb.dataset.card).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).catch(function () { return drawImage(sb, size); });
  };
  var make = function (sb, size) {
    var k = cacheKey(sb, size);
    if (!made[k]) made[k] = (built(sb, size) || drawImage(sb, size)).then(function (b) { blobs[k] = b; return b; }, function (err) { delete made[k]; throw err; });
    return made[k];
  };
  var failed = function () { toast("Couldn’t make the picture on this device. Try another size, or take a screenshot: the page address is on it.", 7000); };
  var fname = function (sb, size) { return canon.replace(/^https?:\/\/[^/]+\//, "").replace(/\/$/, "").replace(/\//g, "-") + "-" + sb.dataset.fig + "-" + size + ".png"; };
  var save = function (blob, name) { var a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000); };
  var shareFile = function (sb, size) {
    var k = cacheKey(sb, size);
    var go = function (b) {
      var f = new File([b], fname(sb, size), { type: "image/png" });
      navigator.share({ files: [f], title: ds(sb, "title"), text: ds(sb, "title") + " " + linkOf(sb) }).catch(function (err) {
        if (err && err.name === "NotAllowedError") toast("The picture is ready: tap the icon again to share it");
      });
    };
    if (blobs[k]) go(blobs[k]); else { toast("Preparing the picture…"); make(sb, size).then(go, failed); }
  };
  // ---- the menu: one per picture, filled for "download" or for the Instagram note ----
  var tpl = document.getElementById("share-tpl"), openBtn = null;
  var place = function (m, btn) {  // open below the strip, or above it when there is no room (the phone anchor ad counts) or an in-content ad or promo is below
    m.classList.remove("up");
    var anc = document.querySelector(".ad.anchor"), ah = anc && getComputedStyle(anc).display !== "none" ? anc.offsetHeight : 0;
    var r = btn.getBoundingClientRect(), h = m.offsetHeight, d = r.bottom + 6, u = r.top - 6 - h;
    var ad = function (a, z) { return [].some.call(document.querySelectorAll(".ad.in,.promo.in"), function (x) { var q = x.getBoundingClientRect(); return q.top < z && q.bottom > a; }); };
    var hide = ad(d, d + h);
    if ((d + h > innerHeight - ah || hide) && !ad(u, u + h) && (u > 0 || hide)) { m.classList.add("up"); if (u < 0) scrollBy(0, u - 8); }
    else if (d + h > innerHeight - ah) m.scrollIntoView({ block: "nearest" });
  };
  var closeMenu = function (refocus) {
    if (!openBtn) return;
    var m = document.getElementById(openBtn.getAttribute("aria-controls")); m.hidden = true; openBtn.setAttribute("aria-expanded", "false");
    if (refocus) openBtn.focus();
    openBtn = null;
  };
  var openMenu = function (btn, mode) {
    var sb = btn.closest(".sfoot"), m = document.getElementById(btn.getAttribute("aria-controls"));
    if (CSVURL && /\bcsv\b/.test(sb.dataset.x || "")) getCsv().catch(function () {});  // ready before "Copy CSV" is chosen
    m.innerHTML = "";
    if (mode === "ig") {
      m.insertAdjacentHTML("beforeend", '<p class="smh">Instagram takes posts only from its phone app. Save the picture, then post it from your phone.</p>' +
        '<button type="button" data-act="img" data-size="1080x1350">Save for Instagram<small>Portrait, 1080 × 1350</small></button>' +
        '<button type="button" data-act="img" data-size="1080x1920">Save for a story<small>1080 × 1920</small></button>');
    } else if (tpl) {
      m.appendChild(tpl.content.cloneNode(true));
      if ((sb.dataset.x || "").split(",").indexOf("csv") < 0) m.querySelector('[data-act="csv"]').remove();
      m.querySelector(".smh").textContent = "Download " + sb.dataset.what + " as an image";
      m.querySelector('[data-act="fb"]').href = "https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(linkOf(sb));
    }
    m.hidden = false; btn.setAttribute("aria-expanded", "true"); openBtn = btn; place(m, btn);
    var first = m.querySelector("button,a"); if (first && !phone) first.focus();
  };
  // ---- tap-to-show values: map states and the trend chart ----
  var mapTip = document.querySelector(".maptip"), tipFor = null;  // tipFor: the state whose figure the tip shows
  var hideTips = function () { if (mapTip) mapTip.hidden = true; document.querySelectorAll(".chartbox .tip").forEach(function (t) { t.hidden = true; }); };
  addEventListener("scroll", function () { if (mapTip && !mapTip.hidden) mapTip.hidden = true; }, { passive: true });
  document.addEventListener("pointerdown", function (ev) {  // start drawing on touch, so the share sheet opens without a wait
    var si = ev.target.closest && ev.target.closest(".si");
    if (si && phone && canFiles && (si.dataset.net === "wa" || si.dataset.net === "ig")) make(si.closest(".sfoot"), si.dataset.net === "ig" ? "1080x1350" : "1200x675").catch(function () {});
  });
  document.addEventListener("click", function (ev) {
    var t = ev.target, si = t.closest && t.closest(".si"), tl = t.closest && t.closest(".tl"), it = t.closest && t.closest(".sharemenu [data-act]");
    var st = t.closest && t.closest(".indiamap .st, .indiamap .mk"), shown = st && mapTip && !mapTip.hidden && tipFor === st;
    if (!t.closest || !t.closest(".chartbox")) hideTips();
    // a state that links to its page: a click opens it; on a phone the first tap shows its figure and a second tap on
    // the same state opens the page
    // (keyboard and screen-reader activation, detail 0, opens at once)
    if (st && st.closest("a[href]")) { if (!phone || shown || !ev.detail) return; ev.preventDefault(); }
    tipFor = st;
    if (st && mapTip) {  // phones have no hover: a tap shows the state's figure
      var tt = st.querySelector("title"), box = mapTip.parentNode.getBoundingClientRect();
      mapTip.textContent = tt ? tt.textContent : ""; mapTip.hidden = false;
      mapTip.style.left = Math.min(Math.max(ev.clientX - box.left, 90), box.width - 90) + "px"; mapTip.style.top = (ev.clientY - box.top) + "px";
    }
    if (si) {
      var sb = si.closest(".sfoot"), net = si.dataset.net, was = openBtn;
      if ((net === "wa" || net === "ig") && phone && canFiles) { ev.preventDefault(); closeMenu(); shareFile(sb, net === "ig" ? "1080x1350" : "1200x675"); return; }
      var enc = encodeURIComponent, lk = linkOf(sb), ti = ds(sb, "title");
      var web = { wa: "https://wa.me/?text=" + enc(ti + " " + lk), li: "https://www.linkedin.com/sharing/share-offsite/?url=" + enc(lk),
                  x: "https://x.com/intent/post?text=" + enc(ti) + "&url=" + enc(lk) }[net];
      if (web) { closeMenu(); window.open(web, "_blank", "noopener"); return; }
      closeMenu();
      if (was !== si || (net === "ig") !== (si.dataset.mode === "ig")) { si.dataset.mode = net === "ig" ? "ig" : "dl"; openMenu(si, si.dataset.mode); }
      return;
    }
    if (tl) {
      var sb1 = tl.closest(".sfoot"), a1 = tl.dataset.act;
      if (a1 === "copy") { if (tl.dataset.text) copy(tl.dataset.text, "Citation copied"); else copy(linkOf(sb1), "Link copied"); }
      else if (a1 === "embed") { var ec = document.getElementById("embed-code"); if (ec) { ec.hidden = !ec.hidden; tl.setAttribute("aria-expanded", !ec.hidden); } }
      else if (a1 === "csvdl") withCsv(function (csv) { save(new Blob([csv], { type: "text/csv" }), fname(sb1, "data").replace(".png", ".csv").replace("-table-data", "")); });
      closeMenu(); return;
    }
    if (it) {
      var sb2 = it.closest(".sfoot"), act = it.dataset.act;
      if (act === "img") { toast("Preparing the picture…"); make(sb2, it.dataset.size).then(function (b) { save(b, fname(sb2, it.dataset.size)); toast("Picture saved"); }, failed); }
      else if (act === "csv") withCsv(function (csv) { copy(csv, "CSV copied: paste it into a spreadsheet"); });
      else if (act === "fb") { ev.preventDefault(); window.open(it.href, "_blank", "noopener"); }
      closeMenu(true); return;
    }
    if (!t.closest || !t.closest(".sharemenu")) closeMenu();
  });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") { closeMenu(true); hideTips(); } });
  // ---- map states that are links: the hover and focus outline on top ----
  // SVG paints in document order, so a state's own outline lies partly under its neighbours. A copy of the hovered or
  // focused state's shape (.hov, styled in components.css: a --link line on a page-colour halo) is drawn after the
  // states, under the labels; the links themselves never move, so the keyboard order stays. Each map with such links
  // gets "jr", which lets the CSS drop the browser's focus outline there (this ring replaces it).
  var hov = null, cur = null;
  var ring = function (a) {
    if (a === cur) return;
    if (hov) { hov.remove(); hov = null; }
    cur = a;
    var src = a && a.querySelector("path");
    if (!src) return;
    var NS = "http://www.w3.org/2000/svg";
    hov = document.createElementNS(NS, "g"); hov.setAttribute("class", "hov");
    ["h0", "h1"].forEach(function (c) {
      var p = document.createElementNS(NS, "path"); p.setAttribute("d", src.getAttribute("d")); p.setAttribute("class", c); hov.appendChild(p);
    });
    a.ownerSVGElement.insertBefore(hov, a.ownerSVGElement.querySelector(".lb,.wm"));
  };
  document.querySelectorAll(".indiamap").forEach(function (m) { if (m.querySelector("a.st[href]")) m.classList.add("jr"); });
  var mapLink = function (el) { return (el && el.closest && el.closest(".indiamap a.st[href]")) || null; };
  var focused = function () { var f = mapLink(document.activeElement); return f && f.matches(":focus-visible") ? f : null; };
  document.addEventListener("mouseover", function (ev) { ring(mapLink(ev.target) || focused()); });
  document.addEventListener("focusin", function (ev) { var a = mapLink(ev.target); if (a && a.matches(":focus-visible")) ring(a); });
  document.addEventListener("focusout", function (ev) { if (mapLink(ev.target) === cur) ring(null); });
  // ---- contents list: mark the section in view ----
  var toc = document.querySelectorAll('.rail ol a[href^="#"]');
  if (toc.length && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (en) { if (en.isIntersecting) toc.forEach(function (a) {
      if (a.getAttribute("href") === "#" + en.target.id) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); }); }); }, { rootMargin: "-20% 0px -70% 0px" });
    toc.forEach(function (a) { var s = document.getElementById(a.getAttribute("href").slice(1)); if (s) io.observe(s); });
  }
  var eb = document.getElementById("embed-btn"), ec = document.getElementById("embed-code");
  if (eb && ec) eb.addEventListener("click", function () { ec.hidden = !ec.hidden; eb.setAttribute("aria-expanded", !ec.hidden); });
  var cb = document.getElementById("csv-btn");
  if (cb) cb.addEventListener("click", function () {
    var t = cb.textContent;
    if (navigator.clipboard) withCsv(function (csv) { navigator.clipboard.writeText(csv).then(function () { cb.textContent = "Copied"; setTimeout(function () { cb.textContent = t; }, 1500); }); });
  });
})();
