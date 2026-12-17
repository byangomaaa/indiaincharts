"""Build all design options and the comparison page:  python site/prototype/options/build_all.py"""
import html
import os
import shutil

from common import write, OUT_DIR
import a_atlas
import b_almanac
import c_poster
import d_pocket

e = html.escape
# keep a copy of the October baseline next to the options so links work wherever the folder is served
shutil.copyfile(os.path.join(os.path.dirname(OUT_DIR), "gdp-of-maharashtra.html"), os.path.join(OUT_DIR, "current.html"))
built = {}
for mod, fname in ((a_atlas, "a-atlas.html"), (b_almanac, "b-almanac.html"), (c_poster, "c-poster.html"), (d_pocket, "d-pocket.html")):
    path, size = write(fname, mod.page())
    built[fname] = size

OPTIONS = [
    ("a-atlas.html", "A. Atlas", "The state’s place on a tile map of India leads the page.",
     "Anek Latin (Ek Type, Mumbai), condensed for headings", "Ink on newsprint grey; red only for the page’s own state (chosen 17 Dec)", "Light and dark", "1 family",
     ["Every state page gets its own picture: the map is different for each state, which helps against “thin template” pages.",
      "Works for ranking pages and, later, district pages. Tile map, not a boundary map, so no official-boundary file is needed.",
      "Desktop right rail holds rank, budget projection and “figures you may see”."],
     ["The map is the first thing on a phone; the table and chart come later.",
      "Tile positions are approximate by design; small UTs look as big as large states."]),
    ("b-almanac.html", "B. Almanac", "A reference-book page: footnoted answer and the year-by-year ledger up top.",
     "Martel serif for reading, Martel Sans for tables", "White page, ink blue and ochre", "Light only", "2 families",
     ["Highest trust signal: footnote markers on every number link to the source note, which suits AI citations.",
      "The table with inline bars answers “GDP by year” searches in the first screen on desktop.",
      "Sticky contents column on desktop (the open “desktop sidebar” question)."],
     ["Quieter, less shareable look; relies on the share image for social reach.",
      "Changes the section order of the page anatomy (table before infographic)."]),
    ("c-poster.html", "C. Poster", "The first screen is the shareable card, built in HTML so search engines can read it.",
     "Khand (condensed) and Hind, both Indian Type Foundry, with Devanagari", "Deep teal poster with marigold highlight; petrol blue on white", "Light only", "2 families",
     ["Most memorable and most shareable: a phone screenshot of the first screen is already a finished post.",
      "The headline number and claim are real text, so Google and AI tools can quote them.",
      "Strong brand colour that is not a government or flag colour."],
     ["Heaviest first screen; the full answer sentence sits below the card on phones.",
      "Big-number heroes are common; this works only if the claim line is always specific."]),
    ("d-pocket.html", "D. Pocket", "Phone-first and fastest: an answer card, a Trend / Rank / Table switcher and a bottom share bar.",
     "The phone’s own system font", "Neutral greys, blue and orange", "Light and dark", "none (fastest)",
     ["Fastest to load: no web fonts, smallest first screen, best for Core Web Vitals on 4G.",
      "Answer, three key figures and a chart fit the first two phone screens.",
      "Share buttons always in reach on phones."],
     ["Looks like an app, with the least brand personality of the four.",
      "Rank and table sit behind tabs; their content is still in the page for Google, but readers see one at a time."]),
]

cards = "".join(f'''
<article class="opt">
  <header><h2><a href="{f}">{e(name)}</a></h2><p class="idea">{e(idea)}</p></header>
  <iframe src="{f}" title="{e(name)} at phone width" loading="lazy" tabindex="-1"></iframe>
  <dl><dt>Type</dt><dd>{e(t)}</dd><dt>Colour</dt><dd>{e(c)}</dd><dt>Themes</dt><dd>{e(th)}</dd>
  <dt>Web fonts</dt><dd>{e(wf)}</dd><dt>Page size</dt><dd>{built[f] / 1024:.0f} KB HTML+CSS (budget 100 KB)</dd></dl>
  <h3>Good at</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in good)}</ul>
  <h3>Watch out for</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in risk)}</ul>
  <p><a href="{f}">Open full page</a></p>
</article>''' for f, name, idea, t, c, th, wf, good, risk in OPTIONS)

page = f'''<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Design options: GDP of a state page</title>
<meta name="claude:search" content="A comparison of four design directions for a statistics web page answering the GDP of an Indian state. Each option is shown in a phone-sized frame with its typefaces, colours, page size, strengths and risks, plus a recommendation. Also called a design review board or style options sheet.">
<style>
:root{{--ink:#16181d;--ink2:#444a55;--muted:#5d6470;--line:#e2e4e8;--bg:#f2f3f5;--s:#2457c5;font:400 1rem/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--bg)}}
body{{margin:0}}main{{max-width:1480px;margin:auto;padding:24px 16px 64px}}
h1{{font-size:1.9rem;line-height:1.2;margin:0 0 .5rem}}.intro{{max-width:72ch;color:var(--ink2)}}.intro li{{margin-bottom:4px}}
.grid{{display:grid;gap:20px;grid-template-columns:repeat(auto-fill,minmax(422px,1fr));margin-top:24px}}
.opt{{background:#fff;border-radius:14px;padding:16px;display:grid;gap:10px;align-content:start}}
.opt h2{{margin:0;font-size:1.3rem}}.opt h2 a{{color:var(--ink)}}.idea{{margin:4px 0 0;color:var(--ink2)}}
iframe{{width:100%;height:640px;border:1px solid var(--line);border-radius:12px;background:#fff}}
@media (min-width:700px){{iframe{{width:390px;max-width:100%;justify-self:center}}}}
dl{{display:grid;grid-template-columns:6.5rem 1fr;gap:4px 10px;margin:0;font-size:.92rem}}dt{{color:var(--muted)}}dd{{margin:0}}
h3{{font-size:.95rem;margin:6px 0 0}}ul{{margin:0;padding-left:1.1rem;font-size:.92rem;color:var(--ink2)}}
a{{color:var(--s)}}.rec{{background:#fff;border-left:4px solid var(--s);border-radius:8px;padding:14px 18px;max-width:80ch;margin-top:18px}}
</style></head><body><main>
<h1>Design options for the “GDP of a state” page</h1>
<div class="rec"><strong>17 Dec 2026: Atlas is now in “Ink and one red”</strong> with the critique fixes, a share control on every picture and the three-slot ad plan. <a href="colours.html">The colour options that were compared</a>.</div>
<div class="intro">
<p>Four directions for the same page, built from the same real MoSPI data. Each keeps every required section (answer, infographic, chart, table, summary, source, related questions), the reserved ad slots, and the new blocks from the competition review: rank box, “figures you may see”, and the state budget projection (marked unverified).</p>
<ul><li>The frames show each page at phone width (390 px). Open a page to see desktop.</li>
<li>Pick one direction, or mix (for example, one option’s layout with another’s share image).</li>
<li>The current prototype is still at <a href="current.html">the October version</a> for comparison.</li></ul>
</div>
<div class="rec"><strong>My recommendation: A (Atlas) as the house style, with C’s poster as the share image.</strong>
The tile map gives every state page a picture that no competitor has and that differs from state to state, it needs no official boundary file, and it carries over to ranking and district pages. C’s card is the strongest LinkedIn/X image. If page speed matters most, take D’s system-font approach for body text.</div>
<div class="grid">{cards}</div>
</main></body></html>
'''
open(os.path.join(OUT_DIR, "index.html"), "w").write(page)
print({k: f"{v / 1024:.1f} KB" for k, v in built.items()}, "index.html written")
