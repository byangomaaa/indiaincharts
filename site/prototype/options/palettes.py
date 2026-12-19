"""Colour palettes for the Atlas page: tokens, OKLCH-generated options, and the CSS that applies them.

The house palette is INK ("Ink and one red", owner decision 2026-12-17). The other options stay so
colours.html can show what was compared. Every text colour is solved to its contrast target.
"""
from oklch import oklch, hex_to_oklch, solve_L



def _shift(h, dL, C=None, H=None):
    L0, C0, H0 = hex_to_oklch(h)
    return oklch(max(0, min(1, L0 + dL)), C0 if C is None else C, H0 if H is None else H)


def make(spec):
    """Build a full palette from a few choices; every text colour is solved to its contrast target."""
    out = {k: spec[k] for k in ("id", "name", "source", "where", "risk")}
    out["css"] = spec.get("css", "")
    tc, th = spec["tint"]
    for mode in ("light", "dark"):
        light = mode == "light"
        bg, ink, hdr = spec[mode]["bg"], spec[mode]["ink"], spec[mode]["hdr"]
        sign = -1 if light else 1                       # direction "away from the page"
        surface = _shift(bg, 0.025 if light else 0.03)
        near = bg if light else surface                 # the page colour text is closest to
        t = dict(bg=bg, surface=surface, ink=ink,
                 ink2=solve_L(tc, th, near, 7.5, light), muted=solve_L(tc, th, near, 4.9, light),
                 line=_shift(bg, sign * 0.10), bar=_shift(bg, sign * 0.16), nd=_shift(bg, sign * 0.05),
                 hdr=hdr, hdrink=spec[mode]["hdrink"], hdrmuted=solve_L(tc + 0.02, hex_to_oklch(hdr)[2], hdr, 5.2, hex_to_oklch(hdr)[0] > 0.6))
        c1, h1 = spec["s1"]; c2, h2 = spec["s2"]; ch, hh = spec["hl"]
        t["s1"] = solve_L(c1, h1, near, 4.8, light)    # links and chart series 1: text contrast
        t["s2"] = solve_L(c2, h2, near, 3.3, light)    # chart series 2: graphic contrast
        t["hl"] = solve_L(ch, hh, surface, spec.get("hl_target", (3.4, 4.5))[0 if light else 1], light)
        t["noteb"] = oklch(0.95 if light else 0.24, 0.03, h2)
        t["note"] = solve_L(0.09, h2, t["noteb"], 6.0, light)
        for k, v in spec[mode].get("override", {}).items():
            t[k] = v
        out[mode] = t
    # map ramps: 5 steps; the low end clears the page at 2:1, the high end is the deepest colour
    (h_lo, h_hi), cs = spec["ramp_h"], spec["ramp_c"]
    for mode, light in (("ramp_light", True), ("ramp_dark", False)):
        bg = spec["light" if light else "dark"]["bg"]
        lo = hex_to_oklch(solve_L(cs[0], h_lo, bg, 2.15, light))[0]
        hi = spec["ramp_end"][0 if light else 1]
        steps = []
        for i in range(5):
            f = i / 4
            L = lo + (hi - lo) * f
            H = (h_lo + (h_hi - h_lo) * f) if light else (h_hi + (h_lo - h_hi) * f)
            C = cs[i] if light else cs[4 - i]
            steps.append(oklch(L, C, H % 360))
        out[mode] = steps
    return out


SPECS = [
    dict(id="neel", name="Indigo on cotton",
         source="Vat indigo (neel) printed on undyed khadi cotton, with madder red: the oldest dye pair in Indian textiles.",
         where="Indigo masthead; warm cotton page; map from grey-blue to deep indigo; madder outlines the state.",
         risk="Still a blue map, so it is the smallest step from today; the character comes from the warm ground and greyed indigo.",
         tint=(0.012, 80),
         light=dict(bg="#f4efe4", ink="#1a2233", hdr="#1e2a45", hdrink="#f4efe4"),
         dark=dict(bg="#14181f", ink="#e8e2d4", hdr="#0d1017", hdrink="#e8e2d4"),
         s1=(0.13, 262), s2=(0.14, 35), hl=(0.16, 32),
         ramp_h=(235, 268), ramp_c=[0.05, 0.08, 0.10, 0.11, 0.10], ramp_end=(0.29, 0.90)),
    dict(id="miniature", name="Miniature pigments",
         source="Pigments of Indian miniature painting on wasli paper: harital yellow, malachite green, lapis blue, hinglu vermilion, kajal black.",
         where="Kajal-black masthead; paper page; map runs harital to malachite to lapis; vermilion outlines the state.",
         risk="The map uses three hues (like viridis), which breaks our one-hue map rule but is the easiest ramp to read with colour blindness. Never put the yellow-green next to saffron, or it reads as the flag.",
         tint=(0.018, 85),
         light=dict(bg="#f5eedc", ink="#1e1b18", hdr="#1e1b18", hdrink="#f5eedc"),
         dark=dict(bg="#17171a", ink="#efe8d6", hdr="#0e0e10", hdrink="#efe8d6"),
         s1=(0.12, 250), s2=(0.15, 33), hl=(0.17, 31),
         ramp_h=(100, 255), ramp_c=[0.10, 0.10, 0.09, 0.09, 0.09], ramp_end=(0.33, 0.92)),
    dict(id="laterite", name="Laterite and limewash",
         source="Konkan laterite stone and terracotta against limewashed walls; the material of coastal Maharashtra, Goa and Kerala.",
         where="Charcoal masthead; limewash page; map in laterite reds; sea-slate links and outline.",
         risk="Rust tones sit near ThePrint and Mint; a red-brown map can read as a warning on some topics.",
         tint=(0.012, 60),
         light=dict(bg="#f5f1e8", ink="#2a211c", hdr="#2a211c", hdrink="#f5f1e8"),
         dark=dict(bg="#1c1714", ink="#f0e8de", hdr="#100d0b", hdrink="#f0e8de"),
         s1=(0.11, 230), s2=(0.15, 42), hl=(0.12, 228),
         ramp_h=(62, 36), ramp_c=[0.07, 0.10, 0.12, 0.12, 0.09], ramp_end=(0.30, 0.90)),
    dict(id="ink", name="Ink and one red",
         source="Letterpress newsprint: black ink on grey newsprint, with one vermilion for the thing that matters.",
         where="Black masthead; cool newsprint page; map in neutral greys; only the page’s own state is red. Links and buttons are ink.",
         risk="A grey map can feel flat; the red is in the same family as Scroll and Business Standard, so it must stay rare.",
         tint=(0.004, 250),
         light=dict(bg="#f1f1ef", ink="#141414", hdr="#141414", hdrink="#f1f1ef", override=dict(s1="#141414", hdrmuted="#a9a9a6", note="#4a4a47", noteb="#e4e4e1")),
         dark=dict(bg="#121212", ink="#ebebe8", hdr="#000000", hdrink="#ebebe8", override=dict(s1="#ebebe8", hdrmuted="#9d9d9a", note="#c8c8c5", noteb="#262626")),
         s1=(0.0, 0), s2=(0.006, 250), hl=(0.19, 30), hl_target=(4.95, 4.6),
         ramp_h=(250, 250), ramp_c=[0.006, 0.006, 0.006, 0.006, 0.006], ramp_end=(0.27, 0.93),
         css=".indiamap .mine .shape{fill:var(--hl)!important}.indiamap .mine .ring{stroke:var(--ink)!important;stroke-width:1.5!important}"),
    dict(id="poster", name="Teal and marigold",
         source="The Poster share card you chose (deep teal with marigold), carried onto the page so card and page are one brand; moss-to-teal map like wet concrete in the monsoon.",
         where="Deep teal masthead (same as the card); concrete page; moss-to-teal map; marigold outlines the state.",
         risk="Teal is close to Hindustan Times and IndiaSpend; marigold is too light for text, so links use the card’s petrol blue.",
         tint=(0.010, 150),
         light=dict(bg="#eeede7", ink="#1c2224", hdr="#123f45", hdrink="#f3f1eb"),
         dark=dict(bg="#151a1a", ink="#e6e7e1", hdr="#0b1416", hdrink="#e6e7e1"),
         s1=(0.12, 240), s2=(0.14, 75), hl=(0.15, 75),
         ramp_h=(165, 200), ramp_c=[0.05, 0.07, 0.08, 0.08, 0.07], ramp_end=(0.31, 0.90)),
]
PALETTES = [make(s) for s in SPECS]
INK = next(p for p in PALETTES if p["id"] == "ink")  # the house palette


# Colour palette: every colour on the page comes from here (see docs/design-system.md).
# hdr* = masthead band; hl = outline of the page's own state on the map; t0..t4 = map ramp (light to dark in the light theme), ti* = text on each step.
TOKENS = ("bg", "surface", "ink", "ink2", "muted", "line", "s1", "s2", "bar", "note", "noteb", "nd", "hdr", "hdrink", "hdrmuted", "hl")
CURRENT = {
    "id": "current", "name": "Current (sea blue)",
    "light": dict(bg="#f5f7f6", surface="#ffffff", ink="#17252b", ink2="#3f5157", muted="#5a6b70", line="#d6dedd", s1="#1d5c96",
                  s2="#b5651d", bar="#c9d3d4", note="#7a4a12", noteb="#fbf1e4", nd="#e3e8e8", hdr="#ffffff", hdrink="#17252b", hdrmuted="#3f5157", hl="#b5651d"),
    "dark": dict(bg="#14191c", surface="#1b2226", ink="#e8eef0", ink2="#c0ccd0", muted="#93a3a8", line="#2d383d", s1="#5f9fe0",
                 s2="#cf7f3a", bar="#3a474c", note="#f0c58c", noteb="#2a2115", nd="#2a3337", hdr="#1b2226", hdrink="#e8eef0", hdrmuted="#c0ccd0", hl="#cf7f3a"),
    "ramp_light": ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"],
    "ramp_dark": ["#1d3550", "#1f4f86", "#2f7fd6", "#6aabf1", "#cce3fd"],
}


def _lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _vars(theme, ramp):
    v = [f"--{k}:{theme[k]}" for k in TOKENS]
    for i, c in enumerate(ramp):  # text on a map step: whichever of ink/white reads better
        ink = max(("#ffffff", theme["ink"] if _lum(theme["ink"]) < .2 else "#111111"), key=lambda t: contrast(t, c))
        v += [f"--t{i}:{c}", f"--ti{i}:{ink}"]
    return ";".join(v)


def palette_css(p):
    light, dark = _vars(p["light"], p["ramp_light"]), _vars(p["dark"], p["ramp_dark"])
    return (f':root{{{light};--fd:"Anek Latin",system-ui,sans-serif;--fb:"Anek Latin",system-ui,sans-serif}}\n'
            f"@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{dark};color-scheme:dark}}}}\n"
            f":root[data-theme=dark]{{{dark};color-scheme:dark}}\n")


