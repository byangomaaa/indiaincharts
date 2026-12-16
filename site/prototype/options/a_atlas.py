"""Option A, Atlas: the state's place on a tile map of India leads the page.

Type: Anek Latin (Ek Type, Mumbai; has a Devanagari sibling for /hi/), condensed width for display.
Colour: cool survey-sheet grey, sea blue + ochre series, dataviz sequential blue for the map.
Desktop: reading column + sticky right rail (contents, rank, "figures you may see").
"""
from common import *  # noqa: F403

FONTS = "https://fonts.googleapis.com/css2?family=Anek+Latin:wdth,wght@75..100,400..700&display=swap"

CSS = RESP_CSS + """
:root{--bg:#f5f7f6;--surface:#ffffff;--ink:#17252b;--ink2:#3f5157;--muted:#5a6b70;--line:#d6dedd;
--s1:#1d5c96;--s2:#b5651d;--bar:#c9d3d4;--note:#7a4a12;--noteb:#fbf1e4;--nd:#e3e8e8;
--fd:"Anek Latin",system-ui,sans-serif;--fb:"Anek Latin",system-ui,sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#14191c;--surface:#1b2226;--ink:#e8eef0;--ink2:#c0ccd0;--muted:#93a3a8;--line:#2d383d;--s1:#5f9fe0;--s2:#cf7f3a;--bar:#3a474c;--note:#f0c58c;--noteb:#2a2115;--nd:#2a3337;--t0:#1d3550;--t1:#1f4f86;--t2:#2f7fd6;--t3:#6aabf1;--t4:#cce3fd;--ti0:#cfe0f2;--ti1:#e6f0fb;--ti2:#ffffff;--ti3:#0e2a4d;--ti4:#0e2a4d;color-scheme:dark}}
:root[data-theme=dark]{--bg:#14191c;--surface:#1b2226;--ink:#e8eef0;--ink2:#c0ccd0;--muted:#93a3a8;--line:#2d383d;--s1:#5f9fe0;--s2:#cf7f3a;--bar:#3a474c;--note:#f0c58c;--noteb:#2a2115;--nd:#2a3337;--t0:#1d3550;--t1:#1f4f86;--t2:#2f7fd6;--t3:#6aabf1;--t4:#cce3fd;--ti0:#cfe0f2;--ti1:#e6f0fb;--ti2:#ffffff;--ti3:#0e2a4d;--ti4:#0e2a4d;color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-font-smoothing:antialiased}
body{margin:0;background:var(--bg);color:var(--ink);font:400 1.0625rem/1.6 var(--fb);font-stretch:100%}
a{color:var(--s1);text-underline-offset:.2em;text-decoration-thickness:from-font}
:focus-visible{outline:2px solid var(--s1);outline-offset:2px;border-radius:2px}
.proto{background:var(--noteb);color:var(--note);font-size:.875rem;padding:8px 16px;text-align:center}
.proto a{color:inherit}
header.site{border-bottom:1px solid var(--line);background:var(--surface)}
.bar{max-width:1120px;margin:auto;padding:10px 16px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.brand{font:700 1.35rem/1 var(--fd);font-stretch:75%;color:var(--ink);text-decoration:none;letter-spacing:-.01em}
nav.top{order:3;flex-basis:100%;display:flex;gap:16px;font-size:.95rem;overflow-x:auto;max-width:100%;scrollbar-width:none}nav.top a{color:var(--ink2);text-decoration:none}nav.top a[aria-current]{color:var(--ink);font-weight:600}
#theme-toggle{margin-left:auto;font:500 .875rem var(--fb);background:none;border:1px solid var(--line);border-radius:6px;padding:6px 10px;color:var(--ink2);cursor:pointer}
.page{max-width:1120px;margin:auto;padding:20px 16px 56px;display:grid;gap:40px;grid-template-columns:minmax(0,1fr)}
@media (min-width:760px){nav.top{order:0;flex-basis:auto}}
@media (min-width:1000px){.page{grid-template-columns:minmax(0,1fr) 280px;column-gap:48px}.rail{grid-column:2;grid-row:2/span 20}}
.crumbs{font-size:.875rem;color:var(--muted);display:flex;gap:6px;flex-wrap:wrap}.crumbs a{color:var(--muted)}
.hero{display:grid;gap:20px;grid-column:1/-1}
@media (min-width:760px){.hero{grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);align-items:center;column-gap:40px}}
h1{font:700 clamp(2.4rem,7vw,3.6rem)/1.02 var(--fd);font-stretch:75%;letter-spacing:-.01em;margin:.25rem 0 .75rem;text-wrap:balance}
.answer{font-size:1.25rem;line-height:1.5;margin:0;max-width:34ch;text-wrap:pretty}
.answer strong{font-weight:700;white-space:nowrap}
.updated{font-size:.9rem;color:var(--muted);margin:.75rem 0 0}
.mapfig{margin:0}
.tilemap{width:100%;max-width:440px;height:auto;display:block;margin-inline:auto}
.tilemap text{font:600 13px var(--fb);pointer-events:none}
.tilemap .nodata rect,.tilemap .nd{fill:var(--nd)}.tilemap .nodata text{fill:var(--muted)}
.tilemap .mine rect{stroke:var(--ink);stroke-width:3}
.tilemap .tlegend text{font:400 12px var(--fb);fill:var(--muted)}
.indiamap{width:100%;max-width:460px;height:auto;display:block;margin-inline:auto;overflow:visible}
.indiamap .st path{stroke:var(--surface);stroke-width:.75;stroke-linejoin:round;fill-rule:evenodd}
.indiamap .st:hover path{stroke:var(--ink);stroke-width:1.5}
.indiamap .mine .halo{fill:none;stroke:var(--surface);stroke-width:5;stroke-linejoin:round}.indiamap .mine path:not(.halo):not(.ring){stroke:none}.indiamap .mine .ring{fill:none;stroke:var(--s2);stroke-width:2.5;stroke-linejoin:round}
.indiamap .mk .hit{fill:transparent}.indiamap .mk circle:not(.hit){stroke:var(--ink);stroke-width:.75}
.indiamap .mlegend text{font:400 13px var(--fb);fill:var(--muted)}
.mapfig figcaption{font-size:.9rem;color:var(--muted);text-align:center;margin-top:4px}
.facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));margin:0;border-block:1px solid var(--line)}
@media (min-width:640px){.facts{grid-template-columns:repeat(4,minmax(0,1fr))}}
.facts div{padding:14px 12px 14px 0;display:grid;gap:2px}
.facts div+div{padding-left:12px;border-left:1px solid var(--line)}
@media (max-width:639px){.facts div:nth-child(3){border-left:0;padding-left:0}.facts div:nth-child(n+3){border-top:1px solid var(--line)}}
.facts dt{font-size:.9rem;color:var(--muted);order:2}
.facts dd{margin:0;font:700 1.9rem/1.1 var(--fd);font-stretch:85%;font-variant-numeric:tabular-nums;order:1}
.main{display:grid;gap:44px;min-width:0}
section{display:grid;gap:14px;min-width:0}
h2{font:700 1.7rem/1.15 var(--fd);font-stretch:80%;margin:0;text-wrap:balance}
.lede{margin:0;color:var(--ink2);max-width:62ch}
figure{margin:0}
.info{width:100%;height:auto;display:block;border-radius:6px;border:1px solid var(--line)}
.actions{display:flex;flex-wrap:wrap;gap:8px}
.btn{font:600 .95rem var(--fb);padding:9px 14px;border-radius:6px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.btn.primary{background:var(--s1);border-color:var(--s1);color:var(--surface)}
.legend{display:flex;gap:20px;flex-wrap:wrap;font-size:.95rem;color:var(--ink2);margin:0;padding:0;list-style:none}
.legend i{display:inline-block;width:18px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}
.chart{width:100%;height:auto;display:block;overflow:visible}
.chart .grid{stroke:var(--line)}.chart .axis{stroke:var(--muted)}
.chart .tick,.chart .unit{fill:var(--muted);font-family:var(--fb)}
.chart .ln{fill:none;stroke-width:2.5;stroke-linejoin:round}.chart .s1{stroke:var(--s1)}.chart .s2{stroke:var(--s2)}
.chart .s1f{fill:var(--s1)}.chart .s2f{fill:var(--s2)}.chart .dot{stroke:var(--surface);stroke-width:2}
.chart .lbl{font-weight:600;font-family:var(--fb);fill:var(--ink2)}.chart .xhair{stroke:var(--muted);stroke-dasharray:3 3}.chart .hit{fill:transparent}
.bars .blabel{fill:var(--ink2);font-family:var(--fb)}.bars .bval{fill:var(--ink2);font-family:var(--fb);font-weight:500}
.bars rect{fill:var(--bar)}.bars .mine rect{fill:var(--s1)}.bars .mine .blabel{fill:var(--ink);font-weight:700}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--bg);font:400 .875rem/1.45 var(--fb);padding:8px 10px;border-radius:6px;white-space:nowrap;transform:translate(-50%,-112%)}
pre.embed{font:400 .8rem/1.5 ui-monospace,Menlo,monospace;background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:10px;white-space:pre-wrap;word-break:break-all;margin:0}
.tablewrap{overflow-x:auto;border-block:2px solid var(--ink)}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.98rem}
caption{text-align:left;font-size:.9rem;color:var(--muted);padding:8px 0}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,td:first-child,tbody th{text-align:left}
thead th{font-weight:600;color:var(--ink2);font-size:.9rem;cursor:pointer}
thead th[aria-sort=ascending]::after{content:" ↑"}thead th[aria-sort=descending]::after{content:" ↓"}
tbody th{font-weight:600}
.summary p{margin:0 0 1rem;max-width:64ch}
.ad{height:250px;border:1px dashed var(--line);display:grid;place-items:center;color:var(--muted);font-size:.875rem}
dl.method{display:grid;grid-template-columns:minmax(0,8rem) minmax(0,1fr);gap:8px 18px;margin:0}
dl.method dt{color:var(--muted)}dl.method dd{margin:0}
.credit{font-size:.95rem;color:var(--ink2);margin:0}
details{border-bottom:1px solid var(--line);padding:12px 0}details summary{font-weight:600;cursor:pointer}details p{margin:.5rem 0 0;color:var(--ink2)}
.siblings{display:flex;flex-wrap:wrap;gap:6px 18px}
.rail{display:grid;gap:28px;align-content:start}
@media (min-width:1000px){.rail{position:sticky;top:16px}}
.rail h2{font-size:1.25rem}
.rail ol{margin:0;padding:0;list-style:none;display:grid;gap:6px;font-size:.95rem}.rail ol a{color:var(--ink2);text-decoration:none}
.rankbox{border-top:3px solid var(--s1);padding-top:10px;display:grid;gap:4px}
.rankbox .big{font:700 2.6rem/1 var(--fd);font-stretch:75%}
.differ{display:grid;gap:10px;margin:0}.differ dt{font-weight:700;font-variant-numeric:tabular-nums}.differ dd{margin:0 0 4px;color:var(--ink2);font-size:.95rem}
.budget{border-left:4px solid var(--s2);background:var(--surface);padding:12px 14px;display:grid;gap:6px}
.budget .v{font:700 1.6rem/1.1 var(--fd);font-stretch:85%}.budget p{margin:0;font-size:.95rem}.budget small{color:var(--note)}
@media (max-width:999px){.rail{order:5}}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:.9rem}
footer .bar{display:grid;gap:6px;padding-block:20px}
"""


def page():
    hm = hero_map()
    bn = budget_note()
    differ = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in why_differ_items())
    info_style = {"bg": "#f5f7f6", "ink": "#17252b", "muted": "#5a6b70", "accent": "#1d5c96", "hi": "#1d5c96", "hi_ink": "#ffffff",
                  "bar": "#c9d3d4", "bar_ink": "#17252b", "display": "Anek Latin, sans-serif", "body": "Anek Latin, sans-serif",
                  "deco": '<rect x="0" y="0" width="12" height="675" fill="#1d5c96"/>'}
    return head("", FONTS, CSS, "#f5f7f6") + f'''
<body>
{proto_bar("A, Atlas")}
<header class="site"><div class="bar">
  <a class="brand" href="#">IndiaInCharts</a>
  <nav class="top" aria-label="Topics"><a href="#" aria-current="page">Economy</a><a href="#">Jobs</a><a href="#">Prices</a><a href="#">Education</a><a href="#">Trade</a></nav>
  <button type="button" id="theme-toggle">Dark theme</button>
</div></header>

<div class="page">
  <div class="hero">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="#">Home</a><span aria-hidden="true">/</span><a href="#">Economy</a><span aria-hidden="true">/</span><a href="#">State GDP</a></nav>
      <h1>GDP of {e(STATE)}</h1>
      <p class="answer">{direct_answer}</p>
      <p class="updated">Data for {latest}. Updated {BUILT.strftime("%-d %B %Y")}. Next update when MoSPI revises state estimates.</p>
    </div>
    <figure class="mapfig">{hm[0]}<figcaption>{e(hm[1])}</figcaption></figure>
  </div>

  <main class="main" id="content">
    <dl class="facts">
      <div><dt>GSDP {latest}, lakh crore</dt><dd>₹{lakh_crore(gsdp_cur[latest], 2)}</dd></div>
      <div><dt>Real growth {latest}</dt><dd>{pct(growth_real[latest])}</dd></div>
      <div><dt>Rank of {n_rank}, {rank_year}</dt><dd>{ordinal(my_rank)}</dd></div>
      <div><dt>Income per person</dt><dd>₹{indian(pc_cur[latest])}</dd></div>
    </dl>

    <section aria-labelledby="h-share">
      <h2 id="h-share">Share this answer</h2>
      <figure>{infographic(info_style)}</figure>
      <div class="actions"><button class="btn primary" type="button">Download image</button><button class="btn" type="button">Portrait for LinkedIn</button><button class="btn" type="button">Share on X</button></div>
    </section>

    <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

    <section aria-labelledby="h-trend" id="trend">
      <h2 id="h-trend">{e(STATE)}’s GDP since {first}</h2>
      <p class="lede">The gap between the lines is inflation. Real growth is read off the 2011-12 prices line.</p>
      <ul class="legend"><li><i style="background:var(--s1)"></i>Current prices</li><li><i style="background:var(--s2)"></i>2011-12 prices (real)</li></ul>
      {trend_block()}
      <div class="actions"><button class="btn" type="button" id="embed-btn" aria-expanded="false" aria-controls="embed-code">Embed this chart</button></div>
      <pre class="embed" id="embed-code" hidden>{e(embed)}</pre>
    </section>

    <section aria-labelledby="h-rank" id="rank">
      <h2 id="h-rank">Largest state economies, {rank_year}</h2>
      <figure>{bars_block()}</figure>
      <p class="lede">GSDP at current prices, ₹ lakh crore. <a href="#">All {n_rank} states and UTs ranked</a></p>
    </section>

    <section aria-labelledby="h-table" id="table">
      <h2 id="h-table">{e(STATE)} GSDP by year</h2>
      <div class="tablewrap">{table_html()}</div>
      <div class="actions"><button class="btn" type="button" id="csv-btn">Copy CSV</button><button class="btn" type="button">Download CSV</button></div>
    </section>

    <section aria-labelledby="h-sum" class="summary" id="summary">
      <h2 id="h-sum">What the numbers show</h2>
      {summary_html()}
    </section>

    <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

    <section aria-labelledby="h-method" id="method">
      <h2 id="h-method">Source and method</h2>
      <dl class="method">{"".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in method_rows)}</dl>
      <p class="credit">{e(credit)} Charts and text: CC BY 4.0.</p>
    </section>

    <section aria-labelledby="h-rel">
      <h2 id="h-rel">Related questions</h2>
      <div>{"".join(f'<details><summary>{e(q)}</summary><p>{e(a)} <a href="{h}">More</a></p></details>' for q, a, h in related_q)}</div>
      <div class="siblings">{"".join(f'<a href="#">GDP of {e(s)}</a>' for s in others)}<a href="#">{e(STATE)} vs Gujarat</a></div>
    </section>
  </main>

  <aside class="rail" aria-label="Quick facts">
    <nav aria-label="On this page"><h2>On this page</h2><ol><li><a href="#trend">Trend since {first}</a></li><li><a href="#rank">Rank among states</a></li><li><a href="#table">Year-by-year table</a></li><li><a href="#summary">What the numbers show</a></li><li><a href="#method">Source and method</a></li></ol></nav>
    <div class="rankbox"><span class="big">{ordinal(my_rank)} of {n_rank}</span><span>by GSDP in {rank_year}, {my_share:.1f}% of the combined GSDP of the {n_rank} reporting states and UTs. {ordinal(my_pc_rank)} by income per person.</span><a href="#">See every state</a></div>
    {f'<div class="budget"><span class="v">{e(bn[0])}</span><p>{e(bn[1])}</p><small>{e(bn[2])}</small></div>' if bn else ""}
    <section aria-labelledby="h-differ"><h2 id="h-differ">Figures you may see</h2><dl class="differ">{differ}</dl></section>
  </aside>
</div>

<footer><div class="bar"><span>IndiaInCharts turns published government statistics into clear answers. Not affiliated with or endorsed by any government body.</span><span>Charts, infographics and text: CC BY 4.0. Data keeps its original licence. <a href="#">Corrections</a>, <a href="#">Methodology</a>, <a href="#">About</a></span></div></footer>
''' + tail()


if __name__ == "__main__":
    print(write("a-atlas.html", page()))
