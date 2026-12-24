import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import witness as w


class TestReport(unittest.TestCase):
    def test_scores_and_inconclusive_support(self):
        # On every supported box one single outranks the intact case, one does not.
        a, b, z, p = [(i,) * 3 for i in (10000, 20000, 30000, 40000)]
        vec = np.full(4, 0.8)
        row = w.Trial(
            (a, b),
            vec,
            ((z,), (p,)),
            (np.full((1, 4), 0.9), np.full((1, 4), 0.6)),
            ((z, p),),
            np.array([[vec, vec + 0.1, vec - 0.2, vec - 0.7]]),
            0,
            0.0,
        )
        d = {(r, g): [row] for g in ("a", "b", "c", "d", "e") for r in (4, 6)}
        for check in (False, True):
            stream = StringIO()
            with redirect_stdout(stream):
                w.report(d, check)
            result = stream.getvalue()
            self.assertIn("all C 10 1.000000 0.500000 0.000000", result)
            self.assertIn("C double mean - 1.000000 0.000000 1.000000 0.000000", result)
            self.assertIn("rescue inconclusive", result)
            self.assertIn("partial inconclusive", result)

    def test_pinned_inputs(self):
        if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
            self.skipTest("pass the data directory for integration")
        d = w.load(Path(sys.argv[1]), False)
        self.assertEqual(len(d), 20)
        stream = StringIO()
        with redirect_stdout(stream):
            w.report(d, False)
        self.assertIn("all Q 2994 0.853566 0.692142 0.306954", stream.getvalue())


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
