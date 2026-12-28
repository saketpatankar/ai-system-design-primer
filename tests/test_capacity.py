import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import llm_capacity as c  # noqa: E402


class FormulaTests(unittest.TestCase):
    def test_cost_no_cache(self):
        # 1000 in @ $3/M + 500 out @ $15/M = 0.003 + 0.0075
        self.assertAlmostEqual(c.request_cost(1000, 500, 3, 15), 0.0105)

    def test_cost_with_cache(self):
        # 80% of 1000 cached at 90% off: 200 + 800*0.1 = 280 effective in-tokens
        self.assertAlmostEqual(c.request_cost(1000, 0, 3, 15, cached_fraction=0.8), 280 * 3 / 1e6)

    def test_littles_law(self):
        self.assertEqual(c.concurrency(50, 4), 200)

    def test_kv_cache_hand_computed(self):
        # 32 layers, 8 kv heads, 128 dim, 8192 tokens, fp16: 2*32*8*128*8192*2 = 1 GiB
        self.assertEqual(c.kv_cache_bytes(32, 8, 128, 8192), 1024 ** 3)

    def test_kv_scales_with_batch(self):
        self.assertEqual(c.kv_cache_bytes(32, 8, 128, 1024, batch=4), 4 * c.kv_cache_bytes(32, 8, 128, 1024))

    def test_gpus_rounds_up(self):
        # demand 20 rps * 500 tok = 10000 tok/s; per gpu 2000*0.5 = 1000 -> 10
        self.assertEqual(c.gpus_needed(20, 500, 2000, utilization=0.5), 10)
        self.assertEqual(c.gpus_needed(1, 1, 1000), 1)

    def test_vectors(self):
        # 1M docs * 10 chunks * 1024 dims * 4 bytes * 1.5
        self.assertEqual(c.vector_storage_bytes(1_000_000, 10, 1024), 1_000_000 * 10 * 1024 * 4 * 1.5)

    def test_human_bytes(self):
        self.assertEqual(c.human_bytes(1024 ** 3), "1.0 GB")


class RepoContentTests(unittest.TestCase):
    def test_anki_csv_wellformed(self):
        with (ROOT / "resources" / "anki_ai_system_design.csv").open(encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        self.assertGreaterEqual(len(rows), 30)
        for r in rows:
            self.assertEqual(len(r), 2, r)
            self.assertTrue(r[0].strip() and r[1].strip(), r)
        self.assertEqual(len({r[0] for r in rows}), len(rows), "duplicate questions")

    def test_chapter_links_resolve(self):
        import re
        for md in [ROOT / "README.md", *ROOT.glob("chapters/*.md"), *ROOT.glob("solutions/*.md")]:
            for target in re.findall(r"\]\(((?!http|#)[^)]+)\)", md.read_text(encoding="utf-8")):
                path = (md.parent / target.split("#")[0]).resolve()
                self.assertTrue(path.exists(), f"{md.name} -> {target}")


if __name__ == "__main__":
    unittest.main()
