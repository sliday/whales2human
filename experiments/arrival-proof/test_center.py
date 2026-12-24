import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


class Tests(unittest.TestCase):
    def test_row_column_and_context(self):
        import center as c

        x = np.arange(16, dtype=float).reshape(8, 2)
        y = x[::-1].copy()
        z = c.scores(x, y, True)
        self.assertEqual(z.shape, (4, 4, 2, 2))
        m = x[2:].mean(axis=0)
        n = y[2:].mean(axis=0)
        for i, (l, r) in enumerate([(x, y), (x - m, y), (x, y - n), (x - m, y - n)]):
            np.testing.assert_allclose(z[0, i], l[:2] @ r[:2].T)
        np.testing.assert_allclose(z[0], c.scores(x, y[[0, 1, 3, 2, 7, 6, 5, 4]])[0])
        self.assertEqual(c.scores(x[:6], y[:6]).shape, (0, 4, 2, 2))

    def test_separation_not_assignment(self):
        import center as c

        x = np.array(
            [
                [[0.99, 0.95], [0.5, 0.8]],
                [[0.8, 0.8], [0.5, 0.9]],
                [[0.81, 0.8], [0.5, 0.9]],
                [[0.8 + 5e-13, 0.8], [0.5, 0.9]],
            ]
        )
        self.assertEqual(c.separated(x).tolist(), [False, False, True, False])

    def test_reuse(self):
        import audit as a

        self.assertTrue(callable(a.load))

    def test_order_and_verification_gates(self):
        import center as c

        x = np.zeros((9, 4, 5))
        x[:, 3, :] = [0.1, 0.7, 0.5, 0.1, 0]
        self.assertEqual(c.verdict(x, [15] * 9, 5), ("PASS", "PASS"))
        self.assertEqual(c.verdict(x, [15] * 9, 4), ("LOW", "LOW"))
        x[0, 3, 0] = 0
        x[0, 3, 3] = 0.2
        self.assertEqual(c.verdict(x, [15] * 9, 5), ("FAIL", "FAIL"))

    def test_rates(self):
        import center as c

        good = np.array([[0.99, 0.1], [0.4, 0.89]])
        bad = np.array([[0.6, 0.7], [0.5, 0.9]])
        x = np.array([[good] * 4])
        y = np.array([[bad] * 4] * 3)
        data = {("A", 1): x, ("A", 2): y, ("B", 1): y, ("C", 1): x[:0]}
        out = c.summary(data, [80000000] * 4, True)
        np.testing.assert_allclose(out[0], [0.25, 1, 0.625, 0, 0.25])

    def test_record(self):
        from contextlib import redirect_stdout
        from io import StringIO

        import center as c

        z = np.array([[[[0.8, 0.2], [0.3, 0.6]]] * 4] * 4)
        z[:, 0, 0, 1] = 0.7
        f = StringIO()
        with redirect_stdout(f):
            c.report(
                [
                    (("A", 1), np.arange(24).reshape(8, 3), z),
                    (("B", 2), np.arange(12).reshape(4, 3), z[:0]),
                ],
                [50000000] * 4,
                True,
                5,
            )
        self.assertIn("dyads retained lost 6 4 2", f.getvalue())
        self.assertIn("both vs raw gained lost 4 0", f.getvalue())
        self.assertIn("decision LOW LOW", f.getvalue())
