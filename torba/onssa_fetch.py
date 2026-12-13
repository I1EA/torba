"""Download the official ONSSA index, one ASP.NET page at a time.

The public site often closes the connection for visitors outside Morocco.
Callers should treat a network failure as "try again from Morocco", and this
module refuses to replace a saved index with an empty file.
"""

from __future__ import annotations

import csv
import re
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol
from urllib.parse import urljoin, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from torba.onssa import COLUMNS, SOURCE_URL, OnssaUse, dedupe_uses
from torba.onssa_parse import (
    FormState,
    detail_targets,
    entry_target,
    extract_form_state,
    letter_targets,
    next_page,
    parse_usage_rows,
)
from torba.paths import ONSSA_PATH

_PAGE_NUMBER = re.compile(r"Page\$(\d+)$")

USER_AGENT = (
    "TorbaPesticideSafety/1.0 (+https://github.com/I1EA/torba; educational offline copy)"
)
_MOROCCO_HINT = (
    "Could not read the ONSSA index. The site often refuses connections from "
    "outside Morocco: the TLS handshake is closed or the page comes back empty. "
    "Run this script again from a Moroccan network connection."
)


class OnssaFetchError(RuntimeError):
    """The index could not be downloaded or contained no usage table."""


class PageTransport(Protocol):
    """GET and POST the ONSSA form. Tests use a fake; the script uses requests."""

    def get(self, url: str) -> str: ...

    def post(self, url: str, data: dict[str, str]) -> str: ...


def _progress_print(message: str) -> None:
    print(message, flush=True)


def crawl_index(
    transport: PageTransport,
    *,
    url: str = SOURCE_URL,
    delay: float = 1.5,
    max_pages: int = 2500,
    sleep: Callable[[float], None] | None = None,
    progress: Callable[[str], None] | None = None,
) -> list[OnssaUse]:
    """Walk the commercial-name section and collect usage rows.

    Paging uses the latest ``__VIEWSTATE``. Letter indexes and product-detail
    links are followed only when the current page has no usage table yet.
    ``delay`` seconds are waited before every POST so the script stays polite.
    """
    pause = sleep or time.sleep
    log = progress or _progress_print
    pages_used = 0
    holder: list[FormState] = []

    def step(target: str, argument: str) -> str:
        nonlocal pages_used
        pages_used += 1
        if pages_used > max_pages:
            raise OnssaFetchError(
                f"Stopped after {max_pages} pages so the site is not overloaded. "
                "Re-run with a higher --max-pages if the index is larger."
            )
        if delay > 0:
            pause(delay)
        html = transport.post(url, holder[0].as_fields(target, argument))
        new_state = extract_form_state(html)
        if not new_state.viewstate:
            raise OnssaFetchError(_MOROCCO_HINT)
        holder[0] = new_state
        log(f"Fetched {target} {argument}".strip())
        return html

    try:
        landing = transport.get(url)
    except OnssaFetchError:
        raise
    except Exception as exc:
        raise OnssaFetchError(_MOROCCO_HINT) from exc
    state = extract_form_state(landing)
    if not state.viewstate.strip():
        raise OnssaFetchError(_MOROCCO_HINT)
    holder.append(state)
    html = landing
    entry = entry_target(html)
    if entry is not None:
        html = step(entry[0], entry[1])

    rows: list[OnssaUse] = []
    if parse_usage_rows(html) or next_page(html, {1}):
        rows.extend(_drain_pager(html, step))
    else:
        letters = letter_targets(html)
        if letters:
            for target, argument in letters:
                page = step(target, argument)
                rows.extend(_collect_letter_page(page, step))
        else:
            rows.extend(_open_details(html, step))
    unique = dedupe_uses(rows)
    log(f"Parsed {len(unique)} usage rows from {pages_used} posts.")
    return unique


def _page_signature(rows: list[OnssaUse]) -> tuple[tuple[str, ...], ...]:
    return tuple(
        (row.product, row.active_substance, row.crop, row.target, row.dose, row.dar)
        for row in rows
    )


def _drain_pager(html: str, step: Callable[[str, str], str]) -> list[OnssaUse]:
    found: list[OnssaUse] = []
    seen_numbers = {1}
    previous: tuple[tuple[str, ...], ...] | None = None
    while True:
        page_rows = parse_usage_rows(html)
        signature = _page_signature(page_rows)
        if previous is not None and signature == previous:
            return found
        previous = signature
        found.extend(page_rows)
        nxt = next_page(html, seen_numbers)
        if nxt is None:
            return found
        match = _PAGE_NUMBER.fullmatch(nxt[1])
        if match:
            seen_numbers.add(int(match.group(1)))
        else:
            seen_numbers.add(max(seen_numbers) + 1)
        html = step(nxt[0], nxt[1])


def _open_details(html: str, step: Callable[[str, str], str]) -> list[OnssaUse]:
    found: list[OnssaUse] = []
    for target, argument in detail_targets(html):
        page = step(target, argument)
        found.extend(_drain_pager(page, step))
    return found


def _collect_letter_page(html: str, step: Callable[[str, str], str]) -> list[OnssaUse]:
    if parse_usage_rows(html) or next_page(html, {1}):
        return _drain_pager(html, step)
    return _open_details(html, step)


def write_index(
    uses: list[OnssaUse],
    path: Path | None = None,
    *,
    fetched_at: str | None = None,
    source_url: str = SOURCE_URL,
) -> Path:
    """Write the index atomically. An empty download does not replace the file."""
    if not uses:
        raise OnssaFetchError(
            "No usage rows were parsed, so the saved index was left unchanged. "
            "The page layout may have changed, or the response was a block page."
        )
    destination = Path(path) if path is not None else ONSSA_PATH
    destination.parent.mkdir(parents=True, exist_ok=True)
    stamp = fetched_at or datetime.now(UTC).date().isoformat()
    temporary = destination.with_suffix(".csv.tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for use in uses:
            record = use.as_dict()
            record["fetched_at"] = stamp
            record["source_url"] = source_url
            writer.writerow(record)
    temporary.replace(destination)
    return destination


class RequestsTransport:
    """Polite requests session: identifiable user agent, timeouts, and retries."""

    def __init__(self, user_agent: str = USER_AGENT) -> None:
        retry = Retry(
            total=3,
            backoff_factor=1.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET", "HEAD", "POST"}),
        )
        self.session = requests.Session()
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)
        self.session.headers.update(
            {
                "User-Agent": user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "fr-FR,fr;q=0.9,ar;q=0.8,en;q=0.7",
            }
        )

    def get(self, url: str) -> str:
        try:
            response = self.session.get(url, timeout=(10, 45))
            response.raise_for_status()
        except requests.RequestException as exc:
            raise OnssaFetchError(_MOROCCO_HINT) from exc
        response.encoding = response.encoding or "utf-8"
        return response.text

    def post(self, url: str, data: dict[str, str]) -> str:
        try:
            response = self.session.post(
                url,
                data=data,
                timeout=(10, 45),
                headers={"Referer": url},
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise OnssaFetchError(_MOROCCO_HINT) from exc
        response.encoding = response.encoding or "utf-8"
        return response.text


def robots_allows(session: requests.Session, page_url: str) -> bool:
    """Return False only when robots.txt clearly disallows the index page.

    A missing or unreachable robots file does not block the download: the
    site often refuses the connection entirely, and that is reported later.
    """
    robots_url = urljoin(page_url, "/robots.txt")
    path = urlparse(page_url).path or "/"
    try:
        response = session.get(robots_url, timeout=(10, 20))
    except requests.RequestException:
        return True
    if response.status_code == 404 or not response.text.strip():
        return True
    if response.status_code != 200:
        return True
    agent = "*"
    disallows: list[str] = []
    relevant = False
    for raw_line in response.text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        if key.lower() == "user-agent":
            if relevant and disallows:
                break
            agent = value.casefold()
            relevant = agent == "*"
            if relevant:
                disallows = []
            continue
        if relevant and key.lower() == "disallow" and value:
            disallows.append(value)
    for rule in disallows:
        if path.startswith(rule):
            return False
    return True
