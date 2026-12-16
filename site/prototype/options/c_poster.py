"""Option C, Poster: the first screen is the shareable card, built in HTML (crawlable, not an image).

Type: Khand (Indian Type Foundry, condensed, Devanagari + Latin) for numbers and headings;
Hind (Indian Type Foundry) for text. Colour: deep teal poster field with a marigold highlight;
petrol blue + marigold-dark chart series on white. Light theme only.
"""
from common import *  # noqa: F403

FONTS = "https://fonts.googleapis.com/css2?family=Khand:wght@500;600;700&family=Hind:wght@400;500;600&display=swap"

CSS = RESP_CSS + """
:root{--field:#123f45;--field2:#0d3136;--on:#ffffff;--on2:#c9dfe0;--gold:#f2b035;
--bg:#ffffff;--ink:#14232a;--ink2:#3d4f56;--muted:#5b6b71;--line:#dde4e6;--band:#eef4f5;
--s1:#0b6fa4;--s2:#b97800;--bar:#cfdadd;--note:#7a4a00;--noteb:#fdf3e1;
--fd:"Khand","Arial Narrow",sans-serif;--fb:"Hind",system-ui,sans-serif;color-scheme:light}
*{box-sizing:border-box}
html{-webkit-font-smoothing:antialiased}
body{margin:0;background:var(--bg);color:var(--ink);font:400 1.0625rem/1.65 var(--fb)}
a{color:var(--s1);text-underline-offset:.2em}
:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.proto{background:var(--noteb);color:var(--note);font-size:.875rem;padding:8px 16px;text-align:center}.proto a{color:inherit}
.poster{background:var(--field);color:var(--on)}
.pin{max-width:1120px;margin:auto;padding:14px 20px 28px;display:grid;gap:18px}
.ptop{display:flex;align-items:center;gap:20px;flex-wrap:wrap}
.brand{font:700 1.5rem/1 var(--fd);color:var(--on);text-decoration:none;letter-spacing:.01em}
.ptop nav{display:flex;gap:16px;font-size:.95rem;overflow-x:auto;scrollbar-width:none}.ptop nav a{color:var(--on2);text-decoration:none}.ptop nav a[aria-current]{color:var(--on);font-weight:600}
.crumbs{font-size:.875rem;color:var(--on2)}.crumbs a{color:var(--on2)}
.card{display:grid;gap:22px;border-top:1px solid rgba(255,255,255,.18);padding-top:18px}
@media (min-width:860px){.card{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);column-gap:56px;align-items:end}}
h1{font:600 1.6rem/1.1 var(--fd);margin:0;color:var(--on2);letter-spacing:.01em}
.num{font:700 clamp(5rem,24vw,9.5rem)/.85 var(--fd);margin:.15em 0 0;letter-spacing:-.01em;font-variant-numeric:tabular-nums}
.unit{font:500 1.25rem/1.3 var(--fb);margin:.4rem 0 0}
.claim{font:600 clamp(1.6rem,5.5vw,2.3rem)/1.1 var(--fd);margin:1rem 0 0;max-width:20ch;text-wrap:balance}
.claim b{color:var(--gold);font-weight:700}
.mini{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.mini .cap{font-size:.95rem;color:var(--on2);margin-bottom:2px}
.mini li{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:10px}
.mini .b{height:30px;border-radius:3px;background:rgba(255,255,255,.16);width:var(--w);display:flex;align-items:center;padding-left:10px;font-weight:500;white-space:nowrap;min-width:max-content}
.mini .me .b{background:var(--gold);color:var(--field2);font-weight:600}
.mini .v{font-variant-numeric:tabular-nums;color:var(--on2);font-size:.95rem}
.pfoot{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 20px;font-size:.875rem;color:var(--on2);border-top:1px solid rgba(255,255,255,.18);padding-top:12px}
.pfoot .url{color:var(--on);font-weight:600}
.pbtns{display:flex;gap:10px;flex-wrap:wrap}
.pbtns .btn{background:var(--gold);color:var(--field2);border:0}
.pbtns .btn.ghost{background:transparent;color:var(--on);border:1px solid rgba(255,255,255,.4)}
.btn{font:600 .95rem var(--fb);padding:9px 16px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--ink);cursor:pointer}
main{max-width:760px;margin:auto;padding:28px 20px 64px;display:grid;gap:44px}
.answer{font-size:1.2rem;line-height:1.55;margin:0;text-wrap:pretty}
.updated{font-size:.9rem;color:var(--muted);margin:.6rem 0 0}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0}
.stats div{display:grid;gap:0}
.stats dd{margin:0;font:700 2.1rem/1 var(--fd);color:var(--s1);font-variant-numeric:tabular-nums;order:1}
.stats dt{font-size:.9rem;color:var(--muted);line-height:1.35;order:2;margin-top:4px}
section{display:grid;gap:14px;min-width:0}
h2{font:600 1.85rem/1.1 var(--fd);margin:0;text-wrap:balance}
.lede{margin:0;color:var(--ink2)}
.legend{display:flex;gap:20px;flex-wrap:wrap;font-size:.95rem;color:var(--ink2);margin:0;padding:0;list-style:none}
.legend i{display:inline-block;width:18px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}
.chart{width:100%;height:auto;display:block;overflow:visible}
.chart .grid{stroke:var(--line)}.chart .axis{stroke:var(--muted)}
.chart .tick,.chart .unit{fill:var(--muted);font-family:var(--fb)}
.chart .ln{fill:none;stroke-width:2.5;stroke-linejoin:round}.chart .s1{stroke:var(--s1)}.chart .s2{stroke:var(--s2)}
.chart .s1f{fill:var(--s1)}.chart .s2f{fill:var(--s2)}.chart .dot{stroke:#fff;stroke-width:2}
.chart .lbl{font-family:var(--fb);font-weight:600;fill:var(--ink2)}.chart .xhair{stroke:var(--muted);stroke-dasharray:3 3}.chart .hit{fill:transparent}
.bars .blabel,.bars .bval{fill:var(--ink2);font-family:var(--fb)}.bars rect{fill:var(--bar)}.bars .mine rect{fill:var(--s1)}.bars .mine .blabel{fill:var(--ink);font-weight:600}
.tip{position:absolute;pointer-events:none;background:var(--field);color:#fff;font:400 .875rem/1.45 var(--fb);padding:8px 10px;border-radius:6px;white-space:nowrap;transform:translate(-50%,-112%)}
pre.embed{font:400 .8rem/1.5 ui-monospace,Menlo,monospace;background:var(--band);border-radius:8px;padding:10px;white-space:pre-wrap;word-break:break-all;margin:0}
.btns{display:flex;gap:8px;flex-wrap:wrap}
figure{margin:0}.info{width:100%;height:auto;display:block;border-radius:10px}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.98rem}
caption{text-align:left;font-size:.875rem;color:var(--muted);padding-bottom:8px}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,tbody th{text-align:left}
thead th{font-weight:600;font-size:.875rem;color:var(--ink2);cursor:pointer;border-bottom:2px solid var(--ink)}
thead th[aria-sort=ascending]::after{content:" ↑"}thead th[aria-sort=descending]::after{content:" ↓"}
tbody th{font-weight:600}
.summary p{margin:0 0 1rem}
.ad{height:250px;background:var(--band);border-radius:8px;display:grid;place-items:center;color:var(--muted);font-size:.875rem}
.differ{background:var(--band);border-radius:12px;padding:18px 20px}
.differ dl{margin:0;display:grid;gap:12px}.differ dt{font:700 1.4rem/1.1 var(--fd);font-variant-numeric:tabular-nums}.differ dd{margin:2px 0 0;color:var(--ink2)}
.differ .bud{border-left:4px solid var(--s2);padding-left:12px}.differ small{display:block;color:var(--note);font-size:.85rem;margin-top:4px}
dl.method{display:grid;grid-template-columns:minmax(0,8rem) minmax(0,1fr);gap:8px 18px;margin:0}dl.method dt{color:var(--muted)}dl.method dd{margin:0}
details{border-bottom:1px solid var(--line);padding:12px 0}details summary{font-weight:600;cursor:pointer}details p{margin:.5rem 0 0;color:var(--ink2)}
.siblings{display:flex;flex-wrap:wrap;gap:8px}.siblings a{background:var(--band);border-radius:999px;padding:6px 12px;text-decoration:none;font-size:.95rem}
footer{background:var(--field);color:var(--on2);font-size:.9rem}footer div{max-width:760px;margin:auto;padding:22px 20px;display:grid;gap:6px}footer a{color:var(--on)}
"""


def mini_bars():
    top5 = gsdp_rank[:5]
    vmax = top5[0][0]
    items = "".join(f'<li class="{"me" if s == STATE else ""}"><span class="b" style="--w:{v / vmax * 100:.1f}%">{e(s)}</span>'
                    f'<span class="v">{lakh_crore(v, 1)}</span></li>' for v, s in top5)
    return f'<ol class="mini" aria-label="Five largest state economies, {rank_year}, lakh crore rupees"><li class="cap">Five largest state economies, {rank_year}, ₹ lakh crore</li>{items}</ol>'


def page():
    bn = budget_note()
    items = why_differ_items()
    differ = "".join(f"<div{' class=\"bud\"' if bn and a == bn[0] else ''}><dt>{e(a)}</dt><dd>{e(b)}"
                     + (f"<small>{e(bn[2])}</small>" if bn and a == bn[0] else "") + "</dd></div>" for a, b in items)
    claim = (f"India’s largest state economy: <b>{facts['ratio_next']} times</b> the size of {e(facts['runner_up'])} in {rank_year}" if my_rank == 1
             else f"{facts['rank']} largest state economy in India in {rank_year}")
    info_style = {"bg": "#123f45", "ink": "#ffffff", "muted": "#c9dfe0", "accent": "#f2b035", "hi": "#f2b035", "hi_ink": "#0d3136",
                  "bar": "#2c575d", "bar_ink": "#ffffff", "display": "Khand, sans-serif", "body": "Hind, sans-serif", "num_size": 150}
    return head("", FONTS, CSS, "#123f45") + f'''
<body>
{proto_bar("C, Poster")}
<div class="poster">
  <div class="pin">
    <div class="ptop"><a class="brand" href="#">IndiaInCharts</a>
      <nav aria-label="Topics"><a href="#" aria-current="page">Economy</a><a href="#">Jobs</a><a href="#">Prices</a><a href="#">Education</a><a href="#">Trade</a></nav></div>
    <nav class="crumbs" aria-label="Breadcrumb"><a href="#">Home</a> / <a href="#">Economy</a> / <a href="#">State GDP</a></nav>
    <div class="card">
      <div>
        <h1>GDP of {e(STATE)}, {latest}</h1>
        <p class="num">₹{facts["gsdp_latest_lc"]}</p>
        <p class="unit">lakh crore at current prices</p>
        <p class="claim">{claim}</p>
      </div>
      {mini_bars()}
    </div>
    <div class="pfoot"><span>Source: MoSPI, state accounts, 2011-12 base</span><span class="url">indiaincharts.com{URL_PATH}</span></div>
    <div class="pbtns"><button class="btn" type="button">Download this card</button><button class="btn ghost" type="button">Share on LinkedIn</button><button class="btn ghost" type="button">Share on X</button></div>
  </div>
</div>

<main>
  <section aria-label="Answer">
    <p class="answer">{direct_answer}</p>
    <p class="updated">Data for {latest}. Updated {BUILT.strftime("%-d %B %Y")}.</p>
  </section>

  <dl class="stats">
    <div><dt>Real growth, {latest}</dt><dd>{pct(growth_real[latest])}</dd></div>
    <div><dt>Rank of {n_rank}, {rank_year}</dt><dd>{ordinal(my_rank)}</dd></div>
    <div><dt>Income per person rank</dt><dd>{ordinal(my_pc_rank)}</dd></div>
  </dl>

  <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

  <section aria-labelledby="h-trend">
    <h2 id="h-trend">{e(STATE)}’s GDP since {first}</h2>
    <p class="lede">The gap between the lines is inflation. Real growth is measured on the 2011-12 prices line.</p>
    <ul class="legend"><li><i style="background:var(--s1)"></i>Current prices</li><li><i style="background:var(--s2)"></i>2011-12 prices (real)</li></ul>
    {trend_block()}
    <div class="btns"><button class="btn" type="button" id="embed-btn" aria-expanded="false" aria-controls="embed-code">Embed this chart</button></div>
    <pre class="embed" id="embed-code" hidden>{e(embed)}</pre>
  </section>

  <section aria-labelledby="h-rank">
    <h2 id="h-rank">Largest state economies, {rank_year}</h2>
    <figure>{bars_block()}</figure>
    <p class="lede">GSDP at current prices, ₹ lakh crore. <a href="#">All {n_rank} states and UTs ranked</a></p>
  </section>

  <section aria-labelledby="h-table">
    <h2 id="h-table">{e(STATE)} GSDP by year</h2>
    <div class="tablewrap">{table_html()}</div>
    <div class="btns"><button class="btn" type="button" id="csv-btn">Copy CSV</button><button class="btn" type="button">Download CSV</button></div>
  </section>

  <section aria-labelledby="h-sum" class="summary">
    <h2 id="h-sum">What the numbers show</h2>
    {summary_html()}
  </section>

  <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

  <section aria-labelledby="h-differ" class="differ">
    <h2 id="h-differ">Figures you may see</h2>
    <dl>{differ}</dl>
  </section>

  <section aria-labelledby="h-img">
    <h2 id="h-img">Share images</h2>
    <p class="lede">The card above as an image, in two sizes: 1200×675 for X and link previews, 1080×1350 for LinkedIn and Instagram.</p>
    <figure>{infographic(info_style)}</figure>
    <div class="btns"><button class="btn" type="button">Download 1200×675</button><button class="btn" type="button">Download 1080×1350</button></div>
  </section>

  <section aria-labelledby="h-method">
    <h2 id="h-method">Source and method</h2>
    <dl class="method">{"".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in method_rows)}</dl>
    <p class="lede">{e(credit)} Charts and text: CC BY 4.0.</p>
  </section>

  <section aria-labelledby="h-rel">
    <h2 id="h-rel">Related questions</h2>
    <div>{"".join(f'<details><summary>{e(q)}</summary><p>{e(a)} <a href="{h}">More</a></p></details>' for q, a, h in related_q)}</div>
    <div class="siblings">{"".join(f'<a href="#">GDP of {e(s)}</a>' for s in others)}<a href="#">{e(STATE)} vs Gujarat</a></div>
  </section>
</main>

<footer><div><span>IndiaInCharts turns published government statistics into clear answers. Not affiliated with or endorsed by any government body.</span><span>Charts, infographics and text: CC BY 4.0. Data keeps its original licence. <a href="#">Corrections</a>, <a href="#">Methodology</a>, <a href="#">About</a></span></div></footer>
''' + tail()


if __name__ == "__main__":
    print(write("c-poster.html", page()))
