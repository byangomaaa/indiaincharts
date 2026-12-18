"""Text standard for captions, sources, notes, method and citations (spec 2026-12-17)."""
import html
import re

BANNED = ["we", "our", "you may see", "don't worry", "simply", "just", "amazing"]


def source_line(publisher, dataset, edition, release):
    tail = f", {release}" if release else ""
    return f"Source: {publisher}, {dataset} ({edition}){tail}."


def csv_credit(sources, path):
    """Credit rows for the end of a CSV download (a CSV travels without its page). Each row is one quoted field."""
    rows = [*sources, f"Compiled by IndiaInCharts, CC BY 4.0, https://indiaincharts.com{path}"]
    return "".join('"' + r.replace('"', '""') + '"\n' for r in rows)


def notes_html(notes):
    if len(notes) > 3:
        raise ValueError("at most three notes")
    for n in notes:
        if not n.endswith("."):
            raise ValueError(f"note must end with a full stop: {n!r}")
    return '<ul class="notes">' + "".join(f"<li>Note: {html.escape(n)}</li>" for n in notes) + "</ul>"


def method_html(rows):
    dl = "".join(f"<dt>{html.escape(a)}</dt><dd>{html.escape(b)}</dd>" for a, b in rows)
    return f'<dl class="method">{dl}</dl><p class="mlink"><a href="/methodology/">Methodology</a></p>'


def citation(title, path, year, accessed, data_publisher):
    return f"IndiaInCharts ({year}). {title}. https://indiaincharts.com{path} (accessed {accessed}). Data: {data_publisher}."


def banned_phrases(page_html):
    text = re.sub(r"<(script|style|summary|label)[^>]*>.*?</\1>", " ", page_html, flags=re.S)
    text = " " + html.unescape(re.sub(r"<[^>]+>", " ", text)).lower() + " "
    found = [p for p in BANNED if re.search(r"(?<![\w'])" + re.escape(p) + r"(?![\w'])", text)]
    if "?" in text:
        found.append("?")
    return found
