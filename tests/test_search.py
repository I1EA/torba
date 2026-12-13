"""Search, suggestions, and missing-product validation."""

from __future__ import annotations

from torba.db import load_catalog, search_pesticide
from torba.search import suggest_pesticide
from torba.textutil import query_status, validate_report


def test_exact_brand_and_case_insensitive_name() -> None:
    assert search_pesticide("CHLORPYRIFOS").name == "chlorpyrifos"
    assert search_pesticide("  Roundup ").name == "glyphosate"
    assert search_pesticide("Confidor").name == "imidacloprid"


def test_blank_short_and_wildcard_queries_do_not_match_everything() -> None:
    assert search_pesticide("   ") is None
    assert search_pesticide("ab") is None
    assert search_pesticide("%") is None
    assert search_pesticide("___") is None
    assert search_pesticide("100%") is None
    assert query_status(None) == "empty"
    assert query_status("a") == "short"


def test_typo_suggests_the_pesticide_not_a_brand() -> None:
    names, brands = load_catalog()
    assert suggest_pesticide("glyfosate", names, brands) == "glyphosate"
    assert suggest_pesticide("lorsbann", names, brands) == "chlorpyrifos"
    assert suggest_pesticide("glyphosate", names, brands) is None


def test_sql_fragment_is_not_executed_as_sql() -> None:
    assert search_pesticide("chlorpyrifos' OR '1'='1") is None


def test_report_requires_a_product_name() -> None:
    assert validate_report("  ") == "name_required"
    assert validate_report("Roundup", "") is None
    assert validate_report("x" * 201) == "name_too_long"
    assert validate_report("Roundup", "y" * 201) == "chemical_too_long"
