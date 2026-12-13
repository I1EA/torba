"""Download the official ONSSA phytosanitary index into ``data/onssa_index.csv``.

The script posts the ASP.NET form one page at a time, waits between requests,
and sends a clear user agent. ONSSA often blocks connections from outside
Morocco. When that happens the script stops with an error and does not replace
a previously saved index.

    python scripts/update_onssa.py
    python scripts/update_onssa.py --delay 2 --max-pages 2500
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from torba.onssa import SOURCE_URL  # noqa: E402
from torba.onssa_fetch import (  # noqa: E402
    OnssaFetchError,
    RequestsTransport,
    crawl_index,
    robots_allows,
    write_index,
)
from torba.paths import ONSSA_PATH  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Update Torba's offline ONSSA homologation index.")
    parser.add_argument("--output", type=Path, default=ONSSA_PATH, help="CSV path to write.")
    parser.add_argument("--url", default=SOURCE_URL, help="Official index URL.")
    parser.add_argument("--delay", type=float, default=1.5, help="Seconds to wait before each POST.")
    parser.add_argument("--max-pages", type=int, default=2500, help="Safety cap on form posts.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.delay < 0.5:
        print("The delay must be at least 0.5 seconds.", file=sys.stderr)
        return 2
    transport = RequestsTransport()
    if not robots_allows(transport.session, args.url):
        print(f"robots.txt disallows {args.url}. Not downloading.", file=sys.stderr)
        return 2
    try:
        uses = crawl_index(
            transport,
            url=args.url,
            delay=args.delay,
            max_pages=args.max_pages,
        )
        path = write_index(uses, args.output, source_url=args.url)
    except OnssaFetchError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"Wrote {len(uses)} usage rows to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
