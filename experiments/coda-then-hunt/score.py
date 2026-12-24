"""The one score of the plan.

python3 -I score.py HERE page68.svg clall.txt"""
import sys

sys.path.insert(0, sys.argv[1])
from descents import older, score, show, tail
from drawing import collect

DATES = ("211", "222", "226", "228", "230")


def verdict(D):
    rows = score(D)
    seen, want, p = tail(rows)
    if want < 3:
        return "no decision"
    ok = p <= .05 and seen >= 1.5 * want
    for day in DATES:
        s, w, _ = tail(score([d for d in D if d.whale[:3] != day]))
        ok = ok and s > w
    s, w, _ = tail(score(D, same=True))
    return "HELD" if ok and s > w else "NOT HELD"


if __name__ == "__main__":
    D = collect(sys.argv[2], sys.argv[3])
    print(len(D), "descents,", sum(bool(d.codas) for d in D), "with a coda below the surface\n")
    print(f"{'':<58} {'n':>4} {'seen':>5} {'expected':>9} {'chance':>9}")
    rows = score(D)
    show("The rule", rows)
    print("Verdict:", verdict(D), "\n")
    show("Same whale only", score(D, same=True))
    for day in DATES:
        show(f"Without {day}", score([d for d in D if d.whale[:3] != day]))
    show("Only the five whales that call", score([d for d in D if d.whale not in ("228b", "230a")]))
    for near, far in ((-7.5, 37.5), (-7.5, 52.5), (7.5, 37.5), (7.5, 67.5), (7.5, 82.5), (7.5, 112.5)):
        show(f"Coda {near:g} to {far:g} m above", score(D, near, far))
    show("Older codas only, none in the last 52.5 m", score(D, cue=lambda d, x: older(d.codas, x)))
    print("\nStarts after a coda, by whale:", *(f"{w} {sum(r[1] for r in rows if r[0].whale == w)} v {sum(r[2] for r in rows if r[0].whale == w):.2f}," for w in ("211b", "222a", "222b", "226a", "228a")))
