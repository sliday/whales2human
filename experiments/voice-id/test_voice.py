import runpy
import unittest
from dataclasses import replace
from pathlib import Path

v = runpy.run_path(str(Path(__file__).with_name("voice.py")))
M = v["Mark"]
T = 10_000_000


def m(i):
    return M(i, "sw090a001", i * T, (1000000, 1500000), str(i % 2))


class TestVoice(unittest.TestCase):
    def test_open(self):
        self.assertEqual(v["guess"](3000000, 3150000, 3050000), ("A", "A"))
        self.assertEqual(v["guess"](3000000, 3149999, 3050000), ("A", "-"))
        self.assertEqual(v["guess"](3000000, 3200000, 3050001), ("A", "-"))
        self.assertEqual(v["guess"](3000000, 3200000, 3100000), ("=", "-"))
        self.assertEqual(v["guess"](3000000, 3200000, 3200000), ("B", "B"))

    def test_third(self):
        a, b, x = m(1), m(2), m(3)
        self.assertTrue(v["eligible"](a, b, replace(x, t=b.t + 8 * T)))
        self.assertFalse(v["eligible"](a, b, replace(x, t=b.t + 8 * T + 1)))
        self.assertFalse(v["eligible"](a, b, replace(x, t=b.t + 2500000)))
        self.assertTrue(
            v["eligible"](a, b, replace(x, t=b.t + 2500001, role="17", g=(1, 1, 0)))
        )
        self.assertFalse(v["eligible"](a, replace(b, role=a.role), x))
        self.assertFalse(v["eligible"](a, b, replace(x, rec=x.rec + "z")))

    def test_ties(self):
        self.assertFalse(list(v["opps"]([m(1), m(2), m(3), replace(m(4), t=3 * T)])))

    def test_disjoint(self):
        self.assertEqual(
            [t[-1] for t in v["opps"]([m(i) for i in range(7)])],
            [True, False, False, True, False],
        )

    def test_missing(self):
        r = {"IPI1": "3", "IPI2": "3.2", "IPI3": "3.1", "IPI4": "3"}
        self.assertEqual(v["pulse"](r), 3100000)
        for a in ("", "inf", "NaN", "0", "-1", "65535", "65535.0"):
            self.assertIsNone(v["pulse"]({**r, "IPI2": a}))

    def test_other_click(self):
        for dt in (0, 20000, 20001):
            self.assertEqual(
                1 in v["dirty"]([m(1), replace(m(2), t=T + dt)]), dt <= 20000
            )

    def test_links(self):
        a = [
            replace(m(i), t=i * 5 * T, g=(100000 + i * 50000, 2100000))
            for i in range(6)
        ]
        b = [replace(r, i=r.i + 20, t=r.t - 3 * T, rec="sw090b123") for r in a]
        links, strict, _ = v["match"](a + b)
        self.assertEqual(links[0], 20)
        self.assertEqual(len(strict), 12)
        self.assertFalse(v["match"](a + b[:-1])[1])
        self.assertFalse(v["match"](a + b[:-2])[0])
        self.assertNotIn(20, v["match"](a + b + [replace(b[0], i=99)])[0])
        self.assertNotIn(
            20,
            v["match"](a + b + [replace(y, i=100 + y.i, rec="sw090c123") for y in b])[
                0
            ],
        )
        for dg in (9999, 10000, 19999, 20000):
            links, strict, _ = v["match"](
                a + [replace(b[0], g=(100000 + dg, 2100000))] + b[1:]
            )
            self.assertEqual(0 in links, dg < 20000)
            self.assertEqual(0 in strict, dg < 10000)

    def test_role(self):
        x = v["call"](m(1), m(2), m(3), None, [100, 200, 149, None])
        y = v["call"](m(1), m(2), replace(m(3), role="5"), m(4), [100, 200, 149, 155])
        self.assertEqual(
            (x.local, y.local, y.swap, x.truth, y.truth), ("A", "A", "B", "A", "O")
        )
        self.assertEqual((x.timing, y.timing), ("=", "="))


if __name__ == "__main__":
    unittest.main()
