import unittest
from fractions import Fraction as F

import check as v


class Verify(unittest.TestCase):
    def test_slopes(self):
        self.assertEqual(v.peak([(30000, 40000, 25000, F(1))]), (5000, F(1, 8)))
        self.assertEqual(v.peak([(590000, -20000, 600000, F(1))]), (10000, F(1, 2)))
        self.assertEqual(v.peak([(30000, 40000, 37000, F(1))]), (0, 0))
        self.assertEqual(v.peak([(30000, 40000, 30000, F(1))]), (0, 0))
        self.assertEqual(
            v.peak([(30000, 40000, 25000, F(1, 2)), (40000, -10000, 50000, F(1, 2))]),
            (5000, 1),
        )

    def test_rebuild(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as d:
            path = Path(d) / "demo.csv"
            path.write_text(
                "REC,Whale,TsTo,nClicks,ICI1,ICI2,ICI3,ICI4\nsw085a,1,0,5,.1,.1,.1,.1\nsw085a,2,.206,2,.094001,0,0,0\nsw143a,2,0,1,0,0,0,0\n"
            )
            rows = v.read(path)
            self.assertEqual(list(rows), [2, 3])
            self.assertEqual(v.label(rows[2], [rows[2], rows[3]]), ("entry", False))
            self.assertEqual(rows[2].group, "078+085")

    def test_audit_panels(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as d:
            p = Path(d) / "demo.csv"
            lines = ["REC,Whale,TsTo,nClicks,ICI1,ICI2,ICI3,ICI4"]
            lines.extend(f"sw061b,1,{i},5,.1,.1,.1,.1" for i in range(21))
            lines.extend(
                [
                    "sw100b,1,0,5,.1,.1,.11,.095",
                    "sw100b,2,.25,2,.1,0,0,0",
                    "sw100b,1,1,5,.1,.1,.11,.105",
                ]
            )
            p.write_text("\n".join(lines) + "\n")
            with redirect_stdout(StringIO()):
                answer = v.audit(p, True)
            self.assertEqual(answer, (1, 5, 10))
