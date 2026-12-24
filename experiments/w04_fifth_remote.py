"""W04's fifth-click rule, unchanged, on the 2022-2023 CETI remote sheets (S62R).
See w04-fifth-remote-plan.md.

  python -I experiments/w04_fifth_remote.py REMOTE_DIR --power   # never reads gap 4
  python -I experiments/w04_fifth_remote.py REMOTE_DIR           # planned score
  python -I experiments/w04_fifth_remote.py REMOTE_DIR --starts  # how much hangs on the random start (added in review)

REMOTE_DIR holds the 33 Haifa .xls sheets. Needs xlrd. The reader, the duplicate rule
and the opening come from w04_remote.py, the cut and the odds ratio from w04_fifth_click.py.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w04_fifth_click as fifth
import w04_remote as remote

SEED = 20261223
# share with a quick fifth click on the other Caribbean dates of #1342
QUICK = {(True, True): 10 / 12, (True, False): 5 / 23, (False, True): 13 / 17, (False, False): 141 / 962}


def calls(folder):
    rows, dropped, bad = remote.build(folder)
    out = [r for r in rows if remote.opening(r)]
    if (len(rows), len(dropped), len(bad), len(out)) != (1099, 85, 0, 168):
        raise SystemExit("Counts differ from the published #1058 counts. Stop.")
    return out


def verdict(rows, rng, reps):
    keys = sorted({k for k, _ in rows})
    ratio = fifth.adjusted(rows)
    lo, hi = fifth.interval(rows, fifth.adjusted, rng, reps)
    worst = min((fifth.adjusted([r for r in rows if r[0] != k]), k) for k in keys)
    name = "HOLDS" if lo > 1 and worst[0] >= 2 else "FAILS" if ratio < 1.5 else "UNRESOLVED"
    return name, ratio, lo, hi, worst


def main():
    rng = random.Random(SEED)
    kept = [r for r in calls(sys.argv[1]) if r["n"] >= 5]
    if "--power" in sys.argv:
        # gap 4 is replaced by a drawn value before anything is counted
        cells = [(remote.key_of(r["file"]), [1000 * g for g in r["gaps"][:3]], r["n"]) for r in kept]
        for keep in (True, False):
            v = [n for _, g, n in cells if fifth.sharp(g) == keep]
            print("sharp" if keep else "mild", len(v), "with a fifth click,", sum(n >= 7 for n in v), "reach seven")
        for label, rates in (("rule as strong as in #1342", QUICK), ("no effect", dict.fromkeys(QUICK, 169 / 1014))):
            got = {"HOLDS": 0, "FAILS": 0, "UNRESOLVED": 0}
            for _ in range(200):
                rows = [(k, g + [100 if rng.random() < rates[fifth.sharp(g), n >= 7] else 200] + [100] * (n - 5))
                        for k, g, n in cells]
                got[verdict(rows, rng, 200)[0]] += 1
            print(label, got)
        return
    rows = [(remote.key_of(r["file"]), [1000 * g for g in r["gaps"]]) for r in kept]
    for keep in (True, False):
        for quick in (True, False):
            v = [g for _, g in rows if fifth.sharp(g) == keep and (g[3] < fifth.CUT) == quick]
            print("sharp" if keep else "mild", "then", "quick" if quick else "slow", "fifth:",
                  f"{sum(len(g) >= 6 for g in v)}/{len(v)} reach seven")
    if "--starts" in sys.argv:
        low = [fifth.interval(rows, fifth.adjusted, random.Random(k), 2000)[0] for k in range(1, 201)]
        print(f"lower end above 1 with {sum(x > 1 for x in low)} of 200 starts, 0 with {sum(x == 0 for x in low)}")
        by = {k: [r for r in rows if r[0] == k] for k in sorted({k for k, _ in rows})}
        many = [fifth.adjusted([r for k in rng.choices(list(by), k=len(by)) for r in by[k]]) for _ in range(200000)]
        print(f"200,000 resamples: {sum(x <= 1 for x in many) / len(many):.2%} at or below 1, {sum(x == 0 for x in many) / len(many):.2%} at 0")
        return
    name, ratio, lo, hi, worst = verdict(rows, rng, 2000)
    print(f"adjusted odds ratio {ratio:.1f} [{lo:.1f}, {hi:.1f}], without {worst[1]} {worst[0]:.1f}: {name}")


if __name__ == "__main__":
    main()
