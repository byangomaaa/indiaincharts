"""Option B, Almanac: a reference-book page. Footnoted answer, the year-by-year ledger high up.

Type: Martel (serif, Devanagari + Latin) for reading, Martel Sans for tables and controls.
Colour: white page, ink blue + ochre series. Light theme only (reads like print).
Desktop: sticky contents column on the left, reading column, notes at the end.
"""
from common import *  # noqa: F403

FONTS = ("https://fonts.googleapis.com/css2?family=Martel:wght@400;700;800"
         "&family=Martel+Sans:wght@400;600;700&display=swap")

CSS = RESP_CSS + """
:root{--bg:#ffffff;--ink:#1a1d24;--ink2:#444b59;--muted:#5b6170;--line:#d9dde3;--band:#f1f4f9;
--s1:#1f4e9c;--s2:#a86b00;--bar:#cfd5df;--note:#7a4a00;--noteb:#fdf3e1;
--fs-serif:"Martel",Georgia,serif;--fs-sans:"Martel Sans",system-ui,sans-serif;color-scheme:light}
*{box-sizing:border-box}
html{-webkit-font-smoothing:antialiased}
body{margin:0;background:var(--bg);color:var(--ink);font:400 1.0625rem/1.75 var(--fs-serif)}
a{color:var(--s1);text-underline-offset:.2em;text-decoration-thickness:from-font}
:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.proto{background:var(--noteb);color:var(--note);font:400 .875rem/1.5 var(--fs-sans);padding:8px 16px;text-align:center}.proto a{color:inherit}
header.site{border-bottom:1px solid var(--line)}
.hbar{max-width:1160px;margin:auto;padding:12px 20px;display:flex;align-items:baseline;gap:24px;flex-wrap:wrap;font-family:var(--fs-sans)}
.brand{font:800 1.3rem/1 var(--fs-serif);color:var(--ink);text-decoration:none}
nav.top{display:flex;gap:18px;font-size:.95rem;overflow-x:auto;scrollbar-width:none}nav.top a{color:var(--ink2);text-decoration:none}nav.top a[aria-current]{color:var(--ink);font-weight:700}
.layout{max-width:1160px;margin:auto;padding:24px 20px 64px;display:grid;grid-template-columns:minmax(0,1fr);gap:32px}
@media (min-width:1000px){.layout{grid-template-columns:220px minmax(0,720px);column-gap:56px}}
.toc{font-family:var(--fs-sans);font-size:.95rem}
.d-toc{display:none}.m-toc{margin-top:14px}
@media (min-width:1000px){.d-toc{display:block;position:sticky;top:20px;align-self:start}.m-toc{display:none}}
.toc summary{cursor:pointer;font-weight:700;padding:8px 0;border-block:1px solid var(--line)}
.toc ol{margin:8px 0 0;padding:0;list-style:none;display:grid;gap:4px}.toc ol a{color:var(--ink2);text-decoration:none}.toc ol a:hover{color:var(--s1)}
.toc .dl{margin-top:16px;display:grid;gap:6px}
article{display:grid;gap:44px;min-width:0}
.crumbs{font:400 .9rem var(--fs-sans);color:var(--muted)}.crumbs a{color:var(--muted)}
h1{font:800 clamp(2.1rem,6vw,3rem)/1.1 var(--fs-serif);margin:.2rem 0 1rem;letter-spacing:-.01em;text-wrap:balance}
.answer{font-size:1.3rem;line-height:1.6;margin:0;text-wrap:pretty}
sup{font:700 .7em var(--fs-sans);line-height:0}sup a{text-decoration:none;padding:0 1px}
.updated{font:400 .9rem/1.5 var(--fs-sans);color:var(--muted);margin:.8rem 0 0}
section{display:grid;gap:14px;min-width:0}
h2{font:800 1.5rem/1.25 var(--fs-serif);margin:0;text-wrap:balance}
.lede{margin:0;color:var(--ink2)}
.ledger{overflow-x:auto}
table{border-collapse:collapse;width:100%;font:400 .95rem/1.4 var(--fs-sans);font-variant-numeric:tabular-nums}
caption{caption-side:bottom;text-align:left;font-size:.85rem;color:var(--muted);padding-top:8px}
thead th,thead td{background:var(--band);}thead th{font-weight:700;font-size:.85rem;color:var(--ink2);cursor:pointer;vertical-align:bottom}
thead th[aria-sort=ascending]::after{content:" ↑"}thead th[aria-sort=descending]::after{content:" ↓"}
th,td{padding:7px 8px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,tbody th{text-align:left}
tbody th{font-weight:700}
tbody tr:first-child{background:#f7f9fd}tbody tr:first-child th,tbody tr:first-child td{font-weight:700}
td.spark{width:14%;min-width:56px;padding-left:2px;padding-right:12px}td.spark span{display:block;height:9px;border-radius:0 3px 3px 0;background:var(--s1);width:var(--w)}
.btns{display:flex;gap:8px;flex-wrap:wrap;font-family:var(--fs-sans)}
.btn{font:600 .9rem var(--fs-sans);padding:8px 14px;border-radius:4px;border:1px solid var(--line);background:#fff;color:var(--ink);cursor:pointer}
.btn.primary{background:var(--s1);border-color:var(--s1);color:#fff}
.legend{display:flex;gap:20px;flex-wrap:wrap;font:400 .9rem var(--fs-sans);color:var(--ink2);margin:0;padding:0;list-style:none}
.legend i{display:inline-block;width:18px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}
.chart{width:100%;height:auto;display:block;overflow:visible}
.chart .grid{stroke:var(--line)}.chart .axis{stroke:var(--muted)}
.chart .tick,.chart .unit{fill:var(--muted);font-family:var(--fs-sans)}
.chart .ln{fill:none;stroke-width:2.5;stroke-linejoin:round}.chart .s1{stroke:var(--s1)}.chart .s2{stroke:var(--s2)}
.chart .s1f{fill:var(--s1)}.chart .s2f{fill:var(--s2)}.chart .dot{stroke:#fff;stroke-width:2}
.chart .lbl{font-family:var(--fs-sans);font-weight:700;fill:var(--ink2)}.chart .xhair{stroke:var(--muted);stroke-dasharray:3 3}.chart .hit{fill:transparent}
.bars .blabel,.bars .bval{fill:var(--ink2);font-family:var(--fs-sans)}.bars rect{fill:var(--bar)}.bars .mine rect{fill:var(--s1)}.bars .mine .blabel{fill:var(--ink);font-weight:700}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:#fff;font:400 .85rem/1.45 var(--fs-sans);padding:8px 10px;border-radius:4px;white-space:nowrap;transform:translate(-50%,-112%)}
pre.embed{font:400 .8rem/1.5 ui-monospace,Menlo,monospace;background:var(--band);padding:10px;white-space:pre-wrap;word-break:break-all;margin:0}
figure{margin:0}.info{width:100%;height:auto;display:block;border:1px solid var(--line)}
.summary p{margin:0 0 1rem;max-width:66ch;text-wrap:pretty}
.ad{height:250px;background:var(--band);display:grid;place-items:center;color:var(--muted);font:400 .85rem var(--fs-sans)}
.aside{background:var(--band);padding:18px 20px;display:grid;gap:10px}
.aside dl{margin:0;display:grid;grid-template-columns:minmax(0,11rem) minmax(0,1fr);gap:8px 16px;font-size:.98rem}
.aside dt{font:700 1rem/1.5 var(--fs-sans);font-variant-numeric:tabular-nums}.aside dd{margin:0;color:var(--ink2)}
@media (max-width:560px){.aside dl{grid-template-columns:minmax(0,1fr)}.aside dd{margin-bottom:6px}}
.budget{border-left:4px solid var(--s2);padding:4px 0 4px 16px;display:grid;gap:4px}
.budget .v{font:700 1.4rem/1.2 var(--fs-serif)}.budget p{margin:0}.budget small{font:400 .85rem/1.5 var(--fs-sans);color:var(--note)}
ol.notes{margin:0;padding-left:1.4rem;display:grid;gap:8px;font-size:.98rem}ol.notes li::marker{font:700 .9rem var(--fs-sans);color:var(--s1)}
ol.notes li:target{background:var(--noteb)}
dl.method{display:grid;grid-template-columns:minmax(0,8rem) minmax(0,1fr);gap:6px 18px;margin:0;font-size:.98rem}dl.method dt{font:700 .9rem/1.9 var(--fs-sans);color:var(--muted)}dl.method dd{margin:0}
.faq dt{font-weight:700;margin-top:10px}.faq dd{margin:0;color:var(--ink2)}
.siblings{display:flex;flex-wrap:wrap;gap:6px 18px;font-family:var(--fs-sans)}
footer{border-top:1px solid var(--line);font:400 .9rem/1.6 var(--fs-sans);color:var(--muted)}
footer .hbar{display:grid;gap:4px;padding-block:20px}
"""


def page():
    bn = budget_note()
    differ = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in why_differ_items())
    answer = (f"{STATE}’s gross state domestic product was <strong>₹{facts['gsdp_latest_lc']} lakh crore</strong> in {latest} "
              f"at current prices<sup><a href=\"#n1\" aria-label=\"Note 1\">1</a></sup>, "
              + ("the largest of any state or union territory" if my_rank == 1 else f"{facts['rank']} among states and union territories")
              + f"<sup><a href=\"#n2\" aria-label=\"Note 2\">2</a></sup>. Income per person was ₹{facts['pc_latest']}"
              f"<sup><a href=\"#n3\" aria-label=\"Note 3\">3</a></sup>.")
    info_style = {"bg": "#ffffff", "ink": "#1a1d24", "muted": "#5b6170", "accent": "#1f4e9c", "hi": "#1f4e9c", "hi_ink": "#ffffff",
                  "bar": "#e3e8f0", "bar_ink": "#1a1d24", "display": "Martel, Georgia, serif", "body": "Martel Sans, sans-serif",
                  "deco": '<rect x="0" y="0" width="1200" height="6" fill="#1f4e9c"/><rect x="64" y="560" width="1072" height="1" fill="#d9dde3"/>'}
    toc = [("ledger", "Year by year"), ("trend", f"Trend since {first}"), ("share", "Share the answer"), ("rank", "Rank among states"),
           ("summary", "What the numbers show"), ("differ", "Figures you may see"), ("notes", "Notes and sources"), ("related", "Related questions")]
    toc_items = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in toc)
    return head("", FONTS, CSS, "#ffffff") + f'''
<body>
{proto_bar("B, Almanac")}
<header class="site"><div class="hbar"><a class="brand" href="#">IndiaInCharts</a>
<nav class="top" aria-label="Topics"><a href="#" aria-current="page">Economy</a><a href="#">Jobs</a><a href="#">Prices</a><a href="#">Education</a><a href="#">Trade</a></nav></div></header>

<div class="layout">
  <aside class="toc d-toc" aria-label="Contents">
    <ol>{toc_items}</ol>
    <div class="dl"><a href="#">Download CSV</a><a href="#">Download image</a></div></aside>

  <article>
    <header>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="#">Home</a> / <a href="#">Economy</a> / <a href="#">State GDP</a></nav>
      <h1>GDP of {e(STATE)}</h1>
      <p class="answer">{answer}</p>
      <p class="updated">Figures for {latest}, published by MoSPI. Page checked {BUILT.strftime("%-d %B %Y")}.</p>
      <details class="toc m-toc"><summary>Contents</summary><ol>{toc_items}</ol></details>
    </header>

    <section aria-labelledby="ledger">
      <h2 id="ledger">{e(STATE)}, year by year</h2>
      <div class="ledger">{table_html(spark=True)}</div>
      <div class="btns"><button class="btn" type="button" id="csv-btn">Copy CSV</button><button class="btn" type="button">Download CSV</button></div>
    </section>

    <section aria-labelledby="trend">
      <h2 id="trend">Trend since {first}</h2>
      <p class="lede">The gap between the lines is inflation; real growth is measured on the 2011-12 prices line.</p>
      <ul class="legend"><li><i style="background:var(--s1)"></i>Current prices</li><li><i style="background:var(--s2)"></i>2011-12 prices (real)</li></ul>
      {trend_block()}
      <div class="btns"><button class="btn" type="button" id="embed-btn" aria-expanded="false" aria-controls="embed-code">Embed this chart</button></div>
      <pre class="embed" id="embed-code" hidden>{e(embed)}</pre>
    </section>

    <section aria-labelledby="share">
      <h2 id="share">Share the answer</h2>
      <figure>{infographic(info_style)}</figure>
      <div class="btns"><button class="btn primary" type="button">Download image</button><button class="btn" type="button">Portrait for LinkedIn</button><button class="btn" type="button">Share on X</button></div>
    </section>

    <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

    <section aria-labelledby="rank">
      <h2 id="rank">Largest state economies, {rank_year}</h2>
      <figure>{bars_block()}</figure>
      <p class="lede">GSDP at current prices, ₹ lakh crore. {e(STATE)} is {ordinal(my_rank)} of {n_rank} by size and {ordinal(my_pc_rank)} by income per person. <a href="#">All states ranked</a></p>
    </section>

    <section aria-labelledby="summary" class="summary">
      <h2 id="summary">What the numbers show</h2>
      {summary_html()}
    </section>

    <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

    <section aria-labelledby="differ" class="aside">
      <h2 id="differ">Figures you may see</h2>
      <dl>{differ}</dl>
      {f'<div class="budget"><span class="v">{e(bn[0])}, budget projection</span><p>{e(bn[1])}</p><small>{e(bn[2])}</small></div>' if bn else ""}
    </section>

    <section aria-labelledby="notes">
      <h2 id="notes">Notes and sources</h2>
      <ol class="notes">
        <li id="n1">Gross state domestic product at current prices, base 2011-12. MoSPI, eSankhyiki: National Accounts Statistics, state series (fetched {FETCHED}).</li>
        <li id="n2">Rank among the {n_rank} states and UTs with figures for {rank_year}, the latest year in which all of them report. {latest} has {latest_reporting} so far.</li>
        <li id="n3">Per-capita net state domestic product at current prices, {latest}.</li>
      </ol>
      <dl class="method">{"".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in method_rows)}</dl>
      <p class="lede">{e(credit)} Charts and text: CC BY 4.0.</p>
    </section>

    <section aria-labelledby="related">
      <h2 id="related">Related questions</h2>
      <dl class="faq">{"".join(f'<dt>{e(q)}</dt><dd>{e(a)} <a href="{h}">More</a></dd>' for q, a, h in related_q)}</dl>
      <div class="siblings">{"".join(f'<a href="#">GDP of {e(s)}</a>' for s in others)}<a href="#">{e(STATE)} vs Gujarat</a></div>
    </section>
  </article>
</div>

<footer><div class="hbar"><span>IndiaInCharts turns published government statistics into clear answers. Not affiliated with or endorsed by any government body.</span><span>Charts, infographics and text: CC BY 4.0. Data keeps its original licence. <a href="#">Corrections</a>, <a href="#">Methodology</a>, <a href="#">About</a></span></div></footer>
''' + tail()


if __name__ == "__main__":
    print(write("b-almanac.html", page()))
