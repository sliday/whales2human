import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import earlier as e
import follow as f


class Test(unittest.TestCase):
    def test_different_directions(self):
        r = f.Row("x", "a", 1, 2, 0, 300, 700, 300, 500, 400, None, True, True)
        s = r._replace(receiver="b", h=900, q=300, y=600)
        err, w = e.best([r, s])
        self.assertAlmostEqual(w, 0.5)
        self.assertAlmostEqual(err, 50)

    def test_outside(self):
        r = f.Row("x", "a", 1, 2, 0, 300, 700, 300, 500, 800, None, True, True)
        self.assertEqual(e.best([r]), (100, 1))
        self.assertIsNone(e.best([]))


if __name__ == "__main__":
    unittest.main()
