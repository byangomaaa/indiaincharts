"""Colour options for the Atlas page:  python site/prototype/options/colours.py

Builds colour-<id>.html (the Atlas page in each palette) and colours.html (side-by-side comparison),
and prints a contrast check for every text pair. Series and map ramps are checked separately with the
dataviz validator (see docs/design-system.md).
"""
import html
import os

from common import write, OUT_DIR
import a_atlas

e = html.escape

from palettes import PALETTES, CURRENT, INK, contrast


TEXT_PAIRS = [("ink", "bg", 4.5), ("ink2", "bg", 4.5), ("muted", "bg", 4.5), ("muted", "surface", 4.5), ("s1", "bg", 4.5),
              ("s1", "surface", 4.5), ("note", "noteb", 4.5), ("hdrink", "hdr", 4.5), ("hdrmuted", "hdr", 4.5),
              ("s2", "bg", 3.0), ("hl", "surface", 3.0)]


def check(p):
    """Return failing pairs as text; empty list when everything passes."""
    bad = []
    for mode in ("light", "dark"):
        t = p[mode]
        for a, b, need in TEXT_PAIRS:
            r = contrast(t[a], t[b])
            if r < need:
                bad.append(f"{mode} {a} on {b}: {r:.2f} (needs {need})")
    return bad


def comparison(built):
    cards = []
    for p in [CURRENT] + PALETTES:
        L, D = p["light"], p["dark"]
        sw = "".join(f'<span style="background:{c}" title="{c}"></span>' for c in p["ramp_light"])
        keys = "".join(f'<span style="background:{L[k]}" title="{k} {L[k]}"></span>' for k in ("hdr", "bg", "ink", "s1", "s2", "hl"))
        fn = f"colour-{p.get('id', 'current')}.html"
        cards.append(f'''<article>
  <h2>{e(p["name"])}</h2>
  <p class="src">{e(p.get("source", "Today’s Atlas colours: cool grey page, sea blue, ochre, dataviz default blue map."))}</p>
  <p class="where">{e(p.get("where", "White masthead; blue map; ochre outline."))}</p>
  <p class="risk"><b>Risk:</b> {e(p.get("risk", "Matches what AI tools produce by default: cool grey, medium blue, ochre."))}</p>
  <div class="sw" aria-label="Page colours">{keys}</div><div class="sw" aria-label="Map shades">{sw}</div>
  <p class="links"><a href="{fn}">Open full page</a> ({built.get(fn, 0) / 1024:.1f} KB)</p>
  <div class="frames"><div class="fr"><iframe src="{fn}#theme=light" title="{e(p["name"])}, phone" loading="lazy"></iframe></div>
  <div class="fr"><iframe src="{fn}#theme=dark" title="{e(p["name"])}, phone, dark" loading="lazy"></iframe></div></div>
</article>''')
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Atlas colour options</title>
<style>
body{{margin:0;font:16px/1.5 system-ui,sans-serif;background:#ecebe8;color:#1c1c1c}}
header{{padding:24px 20px 8px;max-width:1500px;margin:auto}}h1{{margin:0 0 4px;font-size:1.6rem}}header p{{margin:0;max-width:70ch;color:#444}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(460px,1fr));gap:20px;padding:20px;max-width:1500px;margin:auto}}
article{{background:#fff;border-radius:8px;padding:16px;display:grid;gap:8px;align-content:start}}
h2{{margin:0;font-size:1.2rem}}.src,.where,.risk{{margin:0;font-size:.92rem;color:#444}}.where{{color:#222}}
.sw{{display:flex;gap:3px}}.sw span{{flex:1;height:18px;border-radius:2px;outline:1px solid rgba(0,0,0,.08)}}
.links{{margin:0;font-size:.9rem}}
.frames{{display:flex;gap:10px}}
.fr{{width:207px;height:640px;overflow:hidden;border:1px solid #ddd;border-radius:6px;flex:none}}
iframe{{width:390px;height:1208px;border:0;transform:scale(.53);transform-origin:0 0;background:#fff}}
</style></head><body>
<header><h1>Atlas colour options</h1><p>Same page, same data, six palettes. Left: light theme; right: dark theme; both a 390 px phone screen, shown at half size. Open a full page for desktop.</p></header>
<main>{"".join(cards)}</main>
</body></html>'''


if __name__ == "__main__":
    built = {}
    path, size = write("colour-current.html", a_atlas.page(CURRENT, "A, sea blue colours (before 17 Dec)"))
    built["colour-current.html"] = size
    for p in PALETTES:
        bad = check(p)
        print(f"{p['id']:9} contrast: {'all pass' if not bad else '; '.join(bad)}")
        fn = f"colour-{p['id']}.html"
        _, size = write(fn, a_atlas.page(p, f"A, {p['name'].lower()} colours"))
        built[fn] = size
    bad = check(CURRENT)
    print(f"{'current':9} contrast: {'all pass' if not bad else '; '.join(bad)}")
    open(os.path.join(OUT_DIR, "colours.html"), "w").write(comparison(built))
    print(built, "colours.html written")
