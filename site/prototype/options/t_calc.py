"""Inflation calculator page on the Atlas shell (spec 2026-12-17, "Page 2").

  python3 t_calc.py        writes inflation-calculator.html and prints its size

The default result and the table are rendered here from cpi_model; calc.js only recalculates.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *  # noqa: F403,E402

from atlas_shell import ATLAS_CSS, PAGES, page_shell  # noqa: E402
from textstd import source_line, notes_html, method_html, citation, csv_credit  # noqa: E402
import cpi_model  # noqa: E402

PATH = "/tools/inflation-calculator/"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

CALC_CSS = """.page .hero.ctool{grid-template-columns:minmax(0,1fr);grid-template-areas:"text"}
.ccard{border:1px solid var(--line);border-radius:8px;padding:16px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:12px}
@media (min-width:760px){.ccard{grid-template-columns:minmax(0,1fr) minmax(0,2.2fr) minmax(0,1fr)}}
.ccard .f{display:grid;gap:4px;min-width:0}.ccard label{font-size:.875rem;color:var(--muted)}
.ccard input,.ccard select{height:44px;width:100%;min-width:0;font:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:0 10px}
.ccard select:disabled{color:var(--muted)}
.ccard .dates{grid-column:1/-1;grid-row:2;display:grid;grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr);gap:8px;align-items:end;min-width:0}
@media (min-width:760px){.ccard .dates{grid-column:2;grid-row:1}}
.ccard .swap{all:unset;box-sizing:border-box;width:44px;height:44px;display:grid;place-items:center;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink);cursor:pointer;font-size:1.25rem;line-height:1}
.ccard .swap:hover{background:var(--surface)}.ccard .swap:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.ccard .out{grid-column:1/-1;border-top:1px solid var(--line);padding-top:12px;min-height:6.5rem}
.cres{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;margin:0}
.cres output{font:700 1.9rem/1.15 var(--fd);overflow-wrap:anywhere}@media (min-width:760px){.cres output{font-size:2.4rem}.ccard .out{min-height:5.2rem}}
.crate{margin:0;color:var(--ink2);font-size:.95rem;min-height:1.5em}
.cerr{margin:0;color:var(--s1);font-weight:600}.cerr[hidden]{display:none}
"""


def inr(v, places=2):
    """Indian digit grouping (1,00,000.00), as the script's en-IN formatting."""
    s = f"{abs(v):.{places}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        whole = ",".join(([head] if head else []) + parts + [tail])
    return ("-" if v < 0 else "") + whole + (f".{frac}" if places else "")


def month_label(k, long=False):
    return f"{(LONG if long else MON)[int(k[5:7]) - 1]} {k[:4]}"


def value_chart(points, W, H, L, R, T, B, fs, idp):
    """Line of what Rs 100 from the first year is worth in each later year's prices. points: [(year, value)]."""
    n = len(points)
    ymax = nice_max(max(v for _, v in points))
    stepv, ticks = nice_step(ymax)
    x = lambda i: L + i * (W - L - R) / (n - 1)
    yv = lambda v: T + (H - T - B) * (1 - v / ymax)
    grid = "".join(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{yv(k * stepv):.1f}" y2="{yv(k * stepv):.1f}"/>'
                   f'<text class="tick" x="{L - 8}" y="{yv(k * stepv) + 4:.1f}" text-anchor="end">{k * stepv:g}</text>' for k in range(ticks + 1))
    span = n - 1
    step = next((d for d in range(2 if W > 500 else 4, span + 1) if span % d == 0), span)
    xt = "".join(f'<text class="tick" x="{x(i):.1f}" y="{H - B + 20}" text-anchor="middle">{y}</text>' for i, (y, _) in enumerate(points) if i % step == 0)
    path = "M" + " L".join(f"{x(i):.1f},{yv(v):.1f}" for i, (_, v) in enumerate(points))
    xe, last = x(n - 1), points[-1][1]
    return (f'<svg viewBox="0 0 {W} {H}" class="chart line" role="img" aria-labelledby="tt-{idp} td-{idp}" data-w="{W}" style="--fs:{fs}px">'
            f'<title id="tt-{idp}">Value of ₹100 from {points[0][0]}, by year</title>'
            f'<desc id="td-{idp}">Line chart in rupees. ₹100 in {points[0][0]} equals ₹{inr(last)} in {points[-1][0]} prices.</desc>'
            f'{grid}<line class="axis" x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}"/>{xt}'
            f'<text class="unit" x="{L}" y="{T - 8}">₹, annual average prices</text><text class="wm" x="{L + 10}" y="{T + 18}">IndiaInCharts</text>'
            f'<path class="ln s1" d="{path}"/><circle class="dot s1f" cx="{xe:.1f}" cy="{yv(last):.1f}" r="4"/>'
            f'<text class="lbl" x="{xe + 10:.1f}" y="{yv(last) + 4:.1f}"><tspan class="lv">₹{inr(last, 0)}</tspan></text></svg>')


def build():
    s = cpi_model.load()
    with open(cpi_model.DATA) as fh:
        fetched = json.load(fh)["fetched"]
    latest, first_year = s["latest"], int(s["first"][:4])
    years = sorted(s["years"])
    last_year = years[-1]
    lm, lml = month_label(latest), month_label(latest, True)
    r = cpi_model.convert(s, 100, str(first_year), latest)
    rate = (r["annual_rate"] + 0.0) if r["annual_rate"] is not None else None
    rate_txt = "" if rate is None else f"Average inflation {rate:.1f}% a year"

    opts = [(str(y), str(y)) for y in years] + [(k, month_label(k)) for k in s["months"] if k[:4] == latest[:4]]
    opt_html = lambda sel: "".join(f'<option value="{v}"{" selected" if v == sel else ""}>{t}</option>' for v, t in opts)
    src = source_line("MoSPI", "Consumer Price Index, all-India, Combined, General index", "2012=100", f"fetched {fetched}")

    hero_html = f'''  <div class="hero ctool">
    <div class="htext">
      %%CRUMBS%%
      <h1>Inflation calculator</h1>
      <form id="calc" class="ccard" onsubmit="return false">
        <div class="f"><label for="c-amount">Amount (₹)</label><input id="c-amount" inputmode="decimal" value="100" autocomplete="off"></div>
        <div class="dates">
          <div class="f"><label for="c-from">From</label><select id="c-from">{opt_html(str(first_year))}</select></div>
          <button type="button" class="swap" id="c-swap" aria-label="Swap dates"><span aria-hidden="true">↔</span></button>
          <div class="f"><label for="c-to">To</label><select id="c-to">{opt_html(latest)}</select></div>
        </div>
        <div class="f idx"><label for="c-index">Index</label><select id="c-index" disabled><option>CPI (MoSPI)</option></select></div>
        <div class="out">
          <p class="cres"><span id="c-lead">₹100 in {first_year} =</span> <output id="c-result">₹{inr(r["value"])}</output> <span id="c-when">in {lm}</span></p>
          <p id="c-rate" class="crate">{rate_txt}</p>
          <p class="cerr" role="alert" hidden></p>
        </div>
      </form>
    </div>
  </div>'''

    pts = [(str(y), cpi_model.convert(s, 100, str(first_year), str(y))["value"]) if y > first_year else (str(y), 100.0) for y in years]
    ctitle = f"₹100 in {first_year} is worth ₹{inr(pts[-1][1], 0)} in {last_year} prices"  # the chart's own last point, as its end label
    csub = f"Annual average prices, {first_year}–{last_year}."
    ccap = f"Data: {first_year} to {last_year}. Source: MoSPI."
    chart_share = share_bar("chart", "this chart", ctitle, csub, link_path=PATH, source=src)
    chart = (f'<div class="chartbox m">{value_chart(pts, 400, 300, 40, 56, 22, 34, 12, "m")}</div>'
             f'<div class="chartbox d">{value_chart(pts, 720, 340, 56, 72, 24, 40, 13, "d")}</div>'
             f'<p class="cap">{e(ccap)}</p>')

    rows = cpi_model.decade_rows(s, latest)
    tbody = "".join(f'<tr><th scope="row">{y}</th><td>₹{inr(v)}</td></tr>' for y, v in rows)
    t_html = (f'<table id="data-table"><caption>₹100 in each year, in {e(lm)} prices. Data: {first_year} to {e(lm)}. Source: MoSPI.</caption>'
              f'<thead><tr><th scope="col" tabindex="0">Year</th><th scope="col" tabindex="0">Value in {e(lm)} (₹)</th></tr></thead>'
              f'<tbody>{tbody}</tbody></table>')
    csv = ("year,value_of_100_rupees_in_latest_prices\n" + "".join(f"{y},{v:.2f}\n" for y, v in rows)
           + csv_credit([src], PATH))

    updated = BUILT.strftime("%-d %B %Y")
    notes = ["Annual figures use the average of the twelve monthly indices.", f"Results use the latest month, {lm}."]
    method = [("Index", "Consumer Price Index, all-India, Combined (rural and urban), General index."),
              ("Coverage", f"January {first_year} to {lml}."),
              ("Base", "2012=100, as served by the MoSPI API."),
              ("Averages", "An annual figure is the average of the twelve monthly indices. A year with fewer than twelve months is not offered."),
              ("Updated", updated), ("Next update", "Each new month is added after MoSPI publishes it.")]
    cite = citation("Inflation calculator", PATH, BUILT.year, updated, "MoSPI")
    credit_line = f"{src} Chart: IndiaInCharts, CC BY 4.0."

    main_html = f'''    <section aria-labelledby="h-chart" id="chart">
      <h2 id="h-chart">Value of ₹100 from {first_year}, by year</h2>
      <figure class="shot">{chart}
      {chart_share}</figure>
    </section>

    {ad_slot("in")}

    <section aria-labelledby="h-table" id="table">
      <h2 id="h-table">₹100 in earlier years, in {e(lm)} prices</h2>
      <div class="shot">
      <div class="tablewrap"><div class="tablescroll">{t_html}</div></div>
      {share_bar("table", "this table", f"₹100 in earlier years, in {lm} prices", f"Consumer Price Index, all-India, {first_year} onward.", ("csv", "csvdl"), link_path=PATH + "#table", source=src)}</div>
      {notes_html(notes)}
    </section>

    <section aria-labelledby="h-method" id="method">
      <h2 id="h-method">Source and method</h2>
      {method_html(method)}
      <p class="credit">{e(credit_line)}</p>
      <div class="cite"><p class="cl">Cite</p><p>{e(cite)}</p>
        <div><button type="button" class="tl" data-act="copy" data-text="{e(cite)}">Copy citation</button></div></div>
    </section>'''

    title = f"Inflation calculator (rupee): value of money from {first_year} to {lm}"
    desc = (f"Convert an amount in rupees between any two dates from {first_year} to {lm}, using the all-India Consumer Price Index "
            f"from MoSPI. ₹100 in {first_year} equals ₹{inr(r['value'])} in {lm}.")
    url = f"https://indiaincharts.com{PATH}"
    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Dataset", "name": title, "description": desc,
         "creator": {"@type": "Organization", "name": "Ministry of Statistics and Programme Implementation (MoSPI)"},
         "spatialCoverage": {"@type": "Place", "name": "India"}, "isAccessibleForFree": True,
         "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{url}data.csv"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://indiaincharts.com/"},
            {"@type": "ListItem", "position": 2, "name": "Tools", "item": "https://indiaincharts.com/tools/"},
            {"@type": "ListItem", "position": 3, "name": "Inflation calculator", "item": url}]}]}
    meta = dict(title=title, description=desc, path=PATH, og_title=title, og_description=desc,
                og_image=f"https://media.indiaincharts.com{PATH}card-1200x675.png", og_alt=ctitle, jsonld=jsonld)
    banner = (f"Prototype for review: inflation calculator. MoSPI data fetched {fetched}. "
              f"Latest month is {lml}: the 2024=100 series is not served by the MoSPI API (to be solved in the data pipeline). "
              "Results before 2013 need the CPI-IW series (Labour Bureau), not yet loaded in this prototype. "
              f"Pages: {PAGES}")
    main_html += f'\n<script>window.IIC_CPI={json.dumps({"months": s["months"]}, separators=(",", ":"))}</script>'
    toc = [("calc", "Calculator"), ("chart", "Chart"), ("table", "Table"), ("method", "Source and method")]
    return page_shell(meta=meta, css=ATLAS_CSS + CALC_CSS, banner=banner, crumbs=[("Home", "#"), ("Tools", "#"), ("Inflation calculator", "#")],
                      main_html=main_html, hero_html=hero_html, toc=toc, js_files=("iic.js", "calc.js"), csv=csv, nav_current="Prices")


if __name__ == "__main__":
    print(write("inflation-calculator.html", build()))
