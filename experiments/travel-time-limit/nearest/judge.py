"""Usage: python3 -I judge.py CELLS_DIR [--outside SETS.csv] [--recount COUNTS.csv] [--shown CELL:SET ...]

Sections 1, 4, 5 and 7 of the plan: the table of cells, the limits, the checks, the verdict and its sentences, from the
rows that nearest.py wrote. Writes CELLS_DIR/table.csv.

--outside  the outside author's rows: cell, set, the three moves, both beats, and the ten numbers of nearest.SHARES in
           that order (the order of plan-outside.md, section 3). Read by position, one header line
--recount  what the outside author counted in our rows: cell, sets missed by both, changes, reached, kept, kept_reached
--shown    a differing set for which a click on the edge of a 1e-9 margin was shown (section 6). A human decision

Without both files the verdict is provisional.
"""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nearest
import verdict as published

ENOUGH = 2 / 3
TOLD_AGAINST = 28.12  # published median of cell 8, 5 ms from every whale
AGREE = 1e-6
COUNTED = ("minutes", "under_tenth", "unreached", "changes", "reached", "kept", "kept_reached")
WHOLE = ("move1", "move2", "move3", *COUNTED)
BEATS = ("recomputed_pooled", "recomputed_nearest_pooled")
WEIGHTS = ("weight", "weight_reached", "weight_kept_reached")
OUTSIDE = ("cell", "set", "move1", "move2", "move3", *BEATS, *nearest.SHARES)
OUTSIDE_CELLS = (24, 43, 44, 45, 46, 65)
DECIDE = (43, 44, 45, 46)
RECEIPT = (*range(43, 57), 65)
MEANING = {
    nearest.A: "the nearest whale of the minute, clicking or not",
    nearest.B: "the nearest whale clicking at that moment",
    nearest.C: "the nearest whale that the score can use",
    nearest.MUTED: "as the last one, with minutes muted at random",
    "partner": "fixed partner",
    "every": "every whale",
}
CELLS = {c.number: c for c in (*nearest.AGAIN, *nearest.DECIDE, *nearest.REST, *nearest.COUNTS)}
WORDS = {"open": "open", "unclear": "unclear", "closed": "excluded"}


# ---------------------------------------------------------------- one cell


def table(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    return {name: np.array([float(r[name] or "nan") for r in rows]) for name in nearest.HEAD}


def load(folder):
    out = {}
    for number, cell in CELLS.items():
        path = folder / f"cell-{number:02d}.csv"
        out[number] = table(path) if path.exists() else {"set": []}
        if list(out[number]["set"]) != list(range(cell.sets)):
            raise SystemExit(f"cell {number} is not complete")
    return out


def pooled(x):
    """R and S, plain and weighted, and the minutes hardly or never reached. Always a ratio of sums over all sets."""
    s = {name: x[name].sum() for name in nearest.SHARES}
    return {
        "R": s["reached"] / s["changes"],
        "S": s["kept_reached"] / s["kept"],
        "R_weighted": s["weight_reached"] / s["weight"],
        "S_weighted": s["weight_kept_reached"] / s["weight"],
        "under_tenth": s["under_tenth"] / s["minutes"],
        "unreached": s["unreached"] / s["minutes"],
    }


def missed(x):
    """Number of sets missed by both published beats, and number of sets."""
    return int(published.missed(x).sum()), len(x["set"])


def state(x):
    return published.state(*missed(x))


def percent(share):
    """Whole percent, below 10% with one decimal."""
    return f"{100 * share:.0f}%" if share >= 0.0995 else f"{100 * share:.1f}%"


def share_words(x):
    k, n = missed(x)
    low, high = published.interval(k, n)
    return f"{percent(k / n)} ({100 * low:.1f} to {100 * high:.1f}%, {WORDS[state(x)]})"


def limit(cells, who):
    """The limit of one meaning without a delay, by the base plan's rule."""
    curve = {CELLS[c].size: state(x) for c, x in cells.items() if CELLS[c].who == who and not CELLS[c].delay}
    return published.limit_words(curve).replace("closed", "excluded").replace("no limit found", "none found")


# ---------------------------------------------------------------- the outside program


def read_outside(path):
    with path.open(newline="") as f:
        rows = list(csv.reader(f))[1:]
    if any(len(r) != len(OUTSIDE) for r in rows):
        raise SystemExit(f"{path}: needs the {len(OUTSIDE)} columns {', '.join(OUTSIDE)}")
    out = {}
    for r in rows:
        row = dict(zip(OUTSIDE, map(float, r), strict=True))
        out.setdefault(int(row["cell"]), {})[int(row["set"])] = row
    return out


def same_set(ours, theirs):
    whole = all(ours[name] == theirs[name] for name in WHOLE)
    beats = all(abs(ours[name] - theirs[name]) <= AGREE for name in BEATS)
    return whole and beats and all(abs(ours[name] - theirs[name]) <= AGREE * abs(ours[name]) for name in WEIGHTS)


def same_side(ours, theirs):
    lines = (published.REAL["pooled"], published.REAL_NEAREST)
    return all((ours[name] <= at) == (theirs[name] <= at) for name, at in zip(BEATS, lines, strict=True))


def differing(x, theirs):
    """Sets 0 to 99 of one cell in which the two programs differ, and those that are missing or cross a published value."""
    ours = [{name: x[name][i] for name in OUTSIDE[1:]} for i in range(100)]
    bad = [i for i in range(100) if i not in theirs or not same_set(ours[i], theirs[i])]
    return bad, [i for i in bad if i not in theirs or not same_side(ours[i], theirs[i])]


def outside_agrees(cells, outside, shown):
    """For each cell: do the programs agree, up to one shown set on the edge of a margin?"""
    out = {}
    for c in OUTSIDE_CELLS:
        bad, crossed = differing(cells[c], outside.get(c, {}))
        out[c] = not bad or (len(bad) == 1 and not crossed and (c, bad[0]) in shown)
        if bad:
            print(f"outside program, cell {c}: {len(bad)} sets differ {bad[:10]}, {len(crossed)} of them cross a published value")
    return out


def recount_agrees(cells, path):
    with path.open(newline="") as f:
        theirs = {int(r[0]): [int(x) for x in r[1:]] for r in list(csv.reader(f))[1:]}
    ours = {c: [missed(cells[c])[0], *(int(cells[c][name].sum()) for name in COUNTED[3:])] for c in DECIDE}
    return theirs == ours


# ---------------------------------------------------------------- checks and verdict


def checks(cells, outside=None, recount=None):
    """Every check that stops the verdict. outside: outside_agrees(..). recount: did the outside author count the same?"""
    got = {c: pooled(cells[c]) for c in (24, *DECIDE)}
    out = {
        "S, the push arrives where the score looks": all(got[c]["S"] >= ENOUGH for c in (45, 46)),
        "R, somebody pushes": all(got[c]["R"] >= ENOUGH for c in DECIDE),
        "the same code on meaning A": got[24]["R"] < ENOUGH and got[24]["S"] < ENOUGH,
        "receipt": published.receipt_holds(cells, [c for c in RECEIPT if c in cells]),  # 65 may be removed
        "told the whale": told_holds(cells[46]["told"]),
    }
    if outside is not None:
        out["outside program"] = all(outside[c] for c in (24, *DECIDE))
    if recount is not None:
        out["outside count of our rows"] = recount
    return out


def told_holds(told, against=TOLD_AGAINST):
    return bool(np.median(told) >= published.TOLD * against)


def word(at_4, at_5):
    if at_5 == "closed":
        return "caught"
    return "escapes" if at_4 == at_5 == "open" else "unsettled"


def verdict(good, b, c):
    if not good:
        return "no verdict"
    if b == c == "caught":
        return "the answer falls"
    if b == c == "escapes":
        return "it holds for all three meanings"
    if {b, c} == {"escapes", "caught"}:
        return "it depends on the meaning"
    return "inconclusive"


# ---------------------------------------------------------------- the sentences of sections 1 and 7


def correction(final, cells):
    """Which version of the last sentences of the correction goes out."""
    if final == "no verdict":
        return 'The correction of section 1 stays as it stands, with "in trial runs".'
    a, b, c = (np.divide(*missed(cells[n])) for n in (24, 44, 46))
    if b < a and c < a:
        return 'In the correction of section 1, "in trial runs" becomes "in a later run".'
    return (
        'The last two sentences of the correction become: It also called this meaning "the kindest to the published '
        'limit". We had no evidence for that.'
    )


def one_meaning(name, kind, at_4, at_5):
    n = percent(np.divide(*missed(at_5)))
    if kind == "escapes":
        return f"For {name}, 5 ms escapes: it is missed in {n} of planted sets (open)."
    if kind == "caught":
        return f"For {name}, 5 ms is excluded by the 2.5% rule: it is missed in {n} of planted sets."
    return f"For {name}, the rule gives no answer: 4 ms is missed in {share_words(at_4)} and 5 ms in {share_words(at_5)}."


def sentences(final, b, c, cells, failed):
    if final == "no verdict":
        return [f"Failed: {', '.join(failed)}.", "The 53% should not be used until this is repaired."]
    n_b, n_c = (percent(np.divide(*missed(cells[n]))) for n in (44, 46))
    s_b, s_c = ("open" if state(cells[n]) == "open" else "excluded by the 2.5% rule" for n in (44, 46))
    first = {
        "it holds for all three meanings": "If only the nearest whale pushes, a push of 5 ms escapes both published beats "
        f"under all three meanings of 'nearest' that we tried: in 53%, {n_b} and {n_c} of planted sets, all open.",
        "it depends on the meaning": "Whether a push of 5 ms from the nearest whale only escapes both published beats depends "
        "on who counts as the nearest whale. It is missed in 53% of planted sets (open) if that is the nearest whale of the "
        f"minute, clicking or not, in {n_b} ({s_b}) if it is the nearest whale clicking at that moment, and in {n_c} ({s_c}) "
        "if it is the nearest whale that the score can use. We cannot say which of these a real whale would follow, so we "
        "give no single limit for one whale.",
        "the answer falls": "Our second answer does not stand as a general statement. Under the two other meanings of "
        "'nearest' that we tried, a push of 5 ms from one whale is excluded by the 2.5% rule: it is missed in "
        f"{n_b} and {n_c} of planted sets. The published 53% holds only for the meaning published first.",
        "inconclusive": "This run does not settle whether our second answer depends on who counts as the nearest whale. The "
        "published 53% holds only for the meaning published first.",
    }[final]
    out = [first]
    if final == "inconclusive":
        out.append(one_meaning(MEANING[nearest.B], b, cells[43], cells[44]))
        out.append(one_meaning(MEANING[nearest.C], c, cells[45], cells[46]))
    r, s = ([percent(pooled(cells[n])[name]) for n in (24, 44, 46)] for name in "RS")
    alone = {
        "escapes": "escapes under both",
        "caught": "escapes under the first and is excluded under the second",
        "unsettled": "escapes under the first and is not settled under the second",
    }[b]
    out.append(
        f"At 5 ms, the push reached {r[0]}, {r[1]} and {r[2]} of the clicks with a regular interval before and after, in the "
        f"scored minutes. Of the clicks that the nearest-only score used, {s[0]}, {s[1]} and {s[2]} were pushed by the very "
        "whale being scored. Trial runs before the freeze had pointed to 'depends on the meaning', and we chose the two other "
        "meanings after seeing the first of these runs. With only the first two meanings, the result would be: 5 ms "
        f"{alone}. 'Whale' here means one followed track."
    )
    if state(cells[43]) == state(cells[45]) == "open":
        out.append(
            "(May be added) At 4 ms a push from one whale escapes under all three meanings, while the same push from every "
            "whale is excluded (0 of 150)."
        )
    for c in (51, 56):
        if state(cells[c]) != "closed":
            out.append(f"The beats cannot catch even 12 ms from one whale, if that is {MEANING[CELLS[c].who]}.")
    return out


# ---------------------------------------------------------------- report


def line(number, x):
    """One row of table.csv."""
    c = CELLS[number]
    row = {"cell": number, "meaning": MEANING[c.who], "ms": c.size, "delay_s": c.delay, "sets": len(x["set"]), **pooled(x)}
    if c in nearest.COUNTS:
        return row
    k, n = missed(x)
    row["missed_by_both"], (row["low"], row["high"]), row["state"] = k, published.interval(k, n), WORDS[state(x)]
    for r in ("recomputed", "published"):
        row[f"pooled_at_or_below_{r}"] = int(published.low_beats(x, r).sum())
        row[f"nearest_at_or_below_{r}"] = int((x[f"{r}_nearest_pooled"] <= published.REAL_NEAREST).sum())
        row[f"16_july_at_or_below_{r}"] = int((x[f"{r}_2017-07-16"] <= published.REAL["2017-07-16"]).sum())
        row[f"median_pooled_{r}"] = float(np.median(x[f"{r}_pooled"]))
        row[f"median_nearest_{r}"] = float(np.median(x[f"{r}_nearest_pooled"]))
    return row


def judge(cells, outside=None, recount=None):
    good = checks(cells, outside, recount)
    b, c = word(state(cells[43]), state(cells[44])), word(state(cells[45]), state(cells[46]))
    final = verdict(all(good.values()), b, c)
    failed = [name for name, passed in good.items() if not passed]
    return final, good, {"B": b, "C": c}, sentences(final, b, c, cells, failed)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cells", type=Path)
    ap.add_argument("--outside", type=Path)
    ap.add_argument("--recount", type=Path)
    ap.add_argument("--shown", nargs="*", default=[])
    args = ap.parse_args()
    cells = load(args.cells)
    if (missed(cells[23]), missed(cells[24])) != ((98, 150), (212, 400)):
        raise SystemExit("cells 23 and 24 are not the published ones")
    outside, recount = None, None
    if args.outside:
        shown = {tuple(map(int, x.split(":"))) for x in args.shown}
        outside = outside_agrees(cells, read_outside(args.outside), shown)
        if not outside[65]:
            print("cell 65 is removed: the outside program disagrees. Nothing else stops, unless all cells use the faulty step")
            del cells[65]
    if args.recount:
        recount = recount_agrees(cells, args.recount)
    rows = [line(number, x) for number, x in sorted(cells.items())]
    with (args.cells / "table.csv").open("w", newline="") as f:
        write = csv.DictWriter(f, rows[-1], lineterminator="\n")
        write.writeheader()
        write.writerows(rows)
    for row in rows:
        seen = f"missed by both {share_words(cells[row['cell']])}" if "state" in row else "no beat worked out"
        print(f"cell {row['cell']}: {row['ms']:g} ms, {row['delay_s']:g} s, {row['meaning']}: R {row['R']:.3f}, S {row['S']:.3f}, "
              f"weighted {row['R_weighted']:.3f} and {row['S_weighted']:.3f}, minutes under one in ten {row['under_tenth']:.3f}, "
              f"with none {row['unreached']:.3f}; {seen}")  # fmt: skip
    print("== Limits without a delay\n  meaning A, as published: none found up to 12 ms")
    for name, who in (("B", nearest.B), ("C", nearest.C)):
        print(f"  meaning {name}: {limit(cells, who)}")
    for c in (44, 46):
        print(f"told the whale, cell {c}: median {np.median(cells[c]['told']):+.2f}, bar {published.TOLD * TOLD_AGAINST:+.2f}")
    final, good, words, text = judge(cells, outside, recount)
    print("== Checks")
    for name, passed in good.items():
        print(f"  {name}: {'passes' if passed else 'FAILS'}")
    print(f"== Meanings: B {words['B']}, C {words['C']}")
    print(f"VERDICT: {final}{'' if args.outside and args.recount else ' (provisional)'}")
    print("\n".join(["", *text, "", correction(final, cells)]))


if __name__ == "__main__":
    main()
