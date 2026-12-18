"""Atlas, the house page design (owner decision 2026-12-16), in the Ink and one red palette (2026-12-17).

Type: Anek Latin (Ek Type, Mumbai; has a Devanagari sibling for /hi/), condensed width for display.
Colour: ink on cool newsprint grey; red is kept for one thing only, the page's own state (map, bar, share card).
Order (phone): answer and map, where the state stands, ad, share card, trend, ranking, table, ad, summary,
ad, source, related; an anchor ad at the bottom of the phone screen. On desktop the
sidebar starts at the top of the page: contents list, then a 300 x 600 ad that stays on screen.
Every picture carries platform logos at its top-right corner (share_bar).
"""
from common import *  # noqa: F403

from palettes import INK, CURRENT, palette_css, contrast  # noqa: E402,F401
from atlas_shell import *  # noqa: E402,F401,F403
from atlas_shell import atlas_css, page_shell  # noqa: E402
from textstd import source_line, notes_html, method_html, citation  # noqa: E402

def page(p=INK, proto_label="Atlas, ink and one red"):
    L, D = p["light"], p["dark"]
    css = atlas_css(p) + ("" if has_real_map() else TILE_CSS) + p.get("css", "") + ML.label_css(p)
    filled = ".shape{fill:var(--hl)" in p.get("css", "")  # the ink palette fills the state red instead of outlining it
    hm = hero_map(mine_word="shown in red" if filled else "outlined")
    bn = budget_note()
    notes = ([f"{len(ALL_UNITS)} states and UTs; {latest_reporting} have a {latest} figure."] if latest != rank_year else []) \
        + ["Figures for recent years are revised in later MoSPI releases."] + ([bn[1]] if bn else [])
    # the share card is a fixed image: ink field, light text, the dark theme's red (readable on ink)
    card_c = dict(field="#141414", on="#f1f1ef", on2="#a9a9a6", hi=D["hl"], bar="#343434", font="Anek Latin, sans-serif")
    # Headlines state what the data shows (computed per state, so every page says something different)
    mult, rmult, cagr = facts["nominal_multiple"], facts["real_multiple"], facts["real_cagr"]
    trend_t = f"{STATE}’s economy is {mult} times its {first} size"
    rank_t = (f"{STATE} is {facts['ratio_next']} times the size of {facts['runner_up']}" if my_rank == 1
              else f"{STATE} ranks {facts['rank']} of {n_rank} by GSDP")
    map_t = f"{STATE}: {my_share:.1f}% of the combined GSDP of the {n_rank} states and UTs with a figure, {rank_year}"
    updated = BUILT.strftime("%-d %B %Y")
    cite = citation(f"GDP of {STATE}", URL_PATH, BUILT.year, updated, "MoSPI")
    toc = [("map", "Map of all states"), ("stand", f"Where {STATE} stands"), ("card", "Share"), ("trend", f"Trend since {first}"),
           ("rank", "Rank among states"), ("table", "Year-by-year table"), ("summary", "Summary"),
           ("method", "Source and method"), ("related", "Related questions")]
    banner = (f"Prototype for review: {e(proto_label)}. Real MoSPI data (fetched {FETCHED}). Ad boxes are placeholders."
              + (f" {e(bn[2])}" if bn else "") + f" Pages: {PAGES}")
    crumbs = [("Home", "#"), ("Economy", "#"), ("State GDP", "#")]
    hero_html = f'''  <div class="hero">
    <div class="htext">
      %%CRUMBS%%
      <h1>GDP of {e(STATE)}</h1>
      <p class="answer">{direct_answer}</p>
    </div>
    <figure class="mapfig shot" id="map">{hm[0]}<div class="tip maptip" hidden></div>
      <figcaption>{map_legend() if has_real_map() else ""}<p class="mcredit">{f"Data: {rank_year}. Source: MoSPI. Boundaries: Survey of India." if has_real_map() else e(hm[1])}</p></figcaption>
      {share_bar("map", "the map", map_t, f"{STATE} in red. Darker shade: larger GSDP. Hatched: no figure.", credit="Boundaries: Survey of India.", link_path=RANKING_PATH)}</figure>
    <section class="stand" aria-labelledby="h-stand" id="stand">
      <h2 id="h-stand">Where {e(STATE)} stands</h2>
      <dl>
        <div><dt>Rank by GSDP, {rank_year}</dt><dd>{ordinal(my_rank)} of {n_rank}</dd><dd class="sub">{my_share:.1f}% of the combined GSDP of the {n_rank} states and UTs with a figure</dd></div>
        <div><dt>Real growth, {latest}</dt><dd>{pct(growth_real[latest])}</dd><dd class="sub">{prev}: {pct(growth_real[prev])}</dd></div>
        <div><dt>Income per person, {latest}</dt><dd>₹{indian(pc_cur[latest])}</dd><dd class="sub">{ordinal(my_pc_rank)} of {n_rank} in {rank_year}</dd></div>
      </dl>
    </section>
  </div>'''
    main_html = f'''    <section aria-labelledby="h-share" id="card">
      <h2 id="h-share">Share</h2>
      <figure class="cardfig shot"><div class="m">{poster_card("port", card_c)}</div><div class="d">{poster_card("land", card_c)}</div>
      {share_bar("card", "this card", f"GDP of {STATE}, {latest}: ₹{facts['gsdp_latest_lc']} lakh crore", "")}</figure>
    </section>

    <section aria-labelledby="h-trend" id="trend">
      <h2 id="h-trend">{e(trend_t)}</h2>
      <p class="lede">GSDP, ₹ lakh crore, {first} to {latest}. Solid line: current prices. Dashed line: 2011-12 prices; {rmult} times the {first} level, average growth {cagr}% a year.</p>
      <div class="shot">{trend_block()}<p class="cap">Data: {first} to {latest}. Source: MoSPI.</p>
      {share_bar("trend", "this chart", trend_t, f"GSDP, ₹ lakh crore. Solid: current prices. Dashed: 2011-12 prices, inflation removed ({rmult} times).", ("embed",))}</div>
      <pre class="embed" id="embed-code" hidden>{e(embed)}</pre>
    </section>

    {ad_slot("in")}

    <section aria-labelledby="h-rank" id="rank">
      <h2 id="h-rank">{e(rank_t)}</h2>
      <p class="lede">GSDP at current prices, ₹ lakh crore, {rank_year}. The {RANK_TOP} largest of {n_rank} states and UTs with a figure. <a href="#">All {n_rank} ranked</a></p>
      <figure class="shot">{html_bars()}<div class="capline"><p class="cap">Data: {rank_year}. Source: MoSPI.</p><span class="wm" aria-hidden="true">IndiaInCharts</span></div>
      {share_bar("rank", "this chart", f"{rank_t}, {rank_year}", f"GSDP at current prices, ₹ lakh crore. The {RANK_TOP} largest state economies.", link_path=RANKING_PATH)}</figure>
    </section>

    <section aria-labelledby="h-table" id="table">
      <h2 id="h-table">{e(STATE)} GSDP by year</h2>
      <div class="shot">
      <p class="thint">Select a column name to sort.</p>
      <div class="tablewrap"><div class="tablescroll">{table_html()}</div></div>
      {share_bar("table", "this table", f"{STATE} GSDP by year, {first} to {latest}", "GSDP in ₹ lakh crore. Income per person (per-capita NSDP) in ₹.", ("csv", "csvdl"))}</div>
      {notes_html(notes)}
    </section>

    {ad_slot("in")}

    <section aria-labelledby="h-sum" class="summary" id="summary">
      <h2 id="h-sum">Summary</h2>
      {summary_html()}
    </section>

    {ad_slot("in")}

    <section aria-labelledby="h-method" id="method">
      <h2 id="h-method">Source and method</h2>
      {method_html(method_rows + [("Updated", updated), ("Next update", "On MoSPI revision of state estimates.")])}
      <p class="credit">{e(credit)} Chart: IndiaInCharts, CC BY 4.0.</p>
      <div class="cite"><p class="cl">Cite</p><p>{e(cite)}</p>
        <div><button type="button" class="tl" data-act="copy" data-text="{e(cite)}">Copy citation</button></div></div>
    </section>

    <section aria-labelledby="h-rel" id="related">
      <h2 id="h-rel">Related questions</h2>
      <div>{"".join(f'<details><summary>{e(q)}</summary><p>{e(a)} <a href="{h}">More</a></p></details>' for q, a, h in related_q)}</div>
      <div class="siblings">{"".join(f'<a href="#">GDP of {e(s)}</a>' for s in others)}<a href="#">{e(STATE)} vs Gujarat</a></div>
    </section>'''
    return page_shell(meta=gdp_meta(), css=css, banner=banner, crumbs=crumbs, main_html=main_html, hero_html=hero_html,
                      toc=toc, theme_color=L["hdr"])


if __name__ == "__main__":
    print(write("a-atlas.html", page()))
