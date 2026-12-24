"""Correction after the score (found by @yesetsissenov in review of #1577): the last depth is held through a gap in the record.

next_move.Whale reads unknown seconds as 0 m. The record of sw15_091a skips 11 s deep in a dive, which became a surfacing that
never happened. The planned files are unchanged. This one repairs the depth and then runs any of them:

gap.py next_move S06 retag.csv      gap.py checks S06 retag.csv      and so on; ../next-move-again scripts as again/checks
"""
import importlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
if len(sys.argv) > 1 and sys.argv[1].startswith("again/"):
    sys.path.insert(0, str(HERE.parent / "next-move-again"))
import next_move  # noqa: E402

planned = next_move.Whale.__init__


def held(self, t, z):
    s = np.round(t).astype(int)
    every = np.arange(s[0], s[-1] + 1)
    planned(self, every, np.asarray(z)[np.searchsorted(s, every, "right") - 1])


next_move.Whale.__init__ = held                                        # at import, so that worker processes get it too

if __name__ == "__main__":
    name = sys.argv[1].removeprefix("again/")
    sys.argv = sys.argv[1:]
    importlib.import_module(name).main()
