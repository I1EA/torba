"""Parse ONSSA index HTML into homologation rows.

The live page is an ASP.NET form. Tables are recognised by their French
headers, not by a brittle control id, so a small layout change still parses.
Row spans, which the site uses when one product has several crops, are expanded.
"""

from __future__ import annotations

import re

from bs4 import BeautifulSoup
from bs4.element import Tag

from torba.onssa import OnssaUse, use_from_mapping
from torba.textutil import fold

_POSTBACK = re.compile(r"__doPostBack\(\s*'([^']*)'\s*,\s*'([^']*)'\s*\)")
_PAGE_NUMBER = re.compile(r"Page\$(\d+)$")

# Header text, already folded and stripped of apostrophes and degree signs.
_HEADER_MAP: dict[str, str] = {
    "produit": "product",
    "nom commercial": "product",
    "nom du produit": "product",
    "denomination": "product",
    "matiere active": "active_substance",
    "matieres actives": "active_substance",
    "substance active": "active_substance",
    "teneur": "concentration",
    "concentration": "concentration",
    "formulation": "formulation",
    "detenteur": "holder",
    "titulaire": "holder",
    "culture": "crop",
    "organisme nuisible": "target",
    "ennemi": "target",
    "cible": "target",
    "ravageur": "target",
    "usage": "target",
    "dose": "dose",
    "dar": "dar",
    "delai avant recolte": "dar",
    "delai avant recolte (j)": "dar",
    "nombre dapplications": "applications",
    "nombre dapplication": "applications",
    "nbre application": "applications",
    "nbre dapplications": "applications",
    "applications": "applications",
    "n homologation": "homologation_number",
    "ndeg homologation": "homologation_number",
    "numero homologation": "homologation_number",
    "numero dhomologation": "homologation_number",
    "n dhomologation": "homologation_number",
    "valable jusquau": "expiry",
    "date de fin": "expiry",
    "date fin homologation": "expiry",
    "echeance": "expiry",
    "expiration": "expiry",
    "date expiration": "expiry",
}

_SPECIFICITY = {
    "organisme nuisible": 4,
    "ennemi": 4,
    "cible": 3,
    "ravageur": 3,
    "usage": 1,
}

_SECTION_LABELS = frozenset(
    {
        "nom commercial",
        "matiere active",
        "categorie",
        "usage",
        "culture",
        "organisme nuisible",
        "detenteur",
        "fournisseur",
        "recherche multicritere",
    }
)

_ENTRY_PREFERENCE = (
    "ctl00$CPHCorps$lnkRech8",
    "ctl00$CPHCorps$ln2Rech8",
    "ctl00$CPHCorps$lnkrech9",
    "ctl00$CPHCorps$ln2rech9",
)


class FormState:
    """Hidden ASP.NET fields needed to post the next page."""

    def __init__(
        self,
        viewstate: str = "",
        viewstate_generator: str = "",
        event_validation: str = "",
        previous_page: str = "",
    ) -> None:
        self.viewstate = viewstate
        self.viewstate_generator = viewstate_generator
        self.event_validation = event_validation
        self.previous_page = previous_page

    def as_fields(self, target: str, argument: str) -> dict[str, str]:
        fields = {
            "__EVENTTARGET": target,
            "__EVENTARGUMENT": argument,
            "__VIEWSTATE": self.viewstate,
            "__VIEWSTATEGENERATOR": self.viewstate_generator,
        }
        if self.event_validation:
            fields["__EVENTVALIDATION"] = self.event_validation
        if self.previous_page:
            fields["__PREVIOUSPAGE"] = self.previous_page
        return fields


def _hidden(soup: BeautifulSoup, name: str) -> str:
    tag = soup.find("input", attrs={"name": name})
    if tag is None:
        return ""
    value = tag.get("value")
    return value.strip() if isinstance(value, str) else ""


def extract_form_state(html: str) -> FormState:
    """Read ``__VIEWSTATE`` and the other hidden fields from a page."""
    soup = BeautifulSoup(html or "", "html.parser")
    return FormState(
        viewstate=_hidden(soup, "__VIEWSTATE"),
        viewstate_generator=_hidden(soup, "__VIEWSTATEGENERATOR"),
        event_validation=_hidden(soup, "__EVENTVALIDATION"),
        previous_page=_hidden(soup, "__PREVIOUSPAGE"),
    )


def _header_key(label: str) -> str:
    text = fold(label).replace("'", "").replace("’", "").replace("°", "")
    text = text.replace("nº", "n").replace("n°", "n")
    return " ".join(text.split())


def _span(value: object, default: int = 1) -> int:
    try:
        parsed = int(str(value or default))
    except ValueError:
        return default
    return parsed if parsed > 0 else default


def _expand_table(table: Tag) -> list[list[str]]:
    """Turn a table into a grid, copying ``rowspan`` and ``colspan`` cells down and across."""
    grid: list[list[str]] = []
    pending: dict[tuple[int, int], str] = {}
    for row_index, tr in enumerate(table.find_all("tr")):
        grid.append([])
        column = 0
        for cell in tr.find_all(["th", "td"], recursive=False):
            while (row_index, column) in pending:
                grid[row_index].append(pending.pop((row_index, column)))
                column += 1
            text = " ".join(cell.get_text(" ", strip=True).split())
            rowspan = _span(cell.get("rowspan"))
            colspan = _span(cell.get("colspan"))
            for offset in range(colspan):
                grid[row_index].append(text)
                for extra in range(1, rowspan):
                    pending[(row_index + extra, column + offset)] = text
            column += colspan
        while (row_index, column) in pending:
            grid[row_index].append(pending.pop((row_index, column)))
            column += 1
    return grid


def _map_headers(header: list[str]) -> dict[str, int] | None:
    chosen: dict[str, tuple[int, int]] = {}
    for index, label in enumerate(header):
        key = _header_key(label)
        field = _HEADER_MAP.get(key)
        if not field:
            continue
        score = _SPECIFICITY.get(key, 2)
        current = chosen.get(field)
        if current is None or score > current[1]:
            chosen[field] = (index, score)
    if "product" not in chosen and "active_substance" not in chosen:
        return None
    if len(chosen) < 3:
        return None
    return {field: index for field, (index, _score) in chosen.items()}


def parse_usage_rows(html: str) -> list[OnssaUse]:
    """Extract homologation uses from every matching table on the page."""
    soup = BeautifulSoup(html or "", "html.parser")
    uses: list[OnssaUse] = []
    for table in soup.find_all("table"):
        grid = _expand_table(table)
        header_index = None
        columns: dict[str, int] | None = None
        for index, row in enumerate(grid[:6]):
            mapped = _map_headers(row)
            if mapped is not None:
                header_index = index
                columns = mapped
                break
        if header_index is None or columns is None:
            continue
        for row in grid[header_index + 1 :]:
            if _map_headers(row) is not None:
                continue
            raw = {
                field: row[index] if index < len(row) else ""
                for field, index in columns.items()
            }
            use = use_from_mapping(raw)
            if use is not None:
                uses.append(use)
    return uses


def _postbacks(html: str) -> list[tuple[str, str, str]]:
    soup = BeautifulSoup(html or "", "html.parser")
    found: list[tuple[str, str, str]] = []
    for anchor in soup.find_all("a", href=True):
        href = anchor.get("href")
        if not isinstance(href, str):
            continue
        match = _POSTBACK.search(href)
        if not match:
            continue
        text = " ".join(anchor.get_text(" ", strip=True).split())
        found.append((match.group(1), match.group(2), text))
    return found


def entry_target(html: str) -> tuple[str, str] | None:
    """Pick the commercial-name section, which lists homologated products."""
    available = {(target, argument) for target, argument, _text in _postbacks(html)}
    for target in _ENTRY_PREFERENCE:
        if (target, "") in available:
            return target, ""
    for target, argument, _text in _postbacks(html):
        if "Rech8" in target or "rech8" in target:
            return target, argument
    return None


def next_page(html: str, seen_numbers: set[int] | None = None) -> tuple[str, str] | None:
    """Return the next GridView page that has not been collected yet.

    Numbered ``Page$N`` links are preferred. ``Page$Next`` is used when the
    pager only exposes a next control. ``Page$1`` is treated as the page
    already on screen when ``seen_numbers`` contains ``1``.
    """
    already = seen_numbers or set()
    numbered: list[tuple[int, str, str]] = []
    following: tuple[str, str] | None = None
    for target, argument, _text in _postbacks(html):
        match = _PAGE_NUMBER.fullmatch(argument)
        if match:
            number = int(match.group(1))
            if number not in already:
                numbered.append((number, target, argument))
        elif argument == "Page$Next":
            following = (target, argument)
    if numbered:
        numbered.sort()
        return numbered[0][1], numbered[0][2]
    return following


def letter_targets(html: str) -> list[tuple[str, str]]:
    """Return A–Z postbacks when the section is an alphabetical index."""
    letters: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for target, argument, text in _postbacks(html):
        if len(text) == 1 and text.isalpha() and (target, argument) not in seen:
            seen.add((target, argument))
            letters.append((target, argument))
    return letters


def detail_targets(html: str) -> list[tuple[str, str]]:
    """Return product-detail postbacks, skipping the section menu and the pager."""
    details: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for target, argument, text in _postbacks(html):
        folded = fold(text)
        if argument.startswith("Page$") or folded in _SECTION_LABELS:
            continue
        if len(text) < 3 or "CPHCorps" not in target:
            continue
        if (target, argument) in seen:
            continue
        seen.add((target, argument))
        details.append((target, argument))
    return details
