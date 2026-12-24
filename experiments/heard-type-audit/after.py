"""Post hoc, after the score: does a coda heard too late match as well as the one heard before?
python3 -I after.py RETAGGED.csv
"""
import importlib.util, pathlib, random, sys
s = importlib.util.spec_from_file_location("audit", pathlib.Path(__file__).resolve().parent / "audit.py")
A = importlib.util.module_from_spec(s)
s.loader.exec_module(A)
o = [c for c in A.corrected(A.opportunities(A.T.load(sys.argv[1]))) if c["PL"]]
X = [c["X"] for c in o]
for by_p in (True, False):
    st = A.strata(o, by_p)
    print("shuffled inside", "tag and own last type" if by_p else "tag", "cases", len(o))
    for name, k in (("heard before", "H"), ("began after", "PL")):
        C = [c[k] for c in o]
        e = A.excess(X, C, st)
        print(f"   {name}: matches {sum(a == b for a, b in zip(X, C))}, excess {e:+.2f}, "
              f"p {A.tail(X, C, st, 0, e, 10000, random.Random(9))[1]:.3f}")
