"""Option D, Pocket: phone-first and fastest. No web fonts; the answer card and a Trend/Rank/Table
switcher (CSS only, no script) fit the first two screens; share actions sit in a bar at the bottom.

Type: the phone's own system font (San Francisco on iPhone, Roboto on Android), tabular figures.
Colour: neutral greys, blue + orange series (validated light and dark). Light and dark themes.
"""
from common import *  # noqa: F403

CSS = RESP_CSS + """
:root{--bg:#f2f3f5;--surface:#ffffff;--ink:#16181d;--ink2:#444a55;--muted:#5d6470;--line:#e2e4e8;
--s1:#2457c5;--s2:#d9480f;--bar:#d5d9e0;--soft:#eef2fb;--note:#8a4b00;--noteb:#fff3e0;
--f:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f1115;--surface:#17191e;--ink:#eceef2;--ink2:#c3c7cf;--muted:#9aa1ad;--line:#2a2e36;--s1:#6b93f0;--s2:#e46d36;--bar:#333944;--soft:#1c2333;--note:#f5c27a;--noteb:#2a2114;color-scheme:dark}}
:root[data-theme=dark]{--bg:#0f1115;--surface:#17191e;--ink:#eceef2;--ink2:#c3c7cf;--muted:#9aa1ad;--line:#2a2e36;--s1:#6b93f0;--s2:#e46d36;--bar:#333944;--soft:#1c2333;--note:#f5c27a;--noteb:#2a2114;color-scheme:dark}
*{box-sizing:border-box}
html{-webkit-font-smoothing:antialiased}
body{margin:0;background:var(--bg);color:var(--ink);font:400 1rem/1.55 var(--f);padding-bottom:calc(76px + env(safe-area-inset-bottom))}
@media (min-width:720px){body{padding-bottom:0}}
a{color:var(--s1)}
:focus-visible{outline:2px solid var(--s1);outline-offset:2px;border-radius:4px}
.proto{background:var(--noteb);color:var(--note);font-size:.85rem;padding:8px 16px;text-align:center}.proto a{color:inherit}
header.site{background:var(--surface);border-bottom:1px solid var(--line)}
.hrow{max-width:640px;margin:auto;padding:10px 16px 0;display:flex;align-items:center;gap:12px}
.brand{font-weight:800;font-size:1.15rem;color:var(--ink);text-decoration:none;letter-spacing:-.02em}
#theme-toggle{margin-left:auto;font:500 .85rem var(--f);background:var(--bg);border:0;border-radius:999px;padding:6px 12px;color:var(--ink2);cursor:pointer}
.chips{max-width:640px;margin:auto;padding:10px 16px;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}
.chips a{flex:none;padding:6px 12px;border-radius:999px;background:var(--bg);color:var(--ink2);text-decoration:none;font-size:.9rem}
.chips a[aria-current]{background:var(--ink);color:var(--surface);font-weight:600}
main{max-width:640px;margin:auto;padding:14px 12px 40px;display:grid;gap:14px}
.card{background:var(--surface);border-radius:16px;padding:18px 16px;display:grid;gap:12px;min-width:0}
.crumbs{font-size:.85rem;color:var(--muted)}.crumbs a{color:var(--muted)}
h1{font-size:1.35rem;line-height:1.2;margin:0;font-weight:700;letter-spacing:-.01em}
.big{font-size:3.4rem;line-height:1;font-weight:800;letter-spacing:-.03em;margin:0;font-variant-numeric:tabular-nums}
.big small{display:block;font-size:1rem;font-weight:500;letter-spacing:0;color:var(--ink2);margin-top:6px}
.answer{margin:0;color:var(--ink2)}
.trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:0;border-top:1px solid var(--line);padding-top:12px}
.trio div{display:grid;padding-right:8px}.trio div+div{border-left:1px solid var(--line);padding-left:12px}
.trio dd{margin:0;font-size:1.35rem;font-weight:700;font-variant-numeric:tabular-nums;order:1}
.trio dt{font-size:.8rem;line-height:1.3;color:var(--muted);order:2}
.updated{font-size:.8rem;color:var(--muted);margin:0}
.views{display:grid;gap:12px}
.views>input{position:absolute;opacity:0;pointer-events:none}
.seg{display:grid;grid-template-columns:repeat(3,1fr);background:var(--bg);border-radius:10px;padding:3px}
.seg label{text-align:center;padding:8px 0;border-radius:8px;font-weight:600;font-size:.95rem;color:var(--ink2);cursor:pointer}
#v1:checked~.seg label[for=v1],#v2:checked~.seg label[for=v2],#v3:checked~.seg label[for=v3]{background:var(--surface);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.12)}
#v1:focus-visible~.seg label[for=v1],#v2:focus-visible~.seg label[for=v2],#v3:focus-visible~.seg label[for=v3]{outline:2px solid var(--s1)}
.panel{display:none;min-width:0}
#v1:checked~.p1,#v2:checked~.p2,#v3:checked~.p3{display:grid;gap:10px}
h2{font-size:1.15rem;line-height:1.3;margin:0;font-weight:700}
.panel h2{font-size:1rem}
.lede{margin:0;color:var(--ink2);font-size:.95rem}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:.9rem;color:var(--ink2);margin:0;padding:0;list-style:none}
.legend i{display:inline-block;width:16px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}
.chart{width:100%;height:auto;display:block;overflow:visible}
.chart .grid{stroke:var(--line)}.chart .axis{stroke:var(--muted)}
.chart .tick,.chart .unit{fill:var(--muted);font-family:var(--f)}
.chart .ln{fill:none;stroke-width:2.5;stroke-linejoin:round}.chart .s1{stroke:var(--s1)}.chart .s2{stroke:var(--s2)}
.chart .s1f{fill:var(--s1)}.chart .s2f{fill:var(--s2)}.chart .dot{stroke:var(--surface);stroke-width:2}
.chart .lbl{font-family:var(--f);font-weight:600;fill:var(--ink2)}.chart .xhair{stroke:var(--muted);stroke-dasharray:3 3}.chart .hit{fill:transparent}
.bars .blabel,.bars .bval{fill:var(--ink2);font-family:var(--f)}.bars rect{fill:var(--bar)}.bars .mine rect{fill:var(--s1)}.bars .mine .blabel{fill:var(--ink);font-weight:700}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--surface);font:400 .85rem/1.45 var(--f);padding:8px 10px;border-radius:8px;white-space:nowrap;transform:translate(-50%,-112%)}
.row{display:flex;gap:8px;flex-wrap:wrap}
.btn{font:600 .9rem var(--f);padding:9px 14px;border-radius:999px;border:0;background:var(--bg);color:var(--ink);cursor:pointer}
.btn.primary{background:var(--s1);color:var(--surface)}
pre.embed{font:400 .78rem/1.5 ui-monospace,Menlo,monospace;background:var(--bg);border-radius:8px;padding:10px;white-space:pre-wrap;word-break:break-all;margin:0}
.tablewrap{overflow-x:auto;margin-inline:-16px;padding-inline:16px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.92rem}
caption{text-align:left;font-size:.8rem;color:var(--muted);padding-bottom:6px}
th,td{padding:8px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}
th:first-child,tbody th{text-align:left;position:sticky;left:0;background:var(--surface)}
thead th{font-weight:600;font-size:.8rem;color:var(--muted);cursor:pointer}
thead th[aria-sort=ascending]::after{content:" ↑"}thead th[aria-sort=descending]::after{content:" ↓"}
.summary p{margin:0}
.ad{height:250px;border-radius:16px;background:var(--surface);display:grid;place-items:center;color:var(--muted);font-size:.85rem;border:1px dashed var(--line)}
.differ{margin:0;display:grid;gap:10px}.differ dt{font-weight:700;font-variant-numeric:tabular-nums}.differ dd{margin:0;color:var(--ink2);font-size:.92rem}
.budget{background:var(--soft);border-radius:12px;padding:12px 14px;display:grid;gap:4px}.budget b{font-size:1.2rem}.budget p{margin:0;font-size:.92rem;color:var(--ink2)}.budget small{color:var(--note)}
figure{margin:0}.info{width:100%;height:auto;display:block;border-radius:10px}
details.card{padding:0}details.card summary{padding:16px;font-weight:700;cursor:pointer;list-style:none;display:flex;justify-content:space-between}
details.card summary::after{content:"+";color:var(--muted);font-weight:400}details.card[open] summary::after{content:"−"}
details.card .in{padding:0 16px 16px;display:grid;gap:10px}
dl.method{display:grid;grid-template-columns:minmax(0,6.5rem) minmax(0,1fr);gap:6px 12px;margin:0;font-size:.92rem}dl.method dt{color:var(--muted)}dl.method dd{margin:0}
.faq{display:grid;gap:12px}.faq p{margin:0;font-size:.92rem;color:var(--ink2)}.faq b{display:block;color:var(--ink)}
.siblings{display:flex;gap:8px;flex-wrap:wrap}.siblings a{background:var(--bg);border-radius:999px;padding:6px 12px;font-size:.9rem;text-decoration:none}
.dock{position:fixed;left:0;right:0;bottom:0;background:var(--surface);border-top:1px solid var(--line);padding:10px 12px calc(10px + env(safe-area-inset-bottom));display:grid;grid-template-columns:repeat(3,1fr);gap:8px;z-index:5}
.dock .btn{width:100%}
@media (min-width:720px){.dock{display:none}}
footer{max-width:640px;margin:auto;padding:8px 16px 28px;color:var(--muted);font-size:.82rem;display:grid;gap:6px}
"""


def page():
    bn = budget_note()
    differ = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in why_differ_items() if not (bn and a == bn[0]))
    info_style = {"bg": "#ffffff", "ink": "#16181d", "muted": "#5d6470", "accent": "#2457c5", "hi": "#2457c5", "hi_ink": "#ffffff",
                  "bar": "#e6e9ee", "bar_ink": "#16181d", "display": "system-ui, sans-serif", "body": "system-ui, sans-serif"}
    return head("", None, CSS, "#ffffff") + f'''
<body>
{proto_bar("D, Pocket")}
<header class="site">
  <div class="hrow"><a class="brand" href="#">IndiaInCharts</a><button type="button" id="theme-toggle">Dark theme</button></div>
  <nav class="chips" aria-label="Topics"><a href="#" aria-current="page">Economy</a><a href="#">Jobs</a><a href="#">Prices</a><a href="#">Education</a><a href="#">Energy</a><a href="#">Trade</a></nav>
</header>

<main>
  <section class="card" aria-labelledby="h1">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="#">Economy</a> › <a href="#">State GDP</a></nav>
    <h1 id="h1">GDP of {e(STATE)}</h1>
    <p class="big">₹{facts["gsdp_latest_lc"]}<small>lakh crore in {latest}, current prices</small></p>
    <p class="answer">{direct_answer}</p>
    <dl class="trio">
      <div><dt>Real growth</dt><dd>{pct(growth_real[latest])}</dd></div>
      <div><dt>Rank of {n_rank}, {rank_year}</dt><dd>{ordinal(my_rank)}</dd></div>
      <div><dt>Per person</dt><dd>₹{pc_cur[latest] / 1e5:.2f} L</dd></div>
    </dl>
    <p class="updated">Data for {latest}. Updated {BUILT.strftime("%-d %b %Y")}. Source: MoSPI.</p>
  </section>

  <section class="card views" aria-label="Charts and table">
    <input type="radio" name="view" id="v1" checked><input type="radio" name="view" id="v2"><input type="radio" name="view" id="v3">
    <div class="seg"><label for="v1">Trend</label><label for="v2">Rank</label><label for="v3">Table</label></div>
    <div class="panel p1">
      <h2>{e(STATE)}’s GDP since {first}</h2>
      <ul class="legend"><li><i style="background:var(--s1)"></i>Current prices</li><li><i style="background:var(--s2)"></i>2011-12 prices</li></ul>
      {trend_block()}
      <p class="lede">The gap between the lines is inflation.</p>
      <div class="row"><button class="btn" type="button" id="embed-btn" aria-expanded="false" aria-controls="embed-code">Embed</button></div>
      <pre class="embed" id="embed-code" hidden>{e(embed)}</pre>
    </div>
    <div class="panel p2">
      <h2>Largest state economies, {rank_year}</h2>
      <figure>{bars_block()}</figure>
      <p class="lede">₹ lakh crore, current prices. <a href="#">All {n_rank} ranked</a></p>
    </div>
    <div class="panel p3">
      <h2>{e(STATE)} GSDP by year</h2>
      <div class="tablewrap">{table_html()}</div>
      <div class="row"><button class="btn" type="button" id="csv-btn">Copy CSV</button><button class="btn" type="button">Download CSV</button></div>
    </div>
  </section>

  <section class="card summary" aria-labelledby="h-sum">
    <h2 id="h-sum">What the numbers show</h2>
    {summary_html()}
  </section>

  <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

  <section class="card" aria-labelledby="h-differ">
    <h2 id="h-differ">Figures you may see</h2>
    {f'<div class="budget"><b>{e(bn[0])} for {BUDGET["year"]}</b><p>{e(bn[1])}</p><small>{e(bn[2])}</small></div>' if bn else ""}
    <dl class="differ">{differ}</dl>
  </section>

  <section class="card" aria-labelledby="h-share">
    <h2 id="h-share">Share image</h2>
    <figure>{infographic(info_style)}</figure>
    <div class="row"><button class="btn primary" type="button">Download</button><button class="btn" type="button">Portrait size</button></div>
  </section>

  <div class="ad" aria-hidden="true">Advertisement (reserved 250 px)</div>

  <details class="card"><summary>Source and method</summary><div class="in">
    <dl class="method">{"".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in method_rows)}</dl>
    <p class="lede">{e(credit)} Charts and text: CC BY 4.0.</p></div></details>

  <section class="card" aria-labelledby="h-rel">
    <h2 id="h-rel">Related questions</h2>
    <div class="faq">{"".join(f'<p><b>{e(q)}</b>{e(a)} <a href="{h}">More</a></p>' for q, a, h in related_q)}</div>
    <div class="siblings">{"".join(f'<a href="#">GDP of {e(s)}</a>' for s in others)}</div>
  </section>
</main>

<footer><span>IndiaInCharts turns published government statistics into clear answers. Not affiliated with or endorsed by any government body.</span><span>Charts and text: CC BY 4.0. <a href="#">Corrections</a>, <a href="#">Methodology</a>, <a href="#">About</a></span></footer>

<div class="dock" role="toolbar" aria-label="Share"><button class="btn primary" type="button">Share</button><button class="btn" type="button">Image</button><button class="btn" type="button">CSV</button></div>
''' + tail()


if __name__ == "__main__":
    print(write("d-pocket.html", page()))
