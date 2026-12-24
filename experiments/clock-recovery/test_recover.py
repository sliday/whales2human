import unittest

import recover as r


class Clock(unittest.TestCase):
    def test_entry_guard(self):
        a = r.Call(2, "sw061b", 1, 0, (100000, 100000, 100000))

        def at(t):
            return r.screen(a, [a, r.Call(3, a.rec, 2, t, ())])

        self.assertEqual(at(205000), "ambiguous")
        self.assertEqual(at(205001), ("entry", False))
        self.assertEqual(at(295000), "ambiguous")
        self.assertEqual(at(300001), ("control", False))

    def test_contact(self):
        a = r.Call(2, "sw091b", 1, 0, (100000, 100000, 100000))
        b = r.Call(3, a.rec, 2, 90000, (205000,))
        self.assertEqual(r.screen(a, [a, b]), ("control", True))
        self.assertEqual(r.screen(a, [a, r.Call(4, a.rec, 1, 300000, ())]), "same")
        self.assertEqual(
            r.screen(a, [a, b, r.Call(4, a.rec, 1, 300001, ())]), ("control", True)
        )

    def test_missing_tail(self):
        self.assertEqual(
            r.parse(
                5,
                {
                    "REC": "sw114b",
                    "Whale": "2",
                    "TsTo": "0.0000005",
                    "nClicks": "6",
                    "ICI1": "0.1230015",
                    "ICI2": "0.010",
                    "ICI3": "",
                    "ICI4": ".1",
                },
            ),
            r.Call(5, "sw114b", 2, 0, (123002, 10000)),
        )

    def test_other_groups(self):
        a = r.Call(5, "sw078a", 1, 0, (100000, 100000, 110000))
        lib = [
            r.Call(i + 10, "sw085a", 1, 0, (100000, 100000, 110000, 400000))
            for i in range(21)
        ]
        self.assertIsNone(r.template(a, lib))
        lib.extend(
            r.Call(i + 31, "sw106a", 1, 0, (100000, 100000, 100000, 91000))
            for i in range(21)
        )
        lib.extend(
            r.Call(i + 52, "sw091b", 1, 0, (101000, 100000, 110000, 86000))
            for i in range(21)
        )
        self.assertEqual(r.template(a, lib), (100000, 91000, 86000))
        self.assertEqual(r.template(a, lib, True), (100000, 91000, 91000))

    def test_forecasts(self):
        a = r.Call(1, "sw106a", 2, 100, (100000, 100000, 110001))
        q = r.Issue(a, "entry", True, 100000, 90000, 85000)
        self.assertEqual(q.d, 10001)
        self.assertEqual(q.guesses(), (85000, 79999.5, 90000.5, 90000, 79999, 110001))
        self.assertEqual(q.guesses(200000)[1], 20000)
        self.assertEqual(q.guesses(2000000)[2], 600000)
        self.assertEqual(r.follow(a), "absent")
        self.assertEqual(
            r.follow(r.Call(1, a.rec, 2, 0, a.gaps + (600001,))), "invalid"
        )
        self.assertEqual(r.follow(r.Call(1, a.rec, 2, 0, a.gaps + (600000,))), 600000)

    def test_candidate_match(self):
        def q(i, d, arm="control", role=1, t=0):
            return r.Issue(
                r.Call(i, "sw090a", role, t, (100000, 120000, 110000)),
                arm,
                False,
                110000 - d,
                88000,
                93000,
            )

        a = q(1, 5000, "entry")
        b = q(2, 20000)
        c = q(3, 5000, t=500)
        z = q(4, 5000, t=500)
        self.assertEqual(r.pair([a, b]), [(a, b)])
        self.assertFalse(
            r.pair([a, q(2, 20001), q(3, -5000), q(4, 4999), q(5, 5000, role=2)])
        )
        self.assertEqual(r.pair([z, b, c, a]), [(a, c)])
        self.assertEqual(
            r.pair([q(7, 5000, "entry", t=499), a, c]),
            [(q(7, 5000, "entry", t=499), c)],
        )

    def test_issue_without_followup(self):
        lib = [
            r.Call(i + 20, "sw106a", 1, i * 1000000, (100000,) * 4) for i in range(21)
        ]
        a = r.Call(2, "sw091b", 1, 0, (100000, 100000, 110000))
        b = r.Call(3, "sw091b", 2, 250000, (60001,))
        issues, counts = r.build(lib + [a, b], True)
        self.assertEqual(counts, {"missing4": 1, "entry": 1})
        self.assertEqual(issues, [r.Issue(a, "entry", False, 100000, 100000, 100000)])
        self.assertEqual(
            issues,
            r.build(lib + [r.Call(2, a.rec, 1, 0, a.gaps + (300000,)), b], True)[0],
        )

    def test_comparison(self):
        e = r.Issue(
            r.Call(2, "sw090a", 1, 0, (100000, 110000, 130000)),
            "entry",
            False,
            110000,
            100000,
            100000,
        )
        c = r.Issue(
            r.Call(3, "sw090a", 1, 0, (100000, 110000, 125000)),
            "control",
            False,
            115000,
            100000,
            100000,
        )
        s = r.contrast([(e, c)], {2: 90000, 3: 100000})
        self.assertEqual((s["interaction"], s["shared"], s["recovery"]), (15, 15, 1))
        self.assertEqual(s["entry"], (10, 0, 20, 10, 10, 40))
        self.assertEqual(s["control"], (0, 5, 5, 0, 10, 25))
        self.assertEqual(r.mean_group([(1, 1), (1, 3), (2, 8)]), 5)

    def test_gates(self):
        s = {
            "n": 30,
            "groups": 4,
            "delayed": 2,
            "interaction": 1,
            "entry": (10, 9, 10, 9, 9, 10),
            "recovery": 0.1,
            "shared": 0.1,
        }
        self.assertEqual(r.verdict(s, [s], [s, s, s]), "candidate")
        self.assertEqual(r.verdict(s, [s], [s, s, {}]), "inconclusive")
        self.assertEqual(r.verdict(s, [dict(s, interaction=0)], [s, s, s]), "fail")
        self.assertEqual(r.verdict(dict(s, n=29), [s], [s, s, s]), "inconclusive")
        self.assertEqual(r.verdict(dict(s, interaction=0.999), [s], [{}]), "fail")
        self.assertEqual(r.verdict({}, [], []), "inconclusive")

    def test_no_fifth_no_rematch(self):
        def q(i, arm):
            return r.Issue(
                r.Call(i, "sw106a", 1, i, (90000, 90000, 100000)),
                arm,
                False,
                90000,
                90000,
                90000,
            )

        a, b, c = q(2, "entry"), q(3, "control"), q(4, "control")
        rows = [a, b, c]
        p = r.pair(rows)
        self.assertEqual(p, [(a, b)])
        got, counts = r.complete(p, {2: 92000, 3: "absent", 4: 84000})
        self.assertEqual((got, counts), ([], {"entry-only": 1}))
        self.assertEqual(r.complete(p, {2: "invalid", 3: "absent"})[1], {"neither": 1})

    def test_counts_and_pooled_deployment(self):
        a = r.Issue(
            r.Call(2, "sw106a", 1, 0, (90000, 90000, 100000)),
            "entry",
            True,
            90000,
            90000,
            90000,
        )
        b = r.Issue(
            r.Call(3, "sw106a", 1, 1, (90000, 90000, 100000)),
            "control",
            False,
            90000,
            90000,
            90000,
        )
        ys = {2: 85000, 3: 90000}
        self.assertEqual(r.deploy([a, b], ys), (2.5, 0, 5))
        self.assertEqual(r.tally([a, b], ys), (1, 0, 1, 1))

    def test_report(self):
        from contextlib import redirect_stdout
        from io import StringIO

        lib = [
            r.Call(i + 20, "sw106a", 1, i * 1000000, (100000,) * 4) for i in range(21)
        ]
        a = r.Call(2, "sw091b", 1, 0, (100000, 100000, 110000, 94000))
        b = r.Call(3, "sw091b", 2, 250000, (60001,))
        c = r.Call(4, "sw091b", 1, 1000000, a.gaps)
        with redirect_stdout(StringIO()) as log:
            main, omits, safe = r.report(lib + [a, b, c], True)
        self.assertEqual(main["n"], 1)
        self.assertEqual(safe["n"], 1)
        self.assertIn("control", log.getvalue())
        self.assertEqual(omits, [{}])
