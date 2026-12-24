"""Secondary screen. A fixed reply row should describe one target per world.

One column of flags per comparable repeated reply, regardless of the number
of cues. Dropping a date removes checks only. It does not change the draws.
"""
import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from reply_power import TESTS, Test

TRACKS = {
    "switch_contagion": 268, "matched_repeats": 257, "long_coda_long_pause": 274,
    "rare_answers_rare": 261, "count_direction": 251, "cross_transition": 252,
    "tempo_following": 269, "regularity_following": 264, "ending_following": 253,
    "change_following": 250,
}
WORLDS = 60


def prepare(track, test, path):
    """Check the historical next-start clusters and recover the reference for each cue."""
    recs = test.m.read(path)
    rows = {x["row"]: x for calls in recs.values() for x in calls}
    targets = [case["reply_row"] for case in test.cs]
    if not np.array_equal(np.unique(targets, return_inverse=True)[1], test.cluster):
        raise ValueError(f"T-{track}: draw clusters and reply rows disagree")
    groups = defaultdict(lambda: defaultdict(list))
    offset = np.zeros(len(targets))
    for i, case in enumerate(test.cs):
        cue, reply = rows[case["row"]], rows[case["reply_row"]]
        if cue["rec"] != reply["rec"] or cue["role"] == reply["role"]:
            raise ValueError("Reply outside the recording or by the cue role")
        ref = None
        if track in (250, 251, 257, 268):
            prev = next(x for x in reversed(recs[cue["rec"]])
                        if x["role"] == reply["role"] and cue["start"] - 60 <= x["start"] < cue["start"])
            if track == 250:
                offset[i] = np.log(prev["dur"])
            else:
                ref = prev["n"]
        if track == 274:
            offset[i] = cue["end"]
        groups[reply["row"]][ref].append(i)

    # Compare only within the same reference. Any offending subgroup flags its target once.
    checks = {r: [ids for ids in refs.values() if len(ids) > 1] for r, refs in groups.items()}
    checks = {r: sub for r, sub in checks.items() if sub}
    days = np.array([rows[r]["tag"] for r in checks])

    def flags(y):
        values = np.exp(y) + offset if track == 274 else y + offset
        if not np.isfinite(values).all():
            raise ValueError("Nonfinite target reconstruction")
        bad = np.zeros((len(values), len(checks)), dtype=bool)
        for j, sub in enumerate(checks.values()):
            for ids in sub:
                bad[:, j] |= np.ptp(values[:, ids], axis=1) > 1e-8
        return bad

    repeats = sum(n > 1 for n in Counter(targets).values())
    observed = int(flags(test.y[None, :]).sum())
    gain = test.gains(test.y, [np.arange(len(targets))], test.start(test.y))[0]
    # T-261's original scorer relearns the outcome in each fold. T-2103 freezes it.
    source = test.m.lodo(test.m.folds(test.views))
    original = np.array([base - extra for base, extra, *_ in source.values()])
    if track != 261:
        np.testing.assert_allclose(gain, original, atol=1e-8, rtol=0)
    return (track, len(targets), len(gain), f"{gain.mean():+.7f}", f"{original.mean():+.7f}",
            len(groups), repeats, len(days), observed), days, flags


def rarity(path):
    """Post hoc T-261 replay. Keep the fold-specific cue throughout, vary y and X separately."""
    test = Test("rare_answers_rare", path)
    m = test.m
    fixed = test.gains(test.y, [np.arange(len(test.y))], test.start(test.y))[0]
    source = m.lodo(m.folds(test.views))
    cases, replies, scores = set(), set(), []
    print("held train test dy_train dy_test dX_train dX_test replies gain2103 refit_y refit_X gain261".replace(" ", "\t"))
    for i, (day, tr, te, _) in enumerate(test.folds):
        view = test.views[day]
        key = lambda cs: [(x["row"], x["reply_row"]) for x in cs]
        if key(view) != key(test.cs):
            raise ValueError("Different cue or reply rows")
        dy = np.array([x["y"] for x in view]) != test.y
        db = np.array([x["base"] for x in view]) != test.X
        if db[:, 1:].any():
            raise ValueError("Baseline changed outside previous-count rarity")
        changed = [view[j] for j in np.flatnonzero(dy)]
        cases.update(x["row"] for x in changed)
        targets = {x["reply_row"] for x in changed}
        replies.update(targets)

        def gain(cs):
            b = m.losses(cs, tr, te)
            return b.mean() - m.losses(cs, tr, te, m.cue_values(view)).mean()

        np.testing.assert_allclose(gain(test.cs), fixed[i], atol=1e-8, rtol=0)
        y_only = gain([dict(a, y=b["y"]) for a, b in zip(test.cs, view)])
        x_only = gain([dict(a, base=b["base"]) for a, b in zip(test.cs, view)])
        scores.append([fixed[i], y_only, x_only, source[day][0] - source[day][1]])
        print(m.DEV[day], len(tr), len(te), dy[tr].sum(), dy[te].sum(), db[tr].sum(), db[te].sum(),
              len(targets), *(f"{x:+.8f}" for x in scores[-1]), sep="\t")
    print("# Distinct cues and replies with changed y across folds", len(cases), len(replies), sep="\t")
    print("# Equal-date mean gains in column order", *(f"{x:+.8f}" for x in np.mean(scores, 0)), sep="\t")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--rarity", action="store_true", help="post hoc T-261 fold comparison only")
    args = parser.parse_args()
    path = args.dialogues
    if args.rarity:
        return rarity(path)
    panels = []
    for name in TESTS:
        if name in TRACKS:
            test = Test(name, path)
            panels.append((test, *prepare(TRACKS[name], test, path)))
    print("track cases dates gain2103 gain_source targets repeated checked observed_bad "
          "shared weight median_link worlds bad_target_worlds bad_worlds no_02Mar2015 min_drop_date".replace(" ", "\t"))
    for test, summary, days, flags in panels:
        for shared in (1, 0):
            w = test.strength(.3, shared, start=9)
            y = np.array([test.draw(w, shared, np.random.default_rng([k, 30, shared])) for k in range(WORLDS)])
            bad = flags(y)
            link = np.median([test.link(row) for row in y])
            dropped = {day: bad[:, days != day].any(1).sum() for day in test.m.DEV}
            print(*summary, shared, f"{w:.6f}", f"{link:.4f}", WORLDS, bad.sum(), bad.any(1).sum(),
                  dropped["sw061b"], min(dropped.values()), sep="\t")


if __name__ == "__main__":
    main()
