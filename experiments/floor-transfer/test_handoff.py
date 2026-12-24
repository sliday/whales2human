import unittest
from dataclasses import replace
from fractions import Fraction as F

import handoff as h

S = 1_000_000


def mark(i, role, sec, x=100, y=200):
    return h.Mark(i, role, sec * S, x * 1000, y * 1000)


def example():
    return [
        mark(2, 3, 0, 200, 100),
        mark(3, 1, 1),
        mark(4, 2, 2),
        mark(5, 1, 3, 200, 100),
    ]


class Opening(unittest.TestCase):
    def test_b_to_c(self):
        q = h.issue(example(), 3)
        self.assertEqual((q.a.i, q.b.i, q.c.i, q.p.i), (5, 4, 2, 3))
        self.assertTrue(q.aba)
        self.assertEqual(q.activity, F(2, 6))
        self.assertEqual(q.history, F(3, 12))
        self.assertEqual(q.votes(), (1, -1, 1, 1, 0, 0))
        self.assertEqual(h.tilt(q.history, 1), F(2, 5))

    def test_eligibility(self):
        r = example()
        self.assertEqual(h.issue(r + [replace(mark(8, 3, 4), t=r[-1].end)], 3), "busy")
        self.assertIsInstance(
            h.issue(r + [replace(mark(8, 3, 4), t=r[-1].end + 1)], 3), h.Issue
        )
        self.assertEqual(
            h.issue([*r[:2], replace(r[2], t=2700000), r[3]], 3), "reference"
        )
        self.assertEqual(h.issue([*r[:2], mark(9, 3, 2, 0), r[2], r[3]], 4), "tie")
        self.assertEqual(
            h.issue([*r[:2], replace(mark(9, 3, 2, 0), t=1500000), r[2], r[3]], 4),
            "reference",
        )
        self.assertEqual(h.issue(r + [mark(9, 1, 4)], 4), "no_B")

    def test_no_skip_and_deadlines(self):
        r = example()
        q = h.issue(r, 3)
        soon = replace(mark(6, 3, 4), t=3399999)
        ok = replace(soon, t=3400000)
        a = mark(7, 1, 11)
        self.assertEqual(h.outcome(q, r, 3), ("end", "-"))
        self.assertEqual(h.outcome(q, r + [soon, ok], 3), ("soon", "-"))
        self.assertEqual(h.outcome(q, r + [ok, a], 3), ("C", "A"))
        self.assertEqual(h.outcome(q, r + [ok, ok], 3), ("tie", "-"))
        self.assertEqual(h.outcome(q, r + [ok, a, a], 3), ("C", "tie"))
        self.assertEqual(h.outcome(q, r + [ok, replace(a, t=a.t + 1)], 3), ("C", "end"))
        self.assertEqual(h.outcome(q, r + [a], 3), ("A", "-"))
        self.assertEqual(
            h.outcome(q, r + [mark(8, 4, 4), mark(9, 3, 5)], 3), ("other", "-")
        )

    def test_segment_and_rotation(self):
        r = example() + [mark(6, 2, 5), mark(7, 1, 6), mark(8, 3, 7)]
        self.assertEqual(
            list(map(len, h.split(r + [mark(9, 2, 15), mark(10, 1, 24)]))), [8, 1]
        )
        cases, rej = h.segment("sw061b", r)
        self.assertEqual(len(cases) + sum(rej.values()), 7)
        x, y = (c for c in cases if c.q.a.role == 1)
        self.assertEqual((x.spaced, y.spaced), (True, False))
        self.assertEqual((x.result, y.result), ("B", "C"))
        self.assertTrue(x.movable)
        self.assertEqual(x.loss[-1], (F(2, 5) ** 2 + F(1, 4) ** 2) / 2)
        self.assertEqual(y.target, 8)
        self.assertEqual(y.follow, "end")

    def test_ties_and_missing_not_silence(self):
        c = h.segment("sw133b", example())[0][-1]
        self.assertEqual(c.group, "133+134")
        self.assertEqual(c.result, "end")
        self.assertEqual(c.loss[1], F(1, 16))
        self.assertEqual(c.loss[2], F(4, 25))
        self.assertEqual(c.bounds, (F(1, 16) - F(4, 25), F(9, 16) - F(9, 25)))

    def test_group_means(self):
        x = h.segment("sw061b", example())[0][-1]
        y = h.segment("sw091b", example() + [mark(6, 3, 6)])[0][0]
        s = h.summary([x, x, y])
        self.assertEqual(s.loss[1], F(5, 16))
        self.assertEqual(s.loss[2], F(13, 50))
        self.assertEqual(s.n, 3)
        self.assertEqual(s.e, 1)
        self.assertEqual(s.g, 2)
        self.assertEqual(s.best, s.gain)
        self.assertEqual(s.bounds[0], s.gain)

    def test_forecast_support(self):
        x = h.segment("sw061b", example())[0][-1]
        s = h.summary([x])
        self.assertEqual(s.best, 0)
        self.assertEqual(h.verdict(s, [], None, None, None), "INCONCLUSIVE")
        good = replace(
            s,
            n=40,
            g=4,
            u=15,
            ug=3,
            e=10,
            eg=2,
            loss=(F(1, 2), F(1, 4), F(49, 200)) + (F(1, 3),) * 6,
        )
        self.assertEqual(h.verdict(good, [good] * 4, good, good, good), "CANDIDATE")
        self.assertEqual(h.verdict(good, [s], good, good, good), "FAIL")
        self.assertEqual(h.verdict(good, [good], None, good, good), "INCONCLUSIVE")
        tied = replace(good, loss=good.loss[:-1] + (F(49, 200),))
        self.assertEqual(h.verdict(tied, [good], good, good, good), "FAIL")

    def test_report(self):
        r = example() + [mark(6, 3, 4), mark(7, 1, 5)]
        import io
        from contextlib import redirect_stdout

        with redirect_stdout(io.StringIO()) as f:
            cases = h.report("fixture", {"sw061b": r})
        text = f.getvalue()
        # The last A itself issues an ABA decision. Its missing return stays in.
        self.assertEqual(
            [(c.q.a.i, c.result) for c in cases if c.q.aba], [(5, "C"), (7, "end")]
        )
        self.assertIn("ABA-C-A 1 / 2", text)
        self.assertIn("061b +1", text)
        self.assertEqual(cases[0].result, "C")

    def test_bad_digest(self):
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            from pathlib import Path

            Path(folder, "dialogues.csv").write_bytes(b"not data")
            with self.assertRaises(ValueError):
                h.inputs(folder)
