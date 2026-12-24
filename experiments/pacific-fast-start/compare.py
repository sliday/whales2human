#!/usr/bin/env python3
"""The first count beside the second program: which calls vote in each, and do they say the same? Run it after the count.

    python3 -I compare.py DIRECTORY          with calls.csv, calls_weak.csv and recount.csv in it
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as one


def main(d):
    read = lambda f: list(csv.DictReader(open(os.path.join(d, f)))) if os.path.exists(os.path.join(d, f)) else []; key = lambda r: (r["file"], r["at_s"]); C = {key(r): r for f in ("calls.csv", "calls_weak.csv") for r in read(f)}; A = {key(r): r for r in read("recount.csv")}
    F = one.firsts(one.encounters([r for r in C.values() if one.readable(r) and int(r["near"]) >= one.BOUT])); first = {key(r): float(r["after_v"]) for V in F.values() for r in V}; second = {k: float(r["line_v"]) for k, r in A.items() if r["votes"]}
    both = [k for k in first if k in second]; far = [abs(first[k] - second[k]) for k in both]; same = sum((first[k] >= one.DEEPER) == (second[k] >= one.DEEPER) for k in both)
    print(f"The second program finds {sum(r['found'] == 'yes' for r in A.values())} of the {len(A)} listed calls again.")
    print(f"Votes: {len(first)} calls in the first program, {len(second)} in the second, {len(both)} of them the same call.")
    print(f"On these the change of the delay differs by at most {max(far):.2f} ms/s, by 0.1 or less on {sum(x <= .1 + 1e-9 for x in far)}, and the answer (going down or not) is the same on {same}.")
    for name, fast in (("fast start", True), ("slower start", False)):
        V = [v for k, v in second.items() if (float(C[k]["opening_ms"]) < one.FAST) == fast]; W = [float(r["after_v"]) for r in F[fast]]
        print(f"  {name:12s} going down: first program {sum(v >= one.DEEPER for v in W)} of {len(W)}, second program {sum(v >= one.DEEPER for v in V)} of {len(V)}")
    print("Calls that vote in one program only, or whose change of delay differs by more than 0.1 ms/s:")
    for k in sorted(set(first) | set(second)):
        if k in first and k in second and abs(first[k] - second[k]) <= .1 + 1e-9: continue
        say = lambda V, v, z: f"votes, {V[k]:+.1f} ms/s" if k in V else f"no vote (best line {float(v or 0):+.1f} ms/s, score {float(z or 0):.1f})"
        print(f"  {k[0]} {float(k[1]):.0f} s: first {say(first, C[k]['after_v'], C[k]['after_z'])}; second {say(second, A[k]['line_v'], A[k]['line_z']) if k in A else 'did not read it'}")


if __name__ == "__main__":
    main(sys.argv[1])
