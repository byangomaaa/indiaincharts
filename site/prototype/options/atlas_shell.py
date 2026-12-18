"""Shared page frame for the Atlas design: fonts, base CSS, banner, header, sidebar rail, footer.

Used by a_atlas.py (state GDP page) and the ranking and calculator pages.
"""
from common import *  # noqa: F403

from palettes import INK, palette_css  # noqa: E402

FONT_FILE = "fonts/anek-latin.woff2"  # Anek Latin (OFL 1.1, fonts/OFL.txt): Latin + ₹, weights 400-700, widths 75-100%, 64 KB
FONT_CSS = (f"@font-face{{font-family:'Anek Latin';font-style:normal;font-weight:400 700;font-stretch:75% 100%;font-display:swap;"
            f"src:url({FONT_FILE}) format('woff2')}}")
FONT_PRELOAD = f'<link rel="preload" href="{FONT_FILE}" as="font" type="font/woff2" crossorigin>'

TILE_CSS = """.tilemap{width:100%;max-width:440px;height:auto;display:block;margin-inline:auto}
.tilemap text{font:600 13px var(--fb);pointer-events:none}
.tilemap .nodata rect,.tilemap .nd{fill:var(--nd)}.tilemap .nodata text{fill:var(--muted)}
.tilemap .mine rect{stroke:var(--ink);stroke-width:3}
.tilemap .tlegend text{font:400 12px var(--fb);fill:var(--muted)}
"""

BASE_CSS = """
*{box-sizing:border-box}
html{-webkit-font-smoothing:antialiased}
body{margin:0;background:var(--bg);color:var(--ink);font:400 1.0625rem/1.6 var(--fb);font-stretch:100%}
p{text-wrap:pretty}
a{color:var(--s1);text-underline-offset:.2em;text-decoration-thickness:from-font}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px;border-radius:2px}
.proto{background:var(--noteb);color:var(--note);font-size:.875rem;padding:8px 16px;text-align:center}
.proto a{color:inherit}
header.site{border-bottom:1px solid var(--line);background:var(--hdr)}
.bar{max-width:1120px;margin:auto;padding:4px 16px;display:flex;column-gap:18px;align-items:center;flex-wrap:wrap}
.brand{font:700 1.35rem/1 var(--fd);font-stretch:75%;color:var(--hdrink);text-decoration:none;letter-spacing:-.01em;padding:11px 0}
nav.top{order:3;flex-basis:100%;display:flex;gap:18px;font-size:.95rem;overflow-x:auto;max-width:100%;scrollbar-width:none}
nav.top a{color:var(--hdrmuted);text-decoration:none;padding:10px 0;white-space:nowrap}nav.top a[aria-current]{color:var(--hdrink);font-weight:600}
#theme-toggle{margin-left:auto;width:44px;height:44px;display:grid;place-items:center;background:none;border:0;border-radius:8px;color:var(--hdrink);cursor:pointer}
#theme-toggle:hover{background:rgba(255,255,255,.08)}
.page{max-width:1120px;margin:auto;padding:16px 16px 48px;display:grid;gap:40px;grid-template-columns:minmax(0,1fr)}
@media (min-width:760px){nav.top{order:0;flex-basis:auto}}
.rail{display:none}
@media (min-width:1000px){.page{grid-template-columns:minmax(0,1fr) 300px;column-gap:48px}
 .page .hero{grid-column:1;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:32px}.rail{display:grid;align-content:start;gap:28px;grid-column:2;grid-row:1/span 2}}
.crumbs{font-size:.875rem;color:var(--muted);display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.crumbs a{color:var(--muted);display:inline-flex;align-items:center;min-height:44px}
.hero{display:grid;gap:20px;grid-column:1/-1;min-width:0;grid-template-areas:"text" "map" "stand"}
.hero>.htext{grid-area:text}.hero>.mapfig{grid-area:map}.hero>.stand{grid-area:stand}
@media (min-width:760px){.hero{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);grid-template-areas:"text map" "stand map";align-items:start;column-gap:48px;row-gap:28px}}
h1{font:700 clamp(2.4rem,7vw,3.6rem)/1.02 var(--fd);font-stretch:75%;letter-spacing:-.01em;margin:.25rem 0 .75rem;text-wrap:balance}
.answer{font-size:1.15rem;line-height:1.5;margin:0;max-width:34ch}
@media (min-width:640px){.answer{font-size:1.25rem}}
.answer strong{font-weight:700;white-space:nowrap}
.mapfig{margin:0;display:grid;gap:10px;grid-template-columns:minmax(0,1fr);min-width:0}
.indiamap{width:100%;max-width:300px;height:auto;display:block;margin-inline:auto;overflow:visible}
@media (min-width:640px){.indiamap{max-width:460px}}
.indiamap .st path{stroke:var(--surface);stroke-width:.75;stroke-linejoin:round;fill-rule:evenodd}
.indiamap .st:hover path{stroke:var(--ink);stroke-width:1.5}
.indiamap .mine .halo{fill:none;stroke:var(--surface);stroke-width:5;stroke-linejoin:round}.indiamap .mine .shape{stroke:none}.indiamap .mine .ring{fill:none;stroke:var(--hl);stroke-width:2.5;stroke-linejoin:round}
.indiamap .mk .hit{fill:transparent}.indiamap .mk circle:not(.hit){stroke:var(--ink);stroke-width:.75}
.mlegend{font-size:.875rem;color:var(--ink2);max-width:460px;margin-inline:auto;width:100%}
.mlegend p{margin:0 0 6px;color:var(--muted)}
.mlegend ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px 16px}
.mlegend li{display:flex;align-items:center;gap:6px;white-space:nowrap;font-variant-numeric:tabular-nums}
.mlegend i{width:14px;height:14px;border-radius:2px;flex:none}
.mlegend i.hatch{background:repeating-linear-gradient(45deg,var(--muted) 0 1.2px,var(--nd) 1.2px 4px)}
.mcredit{margin:0;font-size:.8rem;color:var(--muted);max-width:460px;margin-inline:auto;width:100%}
.stand dl{display:grid;margin:0;border-block:1px solid var(--line)}
.stand dl div{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:baseline;gap:4px 16px;padding:12px 0}
.stand dl div+div{border-top:1px solid var(--line)}
.stand dt{color:var(--ink2);font-size:.95rem}
.stand dd{margin:0;text-align:right;font:700 1.75rem/1.1 var(--fd);font-stretch:85%;font-variant-numeric:tabular-nums}
.stand dd.sub{grid-column:1/-1;text-align:left;font:400 .875rem/1.4 var(--fb);color:var(--muted);font-stretch:100%}
@media (min-width:640px) and (max-width:759px){.stand dl{grid-template-columns:repeat(3,minmax(0,1fr))}
 .stand dl div{grid-template-columns:1fr;padding:14px 16px 14px 0;align-content:start}
 .stand dl div+div{border-top:0;border-left:1px solid var(--line);padding-left:16px}
 .stand dt{order:2}.stand dd{order:1;text-align:left}.stand dd.sub{order:3}}
.main{display:grid;gap:40px;min-width:0}
@media (max-width:639px){.page,.main{gap:32px}}
section{display:grid;gap:14px;min-width:0}
h2{font:700 1.7rem/1.15 var(--fd);font-stretch:80%;margin:0;text-wrap:balance}
.lede{margin:0;color:var(--ink2);max-width:62ch}
figure{margin:0}
.cardfig svg.card{width:100%;height:auto;display:block;border-radius:6px;outline:1px solid var(--line)}
.cardfig .m svg.card{max-width:420px;margin-inline:auto}
.shot{position:relative;min-width:0}
.sfoot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:0 12px;margin-top:10px;border-top:1px solid var(--line)}
.sacts{display:flex;flex-wrap:wrap;column-gap:16px;min-width:0}
.tl{all:unset;box-sizing:border-box;min-height:44px;display:inline-flex;align-items:center;gap:6px;font:500 .9rem/1.2 var(--fb);color:var(--ink2);cursor:pointer;max-width:100%}
.tl svg{width:16px;height:16px;flex:none}.tl .addr{display:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tl:hover{color:var(--ink);text-decoration:underline;text-underline-offset:.25em}.tl:focus-visible,.si:focus-visible{outline:2px solid var(--ink);outline-offset:-2px;border-radius:4px}
@media (min-width:640px){.tl .addr{display:inline}.tl .short{display:none}}
@media (max-width:639px){.tl svg{display:none}.sicons{gap:0}}
.sicons{position:relative;display:flex;gap:2px;margin-left:auto}
.si{all:unset;box-sizing:border-box;position:relative;width:44px;height:44px;display:grid;place-items:center;border-radius:50%;color:var(--ink2);cursor:pointer}
.si svg{width:18px;height:18px;fill:currentColor;pointer-events:none}
.si:hover,.si[aria-expanded=true]{color:var(--ink);background:var(--surface)}
@media (hover:hover){.si:hover::after{content:attr(aria-label);position:absolute;bottom:calc(100% + 4px);left:50%;transform:translateX(-50%);background:var(--ink);color:var(--bg);font:500 .8rem/1 var(--fb);padding:6px 8px;border-radius:4px;white-space:nowrap;pointer-events:none;z-index:41}
 .si:last-of-type:hover::after{left:auto;right:0;transform:none}.si[aria-expanded=true]::after{display:none}}
.sharemenu{position:absolute;right:0;top:calc(100% + 6px);z-index:40;background:var(--surface);border:1px solid var(--line);border-radius:8px;box-shadow:0 10px 28px rgba(0,0,0,.14);padding:6px;width:min(330px,calc(100vw - 32px));display:grid}
.sharemenu[hidden]{display:none}.sharemenu.up{top:auto;bottom:calc(100% + 6px)}
.sharemenu p.smh:first-child{max-width:34ch}
.sharemenu .smh{margin:8px 12px 2px;font-size:.8rem;color:var(--muted)}
.sharemenu button,.sharemenu a{all:unset;box-sizing:border-box;display:grid;min-height:44px;padding:8px 12px;border-radius:6px;cursor:pointer;font:600 .95rem/1.3 var(--fb);color:var(--ink)}
.sharemenu button small,.sharemenu a small{font-weight:400;font-size:.85rem;color:var(--muted)}
.sharemenu button:hover,.sharemenu a:hover{background:var(--bg)}.sharemenu button:focus-visible,.sharemenu a:focus-visible{outline:2px solid var(--ink);outline-offset:-2px}
#toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,16px);background:var(--ink);color:var(--bg);padding:10px 16px;border-radius:8px;opacity:0;transition:opacity .2s,transform .2s;pointer-events:none;z-index:50;font-size:.95rem;max-width:calc(100vw - 32px)}
#toast.on{opacity:1;transform:translate(-50%,0)}
@media (prefers-reduced-motion:reduce){#toast{transition:none}}
text.wm{fill:var(--muted);font:600 20px var(--fb);pointer-events:none}.chart .wm{font-size:var(--fs)}
.capline{display:flex;justify-content:space-between;gap:12px;margin-top:6px}.cap{margin:6px 0 0;font-size:.8rem;color:var(--muted)}.capline .cap{margin:0}
span.wm{font:600 .8rem var(--fb);color:var(--muted);margin-left:auto}
.chart{width:100%;height:auto;display:block;overflow:visible}
.chart .grid{stroke:var(--line)}.chart .axis{stroke:var(--muted)}
.chart .tick,.chart .unit{fill:var(--muted);font-family:var(--fb)}
.chart .ln{fill:none;stroke-width:2.5;stroke-linejoin:round}.chart .s1{stroke:var(--s1)}.chart .s2{stroke:var(--s2);stroke-dasharray:7 5}
.chart .s1f{fill:var(--s1)}.chart .s2f{fill:var(--s2)}.chart .dot{stroke:var(--surface);stroke-width:2}
.chart .lbl{font-weight:500;font-family:var(--fb);fill:var(--ink2)}.chart .lv{font-weight:700;fill:var(--ink)}
.chart .dipm{fill:var(--surface);stroke:var(--ink);stroke-width:1.5}.chart .dipl{font-family:var(--fb);fill:var(--ink2);font-size:var(--fs);font-weight:600}.chart .xhair{stroke:var(--muted);stroke-dasharray:3 3}.chart .hit{fill:transparent}
.bars .blabel{fill:var(--ink2);font-family:var(--fb)}.bars .bval{fill:var(--ink2);font-family:var(--fb);font-weight:500}
.hbars{list-style:none;margin:0;padding:0;display:grid;gap:2px;font-variant-numeric:tabular-nums}
.hbars li{display:grid;grid-template-columns:minmax(6.5rem,30%) minmax(0,1fr);align-items:center;column-gap:10px;min-height:30px;font-size:.92rem;color:var(--ink2)}
.hbars .hn{text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hbars .hb{display:flex;align-items:center;gap:8px;min-width:0}
.hbars i{display:block;height:16px;width:calc(var(--w) * .82);background:var(--bar);border-radius:3px}.hbars b{font-weight:500}
.hbars .mine{color:var(--ink);font-weight:700}.hbars .mine i{background:var(--hl)}.hbars .mine b{font-weight:700}
.bars rect{fill:var(--bar)}.bars .mine rect{fill:var(--hl)}.bars .mine .blabel,.bars .mine .bval{fill:var(--ink);font-weight:700}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--bg);font:400 .875rem/1.45 var(--fb);padding:8px 10px;border-radius:6px;white-space:nowrap;transform:translate(-50%,-112%)}
pre.embed{font:400 .8rem/1.5 ui-monospace,Menlo,monospace;background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:10px;white-space:pre-wrap;word-break:break-all;margin:0}
.tablewrap{position:relative;border-block:2px solid var(--ink)}
.tablescroll{overflow-x:auto;container-type:inline-size}
.rn{color:var(--muted);font-size:.8em;font-weight:400}
.gt th,.gt td{padding:10px 8px;white-space:normal}.gt .rn{display:block}.gt tbody th,.gt thead th:first-child{min-width:0;max-width:none;white-space:nowrap}
.thint{margin:0;font-size:.875rem;color:var(--muted)}
@media (min-width:760px){.thint{display:none}}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.98rem}
caption{text-align:left;font-size:.9rem;color:var(--muted);padding:8px 0;caption-side:bottom}
caption{position:sticky;left:0;box-sizing:border-box;width:calc(100vw - 32px);width:100cqw}
@media (max-width:759px){tbody th,thead th:first-child{white-space:normal;max-width:132px;min-width:96px}}
th,td{padding:10px 12px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,td:first-child,tbody th{text-align:left}
tbody th,thead th:first-child{position:sticky;left:0;background:var(--bg);z-index:1}
thead th{font-weight:600;color:var(--ink2);font-size:.9rem;cursor:pointer;vertical-align:bottom}
thead th::after{content:" ↕";color:var(--muted);font-weight:400}
thead th[aria-sort=ascending]::after{content:" ↑";color:var(--ink)}thead th[aria-sort=descending]::after{content:" ↓";color:var(--ink)}
tbody th{font-weight:600}
.summary p{margin:0 0 1rem;max-width:64ch}
.ad{display:grid;gap:4px}.ad.in{margin-top:16px}
.adl{font-size:.75rem;color:var(--muted)}
.adbox{border:1px dashed var(--line);display:grid;place-items:center;color:var(--muted);font-size:.875rem;text-align:center;padding:8px}
.ad.in .adbox{height:280px}.ad.side .adbox{height:600px;width:300px;background:var(--bg)}
.ad.anchor{position:fixed;left:0;right:0;bottom:0;z-index:30;background:var(--surface);border-top:1px solid var(--line);padding:4px 12px 6px;gap:2px}
.ad.anchor .adbox{height:58px}
@media (max-width:999px){body{padding-bottom:84px}#toast{bottom:100px}}
@media (min-width:1000px){.ad.anchor{display:none}}
dl.method{display:grid;grid-template-columns:minmax(0,8rem) minmax(0,1fr);gap:8px 18px;margin:0}
dl.method dt{color:var(--muted)}dl.method dd{margin:0;text-wrap:pretty}
@media (max-width:639px){dl.method{grid-template-columns:minmax(0,1fr);gap:2px}dl.method dd{margin-bottom:10px}}
.notes{margin:10px 0 0;padding:0;list-style:none;display:grid;gap:4px;font-size:.875rem;color:var(--muted)}.notes li{max-width:70ch;text-wrap:pretty}
.mlink{margin:10px 0 0;font-size:.95rem}
.credit{font-size:.95rem;color:var(--ink2);margin:0;max-width:70ch}
.cite{display:grid;gap:6px;border:1px solid var(--line);border-radius:6px;padding:12px 14px;background:var(--surface)}
.cite p{margin:0;font-size:.95rem;max-width:70ch;overflow-wrap:anywhere}.cite .cl{font-size:.875rem;color:var(--muted)}
details{border-bottom:1px solid var(--line)}details summary{font-weight:600;cursor:pointer;padding:12px 0;min-height:44px}details p{margin:0 0 12px;color:var(--ink2)}
.siblings{display:flex;flex-wrap:wrap;gap:0 18px}.siblings a{display:inline-flex;align-items:center;min-height:44px}
.differ{display:grid;gap:10px;margin:0}.differ dt{font-weight:700;font-variant-numeric:tabular-nums}.differ dd{margin:0 0 4px;color:var(--ink2);font-size:.95rem;max-width:62ch;text-wrap:pretty}
.budget{border:1px solid var(--line);background:var(--surface);border-radius:6px;padding:14px 16px;display:grid;gap:6px}
.budget .blabel{margin:0;font-size:.875rem;color:var(--muted)}
.budget .v{font:700 1.6rem/1.1 var(--fd);font-stretch:85%}.budget p{margin:0;font-size:.95rem;max-width:62ch}.budget small{color:var(--note)}
.rail h2{font-size:1.1rem;margin-bottom:4px}
.rail ol{margin:0;padding:0;list-style:none;display:grid;font-size:.9rem;line-height:1.35}.rail ol a{color:var(--ink2);text-decoration:none;display:block;padding:3px 0}.rail ol a:hover{color:var(--ink);text-decoration:underline}.rail ol a[aria-current]{color:var(--ink);font-weight:600}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:.9rem}
footer .bar{display:grid;gap:6px;padding-block:20px}
"""

THEME_ICON = ('<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><circle cx="10" cy="10" r="7.5" fill="none" '
              'stroke="currentColor" stroke-width="1.6"/><path d="M10 2.5a7.5 7.5 0 0 1 0 15z" fill="currentColor"/></svg>')


def atlas_css(p=INK):
    return FONT_CSS + RESP_CSS + palette_css(p) + BASE_CSS


ATLAS_CSS = atlas_css()

PAGES = ('<a href="a-atlas.html">GDP of Maharashtra</a> · <a href="richest-state.html">Richest state</a> · '
         '<a href="poorest-state.html">Poorest state</a> · <a href="inflation-calculator.html">Inflation calculator</a>')

NAV = ("Economy", "Jobs", "Prices", "Education", "Trade")


def crumbs_html(crumbs):
    """crumbs: list of (label, href)."""
    return ('<nav class="crumbs" aria-label="Breadcrumb">'
            + '<span aria-hidden="true">/</span>'.join(f'<a href="{h}">{e(t)}</a>' for t, h in crumbs) + '</nav>')


def page_shell(*, meta, css, banner, crumbs, main_html, hero_html, toc, js_files=("iic.js",), csv=None, theme_color=None, nav_current="Economy", page_class=""):
    """Whole page. crumbs: list of (label, href), put wherever hero_html has the token %%CRUMBS%%.
    toc: list of (id, label). js_files: first is the shared page script (written by tail), the rest load after it."""
    theme_color = theme_color or INK["light"]["hdr"]
    nav = "".join(f'<a href="#"{" aria-current=\"page\"" if n == nav_current else ""}>{n}</a>' for n in NAV)
    if crumbs and "%%CRUMBS%%" not in hero_html:
        raise ValueError("hero_html must contain %%CRUMBS%% when crumbs are given")
    hero = hero_html.replace("%%CRUMBS%%", crumbs_html(crumbs) if crumbs else "")
    return head("", None, css, theme_color, extra=FONT_PRELOAD, meta=meta) + f'''
<body>
<div class="proto" role="note">{banner}</div>
<header class="site"><div class="bar">
  <a class="brand" href="#">IndiaInCharts</a>
  <nav class="top" aria-label="Topics">{nav}</nav>
  <button type="button" id="theme-toggle" data-icon="1" aria-label="Switch theme">{THEME_ICON}</button>
</div></header>

<div class="page{" " + page_class if page_class else ""}">
{hero}

  <main class="main" id="content">
{main_html}
  </main>

  <aside class="rail" aria-label="On this page">
      <nav aria-label="On this page"><h2>On this page</h2><ol>{"".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)}</ol></nav>
      {ad_slot("side")}
  </aside>
  {ad_slot("anchor")}
</div>
<footer><div class="bar"><span>IndiaInCharts turns published government statistics into clear answers. Not affiliated with or endorsed by any government body.</span><span>Charts, infographics and text: CC BY 4.0. Data keeps its original licence. <a href="#">Corrections</a>, <a href="#">Methodology</a>, <a href="#">About</a></span></div></footer>
''' + icon_sprite() + share_template() + tail(js_files[0], csv=csv, extra_js=js_files[1:])
