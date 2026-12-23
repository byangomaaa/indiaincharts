from datetime import date

import pytest
from conftest import DATA

from indicharts_pipeline import tables
from indicharts_pipeline.pages import fmt, slugs


def test_indian_grouping():
    assert fmt.indian(5100597) == "51,00,597"
    assert fmt.indian(347903) == "3,47,903"
    assert fmt.indian(999) == "999"
    assert fmt.indian(-1234567.5, 1) == "-12,34,567.5"


def test_lakh_crore_and_one_decimal():
    assert fmt.lakh_crore(5100597) == "51.01"
    assert fmt.lakh_crore(4622138, 1) == "46.2"
    assert fmt.one(-9.53) == "−9.5"
    assert fmt.pct(7.92) == "+7.9%"
    assert fmt.pct(-9.5) == "−9.5%"


def test_ordinal():
    assert [fmt.ordinal(n) for n in (1, 2, 3, 4, 11, 12, 13, 21, 22, 32)] == [
        "1st", "2nd", "3rd", "4th", "11th", "12th", "13th", "21st", "22nd", "32nd"]


def test_dates_and_spans():
    assert fmt.date_long(date(2026, 11, 30)) == "30 November 2026"
    assert fmt.date_long(date(2023, 7, 7)) == "7 July 2023"
    assert fmt.year_span("2011-12", "2024-25") == "2011–12 to 2024–25"


def test_every_state_in_geography_has_a_permanent_slug():
    ids = {r["id"] for r in tables.read(DATA / "geography.csv") if r["type"] != "country"}
    assert ids == set(slugs.SLUGS)
    assert len(set(slugs.SLUGS.values())) == len(slugs.SLUGS)
    for s in slugs.SLUGS.values():
        assert s == s.lower() and " " not in s and "&" not in s
    assert slugs.slug("27") == "maharashtra"
    assert slugs.slug("38") == "dadra-and-nagar-haveli-and-daman-and-diu"
    assert slugs.slug("32") == "kerala"  # permanent even after the Keralam rename
    assert slugs.page_id_state("18") == "gsdp-assam"
    with pytest.raises(KeyError, match="99"):
        slugs.slug("99")


def test_possessive_names_ending_in_s_take_an_apostrophe_only():
    assert fmt.poss("Goa") == "Goa's"
    assert fmt.poss("Andaman and Nicobar Islands") == "Andaman and Nicobar Islands'"
    assert fmt.poss("Goa", "’") == "Goa’s"
    assert fmt.poss("Andaman and Nicobar Islands", "’") == "Andaman and Nicobar Islands’"
