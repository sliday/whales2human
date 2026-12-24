"""Post hoc checks requested in reviews of #1800. No new choices of pairs."""

import sys
from math import log
from pathlib import Path
from statistics import correlation

from scipy.stats import binom, fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stroke_replay import STABLE, cohort, matches, parent


def both(rows):
    return sum(c["status"] == "both" for c in rows), len(rows)


def review(early, later):
    for name, panel in (("early", early), ("later", later)):
        print(name)
        for cue in (1, 0):
            on_time = [c for c in panel if c["cue"] == cue and not c["Y"] and c["status"] in STABLE]
            print("on time", "cue" if cue else "grid", both(on_time))

    stable = [c for c in early if c["status"] in STABLE]
    late = [c for c in early if c["cue"] and c["Y"]]
    grid = [c for c in stable if not c["cue"]]
    planned = [c for c in late if c["status"] in STABLE]
    print("planned and phase < 1", both(planned), both([c for c in planned if c["phase"] < 1]))
    raw = [c["line"] for c in late if max(c["A"], c["M"]) < 0.5]
    print("both regardless of stability", len(raw), "of", len(late), raw)
    for c in late:
        if c["line"] in (286, 741, 1231):
            print(
                "line, replay, fit, phase, prior A/M",
                c["line"],
                c["replay"],
                c["quality"],
                c["phase"],
                c["priorA"],
                c["priorM"],
            )
    print(
        "grid log correlation",
        len(grid),
        correlation([log(c["A"]) for c in grid], [log(c["M"]) for c in grid]),
    )
    hits, total = both([c for c in grid if c["Y"]])
    x, n = both(planned)
    print(
        "late grid",
        hits,
        total,
        "iid tail",
        binom.sf(x - 1, n, hits / total),
        "iid majority probability",
        binom.sf(n // 2, n, [0.6, 0.7]),
    )

    declines = []
    for cue in (1, 0):
        group = [c for c in early if c["cue"] == cue and c["Y"] and c["status"] == "unstable"]
        n_both = sum(max(c["priorA"], c["priorM"]) < 0.5 for c in group)
        n_any = sum(min(c["priorA"], c["priorM"]) < 0.5 for c in group)
        print("prior falls below half, both/any/total", n_both, n_any, len(group))
        declines.append((n_both, len(group) - n_both))
    print(
        "iid Fisher both",
        [float(fisher_exact(declines, alternative=a).pvalue) for a in ("two-sided", "greater")],
    )

    for cue in (1, 0):
        pool = [c for c in stable if c["cue"] == cue and c["phase"] < 1]
        print(
            "cue" if cue else "grid",
            "1+ / 5+ ends / pool / in 061b dive 8",
            sum(c["n_codas30"] >= 1 for c in pool),
            sum(c["n_codas30"] >= 5 for c in pool),
            len(pool),
            sum((c["tag"], c["dive"]) == ("061b", 8) for c in pool),
        )
    hits = [(c, g) for c, g in matches(early) if c["Y"] and c["status"] == "both"]
    print(
        "joint cues: dives, dates",
        len({(c["tag"], c["dive"]) for c, _ in hits}),
        len({c["date"] for c, _ in hits}),
    )
    for c, g in hits:
        print(
            c["line"],
            c["tag"],
            c["dive"],
            "grid dive",
            g["dive"],
            "absolute m, s",
            abs(c["depth"] - g["depth"]),
            abs(c["t"] - g["t"]),
        )


if __name__ == "__main__":
    cases = cohort(Path(sys.argv[1]))
    review(
        [c for c in cases if c["date"] in parent.DEV_DATES],
        [c for c in cases if c["date"] not in parent.DEV_DATES],
    )
