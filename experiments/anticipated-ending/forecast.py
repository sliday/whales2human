"""Shared date-blocked comparisons for H04–H08."""

import csv
from statistics import mean
import surprise as h2

# Seconds on the recorder. Source and caveats in tempo-plan.md in this folder.
FLAGS = dict(
    zip(
        "061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
        [26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620],
    )
)
PANELS = [("development", h2.DEV), ("later", h2.TEST)]


def released(*calls):
    return any(c.tag in FLAGS and c.marks[-1] >= (FLAGS[c.tag] - 30) * h2.SEC for c in calls)


def panel(call):
    return "development" if call.tag in h2.DEV else "later"


def write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def describe(values):
    if not values:
        return "no dates"
    if len(values) == 1:
        return f"{values[0]:.7f} (one date)"
    drops = [(sum(values) - x) / (len(values) - 1) for x in values]
    return f"{mean(values):.7f} delete-one [{min(drops):.7f}, {max(drops):.7f}]"


def by_date(rows):
    return h2.group(rows, lambda r: r["tag"])


def equal(rows, fn):
    return mean(mean(map(fn, block)) for block in by_date(rows).values())


def predict(rows, design, binary=False):
    """design(training tags) returns a function for one event.

    It supplies baseline, swappable cue and a mapping from cue to new feature.
    """

    def fit(train, encode):
        x, y = [], []
        for r in train:
            base, cue, feature = encode(r)
            x.append(base + (feature(cue),))
            y.append(r.outcome)
        simple, _ = h2.ridge([v[:-1] for v in x], y)
        full, slope = h2.ridge(x, y)
        return mean(y), simple, full, slope

    def clip(x):
        return min(1.0, max(0.0, x)) if binary else max(0.0, x)

    dev = [r for r in rows if r.tag in h2.DEV]
    tags = {r.tag for r in dev}
    print("development slope", fit(dev, design(tags))[-1])
    out = []
    for tag in h2.DEV + h2.TEST:
        test = [r for r in rows if r.tag == tag]
        if not test:
            continue
        train = h2.training(rows, tag)
        encode = design({r.tag for r in train})
        freq, simple, full, _ = fit(train, encode)
        for block in h2.group(test, lambda r: (r.a.rec, r.a.role)).values():
            features = [encode(r) for r in block]
            cues = [c for _, c, _ in features]
            for i, (row, (base, cue, feature)) in enumerate(zip(block, features)):

                def updated(z):
                    return clip(full(base + (feature(z),)))

                shift = None
                if len(set(cues)) > 1:
                    shift = mean(
                        (updated(z) - row.outcome) ** 2 for j, z in enumerate(cues) if i != j
                    )
                out.append(
                    dict(
                        tag=tag,
                        rec=row.a.rec,
                        role=row.a.role,
                        A=row.a.row,
                        B_last=row.last.row,
                        target=row.target.row,
                        lead=row.lead,
                        y=row.outcome,
                        cue=cue,
                        feature=feature(cue),
                        freq=freq,
                        base=clip(simple(base)),
                        full=updated(cue),
                        shift=shift,
                        **row.extra(),
                    )
                )
    return out


def loss(r, key):
    return (r[key] - r["y"]) ** 2


def comparison(title, rows):
    if not rows:
        print(title, "none")
        return
    ms = [equal(rows, lambda r: loss(r, key)) for key in ("freq", "base", "full")]
    print(
        title,
        len(rows),
        "dates",
        len(by_date(rows)),
        "mean/base/full",
        h2.fmt(ms),
        "gain %",
        round(100 * (1 - ms[2] / ms[1]), 5) if ms[1] else None,
    )


def run(rows, design, binary=False):
    scores = predict(rows, design, binary)
    largest = max((t for t in h2.DEV), key=lambda t: sum(r.tag == t for r in rows))
    print("refitting without", largest)
    reduced = predict([r for r in rows if r.tag != largest], design, binary)
    for title, tags in PANELS:
        part = [r for r in scores if r["tag"] in tags]
        comparison(title, part)
        print("segments", len({r["rec"] for r in part}))
        gains = []
        for tag, block in by_date(part).items():
            delta = mean(loss(r, "base") - loss(r, "full") for r in block)
            gains.append(delta)
            print(
                tag,
                len(block),
                "gain",
                round(delta, 8),
                "improved calls",
                sum(loss(r, "base") > loss(r, "full") for r in block),
            )
        print("gain", describe(gains))
        moved = [r for r in part if r["shift"] is not None]
        if moved:
            print(
                "movable",
                len(moved),
                "actual vs shift",
                equal(moved, lambda r: loss(r, "full")),
                equal(moved, lambda r: r["shift"]),
            )
        comparison("lead>300ms", [r for r in part if r["lead"] > 0.3])
        comparison("refit", [r for r in reduced if r["tag"] in tags])
        worst = min(part, key=lambda r: loss(r, "base") - loss(r, "full"))
        print("worst", worst)
    return scores
