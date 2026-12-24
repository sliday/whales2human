"""T-2023's own program and rules, without the days of February 2010 and March 2009 on which two camera clocks differ.

  python3 -I t2023_again.py PHOTOS.xlsx        (NumPy, as T-2023 itself; output in t2023-again.txt)
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "dive-order"))
import order as T

R = T.ph.rows(sys.argv[1])
for name, bad in (("as published", lambda d: False),
                  ("without 3 to 11 February 2010 and 18 March 2009", lambda d: "2010-02-03" <= d <= "2010-02-11" or d == "2009-03-18"),
                  ("without all of February 2010 and March 2009", lambda d: d[:7] in ("2010-02", "2009-03"))):
    J = [j for j in T.ph.joint(R) if not bad(j[2])]
    rng = np.random.default_rng(20261223)
    print(name)
    T.tell("   the vote", J, rng)
    T.tell("   without Knife", [j for j in J if T.KNIFE not in j[:2]], rng)
    T.tell("   without Knife and without 2015", [j for j in J if T.KNIFE not in j[:2] and j[2][:4] != "2015"], rng)
    K = [(j[2], j[3] if j[0] == T.KNIFE else not j[3]) for j in J if T.KNIFE in j[:2]]
    print("   Knife first in %d of %d on %d days" % (sum(f for _, f in K), len(K), len({d for d, _ in K})))
