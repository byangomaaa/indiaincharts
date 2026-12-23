"""Number and date formats used on every page (Indian conventions)."""
import re

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
MINUS = "\u2212"


def indian(n, dec=0):
    """12345678 -> 1,23,45,678 (Indian digit grouping)."""
    s = f"{abs(n):.{dec}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        whole = head + "," + tail
    return ("-" if n < 0 else "") + whole + ("." + frac if frac else "")


def lakh_crore(crore, dec=2):
    return f"{crore / 1e5:.{dec}f}"


def poss(name: str, mark: str = "'") -> str:
    """The possessive of a name: "Goa's", and "Andaman and Nicobar Islands'" for a name ending in s."""
    return name + mark + ("" if name.endswith("s") else "s")


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def pct(v, sign=True):
    return (f"{v:+.1f}" if sign else f"{v:.1f}").replace("-", MINUS) + "%"


def one(v: float) -> str:
    return f"{v:.1f}".replace("-", MINUS)


def date_long(d) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def year_span(a: str, b: str) -> str:
    return f"{a.replace('-', '–')} to {b.replace('-', '–')}"
