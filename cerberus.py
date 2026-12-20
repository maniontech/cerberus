"""Sanitized, independently runnable Cerberus briefing demo (Python standard library)."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from difflib import SequenceMatcher
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Callable
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

MAX_BYTES = 1_000_000
SOURCE_NAME = re.compile(r"^[a-zA-Z0-9_-]{1,50}$")
# Intentionally fictional headlines; the default demonstration never joins the network.
DEMO_FEEDS = {
    "market-demo": b"""<rss><channel>
      <item><title>Sample market data: weekly research notes</title><link>https://example.com/market</link></item>
      <item><title>Sample market data: monitoring status</title><link>https://example.com/status</link></item>
    </channel></rss>""",
    "operations-demo": b"""<rss><channel>
      <item><title>Sample logistics: port operations update</title><link>https://example.com/logistics</link></item>
      <item><title>Sample market data: weekly research notes</title><link>https://example.com/duplicate</link></item>
    </channel></rss>""",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_rss(raw: bytes) -> list[dict[str, str]]:
    """Normalize a bounded RSS response, keeping valid HTTP(S) entry links."""
    if len(raw) > MAX_BYTES:
        raise ValueError("Feed exceeds size limit")
    root = ET.fromstring(raw)
    if root.tag.rsplit("}", 1)[-1] != "rss":
        raise ValueError("Expected an RSS feed")
    rows = []
    for item in root.findall("./channel/item"):
        title = " ".join((item.findtext("title") or "").split())
        link = (item.findtext("link") or "").strip()
        if title and urlsplit(link).scheme in {"https", "http"} and urlsplit(link).netloc:
            rows.append({"title": title, "link": link})
    return rows


def cache_path(directory: Path, source: str) -> Path:
    if not SOURCE_NAME.fullmatch(source):
        raise ValueError("Invalid source name")
    return directory / f"{source}.json"


def save_snapshot(path: Path, data: dict) -> None:
    """Replace a completed JSON snapshot atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as tmp:
        name = Path(tmp.name)
        try:
            json.dump(data, tmp, indent=2)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            name.unlink(missing_ok=True)
            raise
    try:
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


def load_snapshot(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data.get("retrieved_at"), str) or not isinstance(data.get("items"), list):
            return None
        if not all(isinstance(i, dict) and isinstance(i.get("title"), str)
                   and isinstance(i.get("link"), str) for i in data["items"]):
            return None
        return data
    except (OSError, TypeError, AttributeError, ValueError):
        return None


def refresh_source(source: str, directory: Path, fetch: Callable[[], bytes] | None) -> dict:
    """Fetch, cache, or surface unavailable state. Offline mode passes fetch=None."""
    path = cache_path(directory, source)
    reason = "Offline mode"
    if fetch is not None:
        try:
            data = {"retrieved_at": utc_now(), "items": parse_rss(fetch())}
            save_snapshot(path, data)
            return {"source": source, "state": "fresh", **data}
        except (OSError, ValueError, ET.ParseError) as error:
            reason = type(error).__name__
    saved = load_snapshot(path)
    if saved is not None:
        return {"source": source, "state": "cached", "reason": reason, **saved}
    return {"source": source, "state": "unavailable", "reason": reason,
            "retrieved_at": None, "items": []}


def fetch_https(url: str) -> bytes:
    """An opt-in external data retrieval path; only HTTPS URLs are accepted."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Expected a public HTTPS RSS URL")
    request = Request(url, headers={"User-Agent": "CerberusPortfolioDemo/1.0"})
    with urlopen(request, timeout=8) as response:
        if urlsplit(response.geturl()).scheme != "https":
            raise ValueError("HTTPS redirect required")
        result = response.read(MAX_BYTES + 1)
    if len(result) > MAX_BYTES:
        raise ValueError("Feed exceeds size limit")
    return result


def collect(loaders: dict[str, Callable[[], bytes] | None], cache: Path) -> list[dict]:
    """Retrieve independent sources concurrently, in deterministic presentation order."""
    if not loaders:
        return []
    with ThreadPoolExecutor(max_workers=min(4, len(loaders))) as pool:
        jobs = {name: pool.submit(refresh_source, name, cache, loader)
                for name, loader in loaders.items()}
        return [jobs[name].result() for name in sorted(jobs)]


def deduplicate(sources: list[dict]) -> list[dict]:
    seen: list[str] = []
    result = []
    for source in sources:
        for item in source["items"]:
            key = " ".join(re.findall(r"[a-z0-9]+", item["title"].lower()))
            if any(SequenceMatcher(None, key, other).ratio() > 0.85 for other in seen):
                continue
            seen.append(key)
            result.append({**item, "source": source["source"], "state": source["state"]})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, default=Path(".cerberus-demo-cache"))
    parser.add_argument("--offline", action="store_true", help="Read saved snapshots only")
    parser.add_argument("--source", action="append", default=[], metavar="NAME=HTTPS_URL",
                        help="Optional public RSS source; default is fictional fixtures")
    parser.add_argument("--json", action="store_true", help="Print structured briefing")
    args = parser.parse_args()
    loaders = {}
    for spec in args.source:
        name, sep, url = spec.partition("=")
        if not sep or not SOURCE_NAME.fullmatch(name):
            parser.error("Use --source NAME=HTTPS_URL with a simple source name")
        loaders[name] = None if args.offline else lambda url=url: fetch_https(url)
    if not loaders:
        loaders = {name: None if args.offline else lambda raw=raw: raw
                   for name, raw in DEMO_FEEDS.items()}
    sources = collect(loaders, args.cache_dir)
    items = deduplicate(sources)
    if args.json:
        print(json.dumps({"mode": "configured feeds" if args.source else "fictional fixtures",
                          "sources": sources, "headlines": items}, indent=2))
    else:
        print("CERBERUS | Public demonstration")
        print("Source status:")
        for source in sources:
            print(f"  {source['source']}: {source['state']} | {source['retrieved_at'] or 'no snapshot'}")
        print("Briefing:")
        for item in items:
            print(f"  - {item['title']} [{item['state']}]")
        if not items:
            print("  No available stories.")


if __name__ == "__main__":
    main()
