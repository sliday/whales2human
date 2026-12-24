import runpy
import unittest
from dataclasses import replace
from pathlib import Path

w = runpy.run_path(str(Path(__file__).with_name("views.py")))
Call = w["m"]["Call"]


def source(i=1, role=1):
    return Call("sw090a_rec", i, role, (0, 50000, 90000, 140000))


class Test(unittest.TestCase):
    def test_masked(self):
        c = source()
        dst = Call("sw090b_r", 2, 1, (30000, 55000, 95000, 145000))
        self.assertEqual(w["offset"](c, dst, 1), 5000)
        self.assertIsNone(w["offset"](c, dst, 2))
        self.assertIsNone(w["offset"](c, dst, 0))
        self.assertEqual(
            w["offset"](c, Call("sw090b_r", 3, 1, (5000, 55000, 97000, 145000)), 0),
            5000,
        )

    def test_matching(self):
        a = source()
        b = Call(a.rec, 2, 2, (30000, 90012, 150000, 230000))
        e = (a, b, 3, 2)
        to = Call("sw090b_x", 3, 3, (1000000, 1050000, 1090000, 1140000))
        other = Call("sw090b_x", 4, 5, (1030000, 1099000, 1150000, 1230000))
        self.assertEqual(len(w["candidates"](e, [to, other])), 1)
        self.assertEqual(w["candidates"](e, [to, replace(other, role=3)]), [])
        self.assertEqual(w["candidates"](e, [to, replace(other, rec="diff")]), [])
        self.assertEqual(w["anchors"]([a, b], [to, other], 1000000), 1)
        self.assertEqual(w["anchors"]([a, a, b], [to, other], 1000000), 1)
        self.assertEqual(w["anchors"]([a, b], [to, to, other], 1000000), 0)

    def test_contact(self):
        a = source()
        b = Call(a.rec, 2, 2, (30000, 90012, 150000, 230000))
        self.assertEqual(w["contact"](a, b), (3, 2))
        self.assertIsNone(
            w["contact"](a, replace(b, ts=(30000, 90100, 150000, 230000)))
        )


if __name__ == "__main__":
    unittest.main()
