import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


class TestScalar(unittest.TestCase):
    def test_unoccupied_median_and_mask(self):
        import verify as v

        # Each tick maps to (row, depth, mark). The ascent bin is not deep throughout.
        z = [15, 200, 200, 800, 800, 30]
        a = {600 * i: (i, d, i in (1, 3, 4)) for i, d in enumerate(z)}
        e = v.episodes(a)[600]
        self.assertEqual((e.end, e.layer, e.marked), (3000, 500, [200, 800]))
        self.assertEqual(v.near(e.marked, e.layer), 0)
        self.assertEqual(v.near(e.marked, 700), 1)
        a[2400] = (4, 800, None)
        self.assertEqual(v.episodes(a)[600], "gap")
