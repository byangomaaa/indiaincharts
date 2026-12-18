"""Ranking pages on the Atlas shell: "Richest state in India" and "Poorest state in India" (spec 2026-12-17).

  python3 r_rank.py        writes richest-state.html and poorest-state.html and prints their sizes

One template: a switch (radio buttons) chooses the measure; the map, legend, bars and share images follow it.
Every figure comes from rank_model (MoSPI NAS state series; MPI is NITI Aayog's National MPI 2023).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *  # noqa: F403,E402

from atlas_shell import ATLAS_CSS, PAGES, page_shell  # noqa: E402
from palettes import INK  # noqa: E402
from textstd import source_line, notes_html, method_html, citation, csv_credit  # noqa: E402
import rank_model as rm  # noqa: E402

SWITCH_CSS = (".mswitch{display:flex;gap:4px;border:0;padding:0;margin:0 0 12px}.mswitch legend{position:absolute;clip:rect(0 0 0 0)}"
              ".mswitch input{position:absolute;opacity:0}.mswitch label{padding:8px 14px;border:1px solid var(--line);border-radius:999px;"
              "cursor:pointer;min-height:44px;display:inline-flex;align-items:center}"
              ".mswitch input:checked+label{background:var(--ink);color:var(--bg);border-color:var(--ink)}"
              ".mswitch input:focus-visible+label{outline:2px solid var(--ink);outline-offset:2px}"
              ".mswitch{flex-wrap:wrap}.mapfig .mswitch{justify-content:center}"
              ".rk th,.rk td{padding:10px 8px}.rk thead th{white-space:normal;vertical-align:bottom}")

MOSPI = source_line("MoSPI", "National Accounts Statistics, state series", "2011-12 base", f"fetched {FETCHED}")
NITI = f"Source: {rm.MPI_SOURCE_LONG}."
SRC_LINE = {"MoSPI": MOSPI, "NITI Aayog": NITI}


def tr(state, cells):
    return f'<tr><th scope="row">{e(state)}</th>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"


def table_and_csv(m1, m2, head1, head2, csv1, csv2, rk_csv1, rk_csv2, path, rank2_note="", lowest_first=False):
    """Rows for all 36 units, ordered by m1 (rank 1 = highest value), missing values last. Returns (html, csv text).
    The page table has three columns: each value carries its rank in a small muted figure after it; the CSV keeps separate rank columns."""
    rk1 = {s: i + 1 for i, (_, s) in enumerate(m1["ranked"])}
    rk2 = {s: i + 1 for i, (_, s) in enumerate(m2["ranked"])}
    order = [s for _, s in (m1["ranked"][::-1] if lowest_first else m1["ranked"])] + sorted(u for u in rm.ALL_UNITS if u not in m1["values"])
    rows, lines = [], [f"state,{csv1},{rk_csv1},{csv2},{rk_csv2}"]
    cell = lambda m, v, rk: f'{e(m["fmt_n"](v))}<span class="rn"> \u00b7 {rk}</span>' if v else "\u2014"
    for s in order:
        v1, v2 = m1["values"].get(s), m2["values"].get(s)
        rows.append(tr(s, [cell(m1, v1, rk1.get(s)), cell(m2, v2, rk2.get(s))]))
        plain = lambda m, v: "" if v is None else (f"{v / 1e5:.2f}" if m["key"] == "g" else f"{v:.0f}" if m["key"] == "p" else f"{v:.2f}")
        lines.append(f'"{s}",{plain(m1, v1)},{rk1.get(s, "")},{plain(m2, v2)},{rk2.get(s, "")}')
    th = "".join(f'<th scope="col" tabindex="0">{e(h)}</th>' for h in ["State", head1, head2])
    t = (f'<table id="data-table" data-asis><caption>Figure after each value: rank, 1 = highest value.{rank2_note}{" Listed lowest income first." if lowest_first else ""} '
         f'A dash marks a figure not available in this dataset. Source: {e("; ".join(dict.fromkeys([m1["src"], m2["src"]])))}.</caption>'
         f'<thead><tr>{th}</tr></thead><tbody>{"".join(rows)}</tbody></table>')
    srcs = list(dict.fromkeys(SRC_LINE[m["src"]] for m in (m1, m2)))
    return t, "\n".join(lines) + "\n" + csv_credit(srcs, path)


def multi(html_, **per):
    """Add per-measure text to a share strip: data-title-g, data-sub-p, data-source-m ... (read by the image maker)."""
    attrs = "".join(f' data-{k}-{key}="{e(v)}"' for k, d in per.items() for key, v in d.items())
    return html_.replace(" data-fig=", attrs + " data-fig=", 1)


def switch(opts):
    inputs = "".join(f'<input type="radio" name="m" id="m-{k}"{" checked" if i == 0 else ""}><label for="m-{k}">{e(t)}</label>'
                     for i, (k, t) in enumerate(opts))
    return f'<fieldset class="mswitch"><legend>Measure</legend>{inputs}</fieldset>'


def build(kind):
    rich = kind == "richest"
    g, p, m = rm.gsdp_measure(), rm.pc_measure(), rm.mpi_measure()
    year = p["year"]
    m["src"] = "NITI Aayog"
    g["src"] = p["src"] = "MoSPI"
    if rich:
        f = rm.richest_facts(g, p)
        ms = [g, p]
        path = "/economy/richest-state/"
        title = f"Richest state in India {year}: by GDP and by income per person"
        h1 = "Richest state in India"
        lead_g, lead_p = f["lead_g"][0], f["lead_p"][0]
        answer = (f"{lead_g} has the largest economy ({g['fmt'](f['lead_g'][1])}) and {lead_p} the highest income per person "
                  f"({p['fmt'](f['lead_p'][1])}), {year}.")
        sources = [MOSPI]
        opts = [("g", "Total GDP"), ("p", "Income per person")]
        desc = (f"{lead_g} has the largest state economy and {lead_p} the highest income per person in {year}. "
                f"Maps, rankings and a table of all states, from MoSPI data.")
    else:
        pf = dict(p, lead="min")
        f = rm.poorest_facts(p, m)
        ms = [pf, m]
        path = "/economy/poorest-state/"
        title = "Poorest state in India: lowest income per person and highest poverty share"
        h1 = "Poorest state in India"
        low_p, high_m = f["low_p"], f["high_m"]
        mv = f"{m['fmt_n'](high_m[1])}%, {m['year']}"
        if low_p[0] == high_m[0]:
            answer = (f"{low_p[0]} has both the lowest income per person ({p['fmt'](low_p[1])}, {p['year']}) and the highest share of "
                      f"people in multidimensional poverty ({mv}).")
        else:
            answer = (f"{low_p[0]} has the lowest income per person ({p['fmt'](low_p[1])}, {p['year']}) and {high_m[0]} the highest share of "
                      f"people in multidimensional poverty ({mv}).")
        sources = [MOSPI, NITI]
        opts = [("p", "Income per person"), ("m", "Poverty share (MPI)")]
        desc = (f"{low_p[0]} has the lowest income per person in {p['year']}. Maps and rankings of income per person (MoSPI) "
                f"and the share of people in multidimensional poverty (NITI Aayog).")
    for x in ms:
        x["lead"] = x.get("lead", "max")
    url = f"https://indiaincharts.com{path}"
    updated = BUILT.strftime("%-d %B %Y")
    notes = [f"Ranks use {year}, the latest year with figures for every reporting state.",
             ("No figure is published for Nagaland, Ladakh, Lakshadweep, and Dadra & Nagar Haveli and Daman & Diu." if rich else
              f"No income per person figure for {', '.join(f['missing_p'][:-1])} and {f['missing_p'][-1]}; each has a poverty share.")]

    # ----- per-measure texts (title and sub for the share images, lede for the bars) -----
    def lead_name(x):
        return (x["ranked"][-1] if x["lead"] == "min" else x["ranked"][0])[1]

    def lead_val(x):
        return x["fmt"](x["values"][lead_name(x)])
    word = {"g": ("has the largest economy", "Largest state economies"), "p": None, "m": ("has the highest poverty share", "Highest poverty share")}
    word["p"] = ("has the lowest income per person", "Lowest income per person") if not rich else ("has the highest income per person", "Highest income per person")
    map_title = {x["key"]: f"{lead_name(x)} {word[x['key']][0]}: {lead_val(x)}, {x['year']}" for x in ms}
    bar_title = {x["key"]: f"{word[x['key']][1]}, {x['year']}: {lead_name(x)} first" for x in ms}
    legend_text = {"g": "Darker shade: larger GSDP.", "p": "Darker shade: higher income per person.", "m": "Darker shade: higher share."}
    map_sub = {x["key"]: f"{lead_name(x)} in red. {legend_text[x['key']]} Hatched: no figure." for x in ms}
    bar_sub = {"g": "GSDP at current prices, ₹ lakh crore. Ten largest state economies.",
               "p": ("Income per person, ₹, current prices. Ten lowest." if not rich else "Income per person, ₹, current prices. Ten highest."),
               "m": "Share of people in multidimensional poverty, %. Ten highest."}
    src = {x["key"]: (NITI if x["key"] == "m" else MOSPI) for x in ms}
    k0 = ms[0]["key"]
    cred = "Boundaries: Survey of India."

    def lede(x):
        n = len(x["ranked"])
        k = x["key"]
        what = {"g": f"GSDP at current prices, ₹ lakh crore, {x['year']}. Ten largest of {n} states and UTs with a figure.",
                "p": f"Income per person (per-capita net state domestic product, current prices), ₹, {x['year']}. "
                     f"Ten {'lowest' if x['lead'] == 'min' else 'highest'} of {n} states and UTs with a figure.",
                "m": f"Share of people in multidimensional poverty, %, {x['year']}. Ten highest of {n} states and UTs with a figure."}[k]
        return f'<p class="lede" data-m="{k}">{e(what)} Every state is in the table below.</p>'

    # ----- hero -----
    def stand_row(x, label):
        top = x["ranked"][::-1] if x["lead"] == "min" else x["ranked"]
        nxt = "; ".join(f"{s} {x['fmt'](v)}" for v, s in top[1:3])
        return (f'<div><dt>{e(label)}, {e(x["year"])}</dt><dd>{e(top[0][1])}</dd>'
                f'<dd class="sub">{e(x["fmt"](top[0][0]))}. Next: {e(nxt)}.</dd></div>')
    labels = {"g": "Largest economy", "p": "Lowest income per person" if not rich else "Highest income per person",
              "m": "Highest share in multidimensional poverty"}
    stand = "".join(stand_row(x, labels[x["key"]]) for x in ms)  # both rows always visible: the two measures side by side
    legends = "".join(measure_legend(x) for x in ms)
    mp = measure_map(ms, f"Map of India: states shaded by the selected measure; the leader is in red; no-figure areas are hatched.")
    map_share = multi(share_bar("map", "the map", map_title[k0], map_sub[k0], credit=cred, link_path=path, source=src[k0]),
                      title=map_title, sub=map_sub, source=src)
    map_caps = "".join(f'<p class="mcredit" data-m="{x["key"]}">Data: {e(x["year"])}. Source: {e(x["src"])}. Boundaries: Survey of India.</p>' for x in ms)
    bar_caps = ('<div class="capline">' + "".join(f'<p class="cap" data-m="{x["key"]}">Data: {e(x["year"])}. Source: {e(x["src"])}.</p>' for x in ms)
                + '<span class="wm" aria-hidden="true">IndiaInCharts</span></div>')
    hero_html = f'''  <div class="hero">
    <div class="htext">
      %%CRUMBS%%
      <h1>{e(h1)}</h1>
      <p class="answer">{e(answer)}</p>
    </div>
    <figure class="mapfig shot" id="map">{switch(opts)}{mp}<div class="tip maptip" hidden></div>
      <figcaption>{legends}{map_caps}</figcaption>
      {map_share}</figure>
    <section class="stand" aria-labelledby="h-stand" id="stand">
      <h2 id="h-stand">The two measures</h2>
      <dl>{stand}</dl>
    </section>
  </div>'''

    # ----- bars -----
    bars = "".join(rank_bars(x, top=10) for x in ms)
    bar_share = multi(share_bar("rank", "this chart", bar_title[k0], bar_sub[k0], link_path=path, source=src[k0]),
                      title=bar_title, sub=bar_sub, source=src)

    # ----- table -----
    if rich:
        t_html, csv = table_and_csv(g, p, f"GSDP, {g['year']} (₹ lakh crore)", f"Income per person, {p['year']} (₹)",
                                    "gsdp_lakh_crore", "income_per_person_rupees", "rank_gsdp", "rank_income", path)
    else:
        t_html, csv = table_and_csv(p, m, f"Income per person, {p['year']} (₹)", f"Poverty share, {m['year']} (%)",
                                    "income_per_person_rupees", "poverty_share_mpi_pct", "rank_income", "rank_mpi", path,
                                    lowest_first=True)

    # ----- summary: every number comes from the facts above -----
    if rich:
        ranked_p = p["ranked"]
        sm = [f"{f['top3_g'][0][0]} has the largest economy of the {f['n_ranked_g']} states and UTs with a {year} figure, at "
              f"{g['fmt'](f['top3_g'][0][1])}. {f['top3_g'][1][0]} ({g['fmt'](f['top3_g'][1][1])}) and {f['top3_g'][2][0]} "
              f"({g['fmt'](f['top3_g'][2][1])}) follow.",
              f"{f['top3_p'][0][0]} has the highest income per person, {p['fmt'](f['top3_p'][0][1])}, ahead of "
              f"{f['top3_p'][1][0]} ({p['fmt'](f['top3_p'][1][1])}) and {f['top3_p'][2][0]} ({p['fmt'](f['top3_p'][2][1])}).",
              f"Income per person in {f['top3_p'][0][0]} is {f['ratio_top_bottom_p']:.1f} times that of {ranked_p[-1][1]} "
              f"({p['fmt'](ranked_p[-1][0])}), the lowest of the {f['n_ranked_p']} states and UTs with a figure.",
              f"Uttar Pradesh ranks {ordinal(f['up_rank_g'])} by total GDP and {ordinal(f['up_rank_p'])} by income per person."]
        method = [("Coverage", f"{len(rm.ALL_UNITS)} states and UTs. {f['n_ranked_g']} have a {year} figure."),
                  ("Ranking year", f"{year}, the latest year with figures for every reporting state."),
                  ("Prices", "Current prices: each year's rupees, with no adjustment for inflation. Income per person is per-capita net state domestic product."),
                  ("Gaps", "A dash marks a figure not available in this dataset. No values are imputed."),
                  ("Sources", "MoSPI")]
        related = [("Which is the poorest state in India?", f"By income per person in {year}: {ranked_p[-1][1]} ({p['fmt'](ranked_p[-1][0])}).", "/economy/poorest-state/"),
                   ("Which state has the highest income per person?", f"{f['lead_p'][0]}: {p['fmt'](f['lead_p'][1])} in {year}.", "/economy/per-capita-income/ranking/"),
                   ("Which state has the largest economy?", f"{f['lead_g'][0]}: {g['fmt'](f['lead_g'][1])} in {year}.", "/economy/gsdp/ranking/")]
        sib_states = [s for s, _ in f["top3_g"]]
    else:
        low3, hi3 = f["low3_p"], f["high3_m"]
        top_p = p["ranked"][0]
        sm = [f"{low3[0][0]} has the lowest income per person of the {f['n_ranked_p']} states and UTs with a {p['year']} figure, "
              f"{p['fmt'](low3[0][1])}. {low3[1][0]} ({p['fmt'](low3[1][1])}) and {low3[2][0]} ({p['fmt'](low3[2][1])}) follow.",
              f"Income per person in {top_p[1]}, the highest, is {top_p[0] / low3[0][1]:.1f} times that of {low3[0][0]}.",
              f"For {m['year']}, {hi3[0][0]} has the highest share of people in multidimensional poverty, "
              f"{m['fmt'](hi3[0][1])}, ahead of {hi3[1][0]} ({m['fmt'](hi3[1][1])}) and {hi3[2][0]} ({m['fmt'](hi3[2][1])}). "
              f"The all-India share is {m['all_india']:.2f}%; the share in {hi3[0][0]} is {f['lead_over_india_m']:.1f} times that."]
        if low3[0][0] == hi3[0][0]:
            sm.append(f"{low3[0][0]} is lowest on income per person and highest on poverty share in the figures shown.")
        method = [("Coverage", f"{len(rm.ALL_UNITS)} states and UTs. {f['n_ranked_p']} have an income per person figure for {p['year']}; "
                               f"{f['n_ranked_m']} have a poverty share."),
                  ("Ranking year", f"{p['year']} for income per person, the latest year with figures for every reporting state. "
                                   f"The poverty share refers to {m['year']} (survey years)."),
                  ("Prices", "Income per person is per-capita net state domestic product at current prices, with no adjustment for inflation."),
                  ("Gaps", "A dash marks a figure not available in this dataset. No values are imputed."),
                  ("Sources", "MoSPI; NITI Aayog")]
        related = [("Which is the richest state in India?", f"By total GSDP in {year}: {g['ranked'][0][1]} ({g['fmt'](g['ranked'][0][0])}). "
                                                              f"By income per person: {p['ranked'][0][1]} ({p['fmt'](p['ranked'][0][0])}).", "/economy/richest-state/"),
                   ("Which state has the lowest income per person?", f"{low3[0][0]}: {p['fmt'](low3[0][1])} in {p['year']}.", "/economy/per-capita-income/ranking/"),
                   ("What is multidimensional poverty?", "A measure of deprivation in health, education and living standards, "
                                                         "reported as the share of people who are poor on several indicators at once. "
                                                         "Definition: NITI Aayog, National Multidimensional Poverty Index.", None)]
        sib_states = [s for s, _ in low3]

    method += [("Updated", updated),
               ("Next update", "On MoSPI revision of state estimates." if rich else
                "Income per person: on MoSPI revision of state estimates. Poverty share: on the next NITI Aayog report.")]
    cite = citation(h1, path, BUILT.year, updated, "MoSPI" if rich else "MoSPI; NITI Aayog")
    credit_line = " ".join(sources)
    bars_hd = {"g": f"Ten largest economies, {g['year']}", "m": f"Ten highest poverty shares, {m['year']}",
               "p": f"Ten {'highest' if rich else 'lowest'} incomes per person, {p['year']}"}
    bars_h = "Ten states and UTs by measure"  # contents entry; the heading itself follows the selected measure
    toc = [("map", "Map of all states"), ("stand", "The two measures"), ("rank", bars_h), ("table", "Table of all states"),
           ("summary", "Summary"), ("method", "Source and method"), ("related", "Related questions")]
    main_html = f'''    <section aria-labelledby="h-rank" id="rank">
      <h2 id="h-rank">{"".join(f'<span data-m="{x["key"]}">{e(bars_hd[x["key"]])}</span>' for x in ms)}</h2>
      {"".join(lede(x) for x in ms)}
      <figure class="shot">{bars}{bar_caps}
      {bar_share}</figure>
    </section>

    {ad_slot("in")}

    <section aria-labelledby="h-table" id="table">
      <h2 id="h-table">All states and UTs</h2>
      <div class="shot">
      <p class="thint">Select a column name to sort.</p>
      <div class="tablewrap"><div class="tablescroll">{t_html}</div></div>
      {share_bar("table", "this table", f"{h1}: all states and UTs", ("Figure after each value: rank, 1 = highest value; lowest income first. " if not rich else "Figure after each value: rank, 1 = highest value. ") + "A dash marks a figure not available in this dataset.", ("csv", "csvdl"), link_path=path + "#table", source=" ".join(sources))}</div>
      {notes_html(notes)}
    </section>

    <section aria-labelledby="h-sum" class="summary" id="summary">
      <h2 id="h-sum">Summary</h2>
      {"".join(f"<p>{e(s)}</p>" for s in sm)}
    </section>

    {ad_slot("in")}

    <section aria-labelledby="h-method" id="method">
      <h2 id="h-method">Source and method</h2>
      {method_html(method)}
      <p class="credit">{e(credit_line)} Chart: IndiaInCharts, CC BY 4.0.</p>
      <div class="cite"><p class="cl">Cite</p><p>{e(cite)}</p>
        <div><button type="button" class="tl" data-act="copy" data-text="{e(cite)}">Copy citation</button></div></div>
    </section>

    <section aria-labelledby="h-rel" id="related">
      <h2 id="h-rel">Related questions</h2>
      <div>{"".join(f'<details><summary>{e(q)}</summary><p>{e(a)}{f' <a href="{h}">More</a>' if h else ""}</p></details>' for q, a, h in related)}</div>
      <div class="siblings">{"".join(f'<a href="/economy/gsdp/{re.sub("[^a-z0-9]+", "-", s.lower()).strip("-")}/">GDP of {e(s)}</a>' for s in sib_states)}</div>
    </section>'''

    jsonld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Dataset", "name": title, "description": desc,
         "creator": {"@type": "Organization", "name": "Ministry of Statistics and Programme Implementation (MoSPI)"},
         "spatialCoverage": {"@type": "Place", "name": "India"}, "isAccessibleForFree": True,
         "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{url}data.csv"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://indiaincharts.com/"},
            {"@type": "ListItem", "position": 2, "name": "Economy", "item": "https://indiaincharts.com/economy/"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": url}]}]}
    meta = dict(title=title, description=desc, path=path, og_title=title, og_description=desc,
                og_image=f"https://media.indiaincharts.com{path}card-1200x675.png", og_alt=answer, jsonld=jsonld)
    banner = (f"Prototype for review: ranking page ({kind}). MoSPI data fetched {FETCHED}. "
              + "All-India per capita figure not shown (not available through the MoSPI API). "
              "Assam and Haryana: figures from the RBI Handbook are not yet loaded in this prototype."
              + f" Pages: {PAGES}")
    css = ATLAS_CSS + measure_css(ms) + SWITCH_CSS + ML.label_css(INK)
    return page_shell(meta=meta, css=css, banner=banner, crumbs=[("Home", "#"), ("Economy", "#"), (h1, "#")],
                      main_html=main_html, hero_html=hero_html, toc=toc, csv=csv, page_class="rk")


if __name__ == "__main__":
    for kind in ("richest", "poorest"):
        name = f"{kind}-state.html"
        print(write(name, build(kind)))
