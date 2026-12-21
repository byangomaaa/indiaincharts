"""OKLCH <-> hex and contrast solving, for building palettes (colours.py).

OKLCH keeps lightness perceptually even, so ramps and text tokens can be set by L and checked by contrast.
CLI: python3 oklch.py #hex ...   prints L, C, H for each colour.
"""
import math
import sys


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_oklch(h):
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch(L, C, H):
    """Hex for an OKLCH colour; chroma is reduced until the colour fits in sRGB."""
    while True:
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
               -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
               -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        if all(-1e-4 <= v <= 1 + 1e-4 for v in rgb) or C <= 0:
            return "#" + "".join(f"{round(max(0, min(1, _gam(max(0, v)))) * 255):02x}" for v in rgb)
        C -= 0.002


if __name__ == "__main__":
    for h in sys.argv[1:]:
        L, C, H = hex_to_oklch(h)
        print(f"{h}  L {L:.3f}  C {C:.3f}  H {H:.0f}")


def lum(h):
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def solve_L(C, H, against, target, darker):
    """The OKLCH lightness closest to `against` that still reaches `target` contrast (darker or lighter side)."""
    lo, hi = (0.0, hex_to_oklch(against)[0]) if darker else (hex_to_oklch(against)[0], 1.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        ok = contrast(oklch(mid, C, H), against) >= target
        if darker:
            lo, hi = (mid, hi) if ok else (lo, mid)
        else:
            lo, hi = (lo, mid) if ok else (mid, hi)
    L = lo if darker else hi
    return oklch(L, C, H)
