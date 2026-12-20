import json
from pathlib import Path
import tempfile
import unittest

from cerberus import DEMO_FEEDS, collect, deduplicate, parse_rss, refresh_source


class BriefingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cache = Path(self.tmp.name)

    def test_fresh_snapshot_then_offline(self):
        name, raw = next(iter(DEMO_FEEDS.items()))
        fresh = refresh_source(name, self.cache, lambda: raw)
        offline = refresh_source(name, self.cache, None)
        self.assertEqual(fresh["state"], "fresh")
        self.assertEqual(offline["state"], "cached")
        self.assertEqual(fresh["retrieved_at"], offline["retrieved_at"])
        self.assertEqual(fresh["items"], offline["items"])

    def test_network_failure_preserves_snapshot(self):
        name, raw = next(iter(DEMO_FEEDS.items()))
        fresh = refresh_source(name, self.cache, lambda: raw)
        def fail():
            raise IOError("simulated outage")
        fallback = refresh_source(name, self.cache, fail)
        self.assertEqual(fallback["state"], "cached")
        self.assertEqual(fallback["items"], fresh["items"])

    def test_missing_cache_reports_unavailable(self):
        result = refresh_source("missing", self.cache, None)
        self.assertEqual(result["state"], "unavailable")
        self.assertIsNone(result["retrieved_at"])

    def test_malformed_cache_is_unavailable(self):
        (self.cache / "broken.json").write_text("{", encoding="utf-8")
        self.assertEqual(refresh_source("broken", self.cache, None)["state"], "unavailable")

    def test_malformed_feed_does_not_claim_fresh_data(self):
        result = refresh_source("bad", self.cache, lambda: b"<broken>")
        self.assertEqual(result["state"], "unavailable")

    def test_parallel_sources_and_dedup(self):
        results = collect({k: lambda raw=v: raw for k, v in DEMO_FEEDS.items()}, self.cache)
        self.assertEqual(len(results), 2)
        self.assertEqual(len(deduplicate(results)), 3)

    def test_invalid_link_is_filtered(self):
        raw = b"<rss><channel><item><title>No</title><link>javascript:bad</link></item></channel></rss>"
        self.assertEqual(parse_rss(raw), [])

    def test_path_traversal_source_rejected(self):
        with self.assertRaises(ValueError):
            refresh_source("../escape", self.cache, None)


if __name__ == "__main__":
    unittest.main()
