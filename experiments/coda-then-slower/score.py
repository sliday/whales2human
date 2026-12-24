"""The one score of the plan.

python3 -I score.py HERE page68.svg clall.txt"""
import sys

sys.path.insert(0, sys.argv[1])
from drawing import collect
from rule import HEAD, change, score, show, whales

DATES = ("211", "222", "226", "228", "230")


def verdict(D):
    n, _, seen, want, p = score(D)
    if n < 10:
        return "no decision"
    ok = p <= .05 / 3 and score(D, turn=True)[4] <= .05 / 3
    for day in DATES:
        _, _, seen, want, _ = score([d for d in D if d.whale[:3] != day])
        ok = ok and seen < want
    return "HELD" if ok else "NOT HELD"


if __name__ == "__main__":
    svg, table = sys.argv[2:4]
    D = collect(svg, table)
    print(len(D), "descents,", sum(d.coda for d in D), "with a coda above 200 m\n")
    print(HEAD)
    show("The rule", D)
    show("Turning the list of each whale", D, turn=True)
    print("Verdict:", verdict(D), "\n")
    for day in DATES:
        show(f"Without {day}", [d for d in D if d.whale[:3] != day])
    for w, _, _ in whales(D):
        show(f"Only {w}", [d for d in D if d.whale == w])
    for top, end in ((300, 500), (200, 400), (250, 500), (150, 500), (300, 550), (300, 600)):
        show(f"Coda above {top} m, speed from {top} to {end} m", collect(svg, table, top=top, end=end))
    print("\nChange of each descent with a coda, in per cent, one whale after the other:")
    for w, x, v in whales(D):
        print(f"  {w}", *(round(float(c)) for c in change(x, v)[0][x]))
