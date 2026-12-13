"""Parser and lookup tests for the offline ONSSA index.

The HTML fixtures are invented rows. They are not a copy of the live index.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from torba.onssa import load_index, lookup_onssa
from torba.onssa_fetch import OnssaFetchError, crawl_index, write_index
from torba.onssa_parse import extract_form_state, next_page, parse_usage_rows

FIXTURES = Path(__file__).parent / "fixtures"
ENTRY = ("ctl00$CPHCorps$lnkRech8", "")
PAGE_2 = ("ctl00$CPHCorps$gvUsages", "Page$2")


class FakeTransport:
    def __init__(self) -> None:
        self.pages = {
            "GET": (FIXTURES / "onssa_landing.html").read_text(encoding="utf-8"),
            ENTRY: (FIXTURES / "onssa_page.html").read_text(encoding="utf-8"),
            PAGE_2: (FIXTURES / "onssa_page2.html").read_text(encoding="utf-8"),
        }
        self.calls: list[tuple[str, object]] = []

    def get(self, url: str) -> str:
        self.calls.append(("GET", url))
        return self.pages["GET"]

    def post(self, url: str, data: dict[str, str]) -> str:
        key = (data["__EVENTTARGET"], data["__EVENTARGUMENT"])
        self.calls.append(("POST", key))
        assert data["__VIEWSTATE"]
        return self.pages[key]


def test_parser_expands_rowspan_and_reads_headers() -> None:
    html = (FIXTURES / "onssa_page.html").read_text(encoding="utf-8")
    state = extract_form_state(html)
    assert state.viewstate == "PAGE1_STATE"
    rows = parse_usage_rows(html)
    assert len(rows) == 3
    tomato, potato, other = rows
    assert tomato.product == "FIXTURE-ONE"
    assert tomato.crop == "Tomate"
    assert tomato.dose == "1 L/ha"
    assert tomato.dar == "7"
    assert tomato.homologation_number == "FIX-0001"
    assert potato.product == "FIXTURE-ONE"
    assert potato.active_substance == "fixture-substance"
    assert potato.crop == "Pomme de terre"
    assert potato.expiry == "01/01/2030"
    assert other.product == "FIXTURE-TWO"
    assert next_page(html, {1}) == PAGE_2


def test_crawl_follows_viewstate_pages_and_waits() -> None:
    transport = FakeTransport()
    waited: list[float] = []
    rows = crawl_index(
        transport,
        delay=1.25,
        sleep=waited.append,
        progress=lambda _message: None,
    )
    assert [call[0] for call in transport.calls] == ["GET", "POST", "POST"]
    assert transport.calls[1][1] == ENTRY
    assert transport.calls[2][1] == PAGE_2
    assert waited == [1.25, 1.25]
    assert [row.product for row in rows] == ["FIXTURE-ONE", "FIXTURE-ONE", "FIXTURE-TWO", "FIXTURE-THREE"]


def test_empty_download_does_not_replace_a_saved_index(tmp_path: Path) -> None:
    destination = tmp_path / "onssa_index.csv"
    destination.write_text("product,active_substance\nkeep-me,substance\n", encoding="utf-8")
    with pytest.raises(OnssaFetchError):
        write_index([], destination)
    assert "keep-me" in destination.read_text(encoding="utf-8")


def test_lookup_matches_product_or_substance_not_crop(tmp_path: Path) -> None:
    transport = FakeTransport()
    rows = crawl_index(transport, delay=0, sleep=lambda _seconds: None, progress=lambda _message: None)
    path = write_index(rows, tmp_path / "onssa_index.csv", fetched_at="2026-12-13")
    loaded = load_index(path)
    assert loaded[0].fetched_at == "2026-12-13"
    assert loaded[0].source_url.startswith("https://eservice.onssa.gov.ma/")

    by_product = lookup_onssa(loaded, "fixture-one")
    assert by_product.product_count == 1
    assert {item.crop for item in by_product.matches} == {"Tomate", "Pomme de terre"}

    by_substance = lookup_onssa(loaded, "Fixture-Substance")
    assert {item.product for item in by_substance.matches} == {"FIXTURE-ONE", "FIXTURE-THREE"}

    by_crop = lookup_onssa(loaded, "Tomate")
    assert by_crop.matches == ()

    missing = lookup_onssa(loaded, "not-a-real-product")
    assert missing.matches == ()


def test_missing_index_file_is_empty(tmp_path: Path) -> None:
    assert load_index(tmp_path / "absent.csv") == []


def test_blocked_landing_page_is_an_error() -> None:
    class EmptyTransport:
        def get(self, url: str) -> str:
            return "<html></html>"

        def post(self, url: str, data: dict[str, str]) -> str:
            raise AssertionError("should not post an empty page")

    with pytest.raises(OnssaFetchError):
        crawl_index(EmptyTransport(), delay=0, sleep=lambda _seconds: None, progress=lambda _message: None)
