"""Clock, censoring, ordering and unit tests. No raw inputs required."""

import runpy
import unittest
from pathlib import Path

m = runpy.run_path(str(Path(__file__).with_name("bend.py")))
Call, trigger, library, forecast, shape, shadow, grouped = (
    m[k]
    for k in ("Call", "trigger", "library", "forecast", "shape", "shadow", "grouped")
)


def call(i, role, *ts):
    return Call("sw091b_a", i, role, tuple(ts))


a = call(2, 1, 0, 100000, 250000, 360000)
b = call(3, 2, 50000, 200000, 350000)


class Tests(unittest.TestCase):
    def test_trigger(self):
        x = trigger(a, b, 2, (), None)
        self.assertEqual(
            (x.t, x.ap, x.bp, x.ea, x.eb), (250000, (100000,), (150000,), 100000, 50000)
        )
        self.assertEqual(
            x,
            trigger(
                call(2, 1, 0, 100000, 250000), call(3, 2, 50000, 200000), 2, (), 250001
            ),
        )
        self.assertEqual(
            x, trigger(a, b, 2, (call(1, 2, -50000, 49999, 250001),), None)
        )
        self.assertIsNone(trigger(a, b, 2, (call(1, 2, -50000, 50000),), None))
        self.assertIsNone(trigger(a, b, 2, (), 250000))
        self.assertIsNone(trigger(a, call(3, 2, 50000, 200000, 250000), 2, (), None))
        self.assertIsNone(trigger(a, call(3, 2, 50000, 200000, 230000), 2, (), None))
        self.assertIsNone(trigger(a, call(3, 2, 50000, 100000), 2, (), None))
        self.assertIsNone(
            trigger(call(2, 1, 0, 90000, 197000, 198000, 260000), b, 2, (), None)
        )
        self.assertIsNotNone(
            trigger(
                call(2, 1, 0, 100000, 600000),
                b.__class__(b.rec, 3, 2, b.ts[:2]),
                2,
                (),
                None,
            )
        )
        self.assertIsNone(
            trigger(
                call(2, 1, 0, 100000, 600001), call(3, 2, 50000, 200000), 2, (), None
            )
        )

    def test_clocks(self):
        src = [
            call(i, 1, 0, 100000, 100000 + gap)
            for i, gap in enumerate((50000, 60000, 100000, 120000, 180000, 700000), 2)
        ]
        lib = library(src)
        self.assertEqual(forecast(lib, (100000,), 0), 100000)
        self.assertEqual(forecast(lib, (100000,), 100000), 180000)
        self.assertEqual(forecast(lib, (100000,), 180000), 700000)
        self.assertIsNone(forecast(lib, (100000,), 700000))
        self.assertEqual(shape(100000, 80000, 20000), (105000, 95000))
        self.assertEqual(shape(100000, 99000, -6500), (99000, 105000))
        self.assertEqual(shape(679000, 80000, 8000), (680000, 674000))

    def test_bins(self):
        self.assertEqual(
            shadow([a, call(3, 2, 98000, 249999, 370000)], False), (1, 1, 0, 0, 0)
        )
        self.assertEqual(
            shadow([a, call(3, 2, 98000, 249999, 370000)], True), (1, 0, 0, 0, 0)
        )
        self.assertEqual(
            shadow([a, call(3, 2, 20000, 100000, 240000)], False), (0,) * 5
        )
        self.assertEqual(
            shadow([a, call(3, 2, 98000, 249999), call(4, 1, 98000, 124000)], False),
            (0,) * 5,
        )
        self.assertEqual(
            shadow([a, call(3, 2, 98000, 198000, 348000, 458000)], False), (0,) * 5
        )

    def test_issue_before_target(self):
        lib = library([call(2, 1, 0, 100000, 230000), call(3, 1, 0, 150000, 275000)])
        f = m["evaluate"]
        issues = {}
        for end in (None, 850000, 850001):
            bb = call(3, 2, 50000, 200000, *(() if end is None else (end,)))
            s, x = f(a, bb, 2, (), None, lib)
            issues[end] = s
            if end == 850000:
                self.assertEqual((x.base, x.future, x.move), (127500, 650000, 5000))
                self.assertEqual(x.errors()[:3], (522.5, 517.5, 527.5))
        self.assertEqual(
            issues, {None: "unscored", 850000: "scored", 850001: "unscored"}
        )
        self.assertEqual(f(a, b, 2, (), None, library([]))[0], "unsupported")

    def test_unsupported_age_zero(self):
        lib = library([call(4, 1, 0, 100000, 750000)])
        cue = trigger(a, b, 2, (), None)
        self.assertEqual(forecast(lib, cue.ap, cue.ea), 650000)
        self.assertEqual(forecast(lib, cue.bp, cue.eb), 650000)
        self.assertIsNone(forecast(lib, cue.bp, 0))
        self.assertEqual(m["evaluate"](a, b, 2, (), None, lib), ("unsupported", None))

    def test_rotation(self):
        x = m["Point"](
            "sw091b_a",
            2,
            3,
            1,
            2,
            2,
            220000,
            30000,
            100000,
            110000,
            4000,
            90000,
            100000,
            False,
        )
        y = m["replace"](x, t=280000, move=-2000)
        z = m["replace"](x, k=3)
        rotated = m["rotate"]([y, x, z])
        self.assertEqual(
            [(p.t, p.move) for p in rotated], [(220000, -2000), (280000, 4000)]
        )
        self.assertEqual(m["scores"]([x, x, m["replace"](y, rec="sw097a_a")])[1], 9)

    def test_blocks(self):
        self.assertEqual(grouped("sw133b"), grouped("sw134a"))
        self.assertNotEqual(grouped("sw140a"), grouped("sw143a"))


if __name__ == "__main__":
    unittest.main()
