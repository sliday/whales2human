"""Which smaller reactions do these whales rule out? Thought of after the verdict, decides nothing.

  python3 limits.py plant TABLES OUT K N   plants them in the whales that heard shots, part K of N. An hour with 80 processes for all of them
  python3 limits.py tell LINES             judges them against the scores in scores/, a minute

The same whales, random moments and limits as in the test. A size is ruled out if what it adds exceeds what the real shots did by more than 2.24
errors, over zero and over the deaf whales, and if it adds something by more than 2.24 errors.
"""

import sys

import air_gun_pause as g
import replay

SIZES = [(v, 0.0) for v in (0.003, 0.004, 0.005, 0.006)] + [(0.0, 1 / v) for v in (40, 30, 25)]  # s later, share of shots with a pause


def planted(r):
    out = [[g.score(r)]]
    for delay, share in SIZES:
        out.append([g.score(g.plant(r, delay, share, 1 if delay else 2, m)) for m in range(g.TIMES)])
    return {"station": r["station"], "weeks": [g.week(r)], "leak": r["leak"], "scores": out}


def tell(ears, none, sizes, say=print):
    for kind, (delay, share) in sizes:
        col = 0 if delay else 2
        heard, deaf, adds = g.items(ears, col), g.items(none, col), g.added(ears, col, kind)
        got = [g.a.contrast(*c) for c in (((1, adds), (-1, heard)), ((1, adds), (-1, heard), (1, deaf)), ((1, adds),))]
        over = [v / e for v, e in got]
        what = f"{1000 * delay:.0f} ms later after every shot" if delay else f"a pause after 1 shot in {1 / share:.0f}"
        say(
            f"{what}: more than the shots did by {over[0]:.1f} errors over zero, {over[1]:.1f} over deaf whales, adds {got[2][0]:+.4f} by {over[2]:.1f} errors: "
            + ("ruled out" if min(over) > g.Z else "NOT ruled out")
        )


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "plant" and len(rest) == 4:
        k, n = int(rest[2]), int(rest[3])
        mine = lambda r: g.takes_part(r) and r["leak"] <= g.LEAK and g.number(r["file"]) % n == k
        g.each(planted, [(r["file"], r) for r in g.lines(rest[0]) if mine(r) and g.score(r)], rest[1])
    elif step == "tell" and len(rest) == 1:
        test = [r for r in replay.read() if r["leak"] <= g.LEAK]
        ears, none = [r for r in test if len(r["weeks"]) == 1 and r["scores"][0][0]], [r for r in test if len(r["weeks"]) == 2]
        lines = list(g.lines(rest[0]))
        if sorted(r["job"].split("/")[-1] for r in lines) != sorted(r["file"] for r in ears):
            sys.exit("not complete")
        tell(ears, none, [(1, g.REACTIONS[1])])
        tell(lines, none, [(k, s) for k, s in enumerate(SIZES, 1) if s[0]])
        tell(ears, none, [(2, g.REACTIONS[2])])
        tell(lines, none, [(k, s) for k, s in enumerate(SIZES, 1) if s[1]])
    else:
        sys.exit(__doc__)
