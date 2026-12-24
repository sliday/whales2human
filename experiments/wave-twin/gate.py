"""Post-score selector; the original decision and its two controls stay fixed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import twin as t


def extend(x):
    shape, level, _, pre, late, rotate = x.scores
    selected = (shape, pre, late, rotate) if x.close else (level,) * 4
    return x._replace(scores=x.scores + selected)


def views(data):
    for k in (6, 7):
        yield f"rank{k}", {key: v for key, v in data.items() if key[0] == k}
    for date in t.sizes(data):
        yield f"omit{date}", {k: v for k, v in data.items() if k[1] != date}


def decide(d):
    n = t.sizes(d)
    close = t.subset(d, lambda x: x.close)
    m = t.sizes(close)
    if (
        sum(n.values()) < 150
        or sum(m.values()) < 30
        or sum(m[g] >= 5 and n[g] - m[g] >= 5 for g in n) < 4
    ):
        return "inconclusive"
    a = t.summarize(d)
    c = t.summarize(close)
    ok = (
        a[6] - a[1] >= 0.03 - 1e-12
        and a[6] > a[0]
        and c[0] - max(c[1], *c[3:6]) >= 0.10 - 1e-12
    )
    stable = all(
        len(s) == 10 and s[6] > max(s[:2])
        for s in [t.summarize(sub) for _, sub in views(d)]
    )
    return "pass" if ok and stable else "fail"


def table(label, d):
    rows = [r for v in d.values() for r in v]
    if not rows:
        print(label, "0 NA")
        return

    def switches(i, j):
        return sum(r.scores[i] > r.scores[j] for r in rows)

    print(
        label,
        len(rows),
        sum(v > 0 for v in t.sizes(d).values()),
        *(f"{switches(i, j)}/{switches(j, i)}" for i, j in [(0, 1), (6, 1), (6, 0)]),
        *(f"{s:.5f}" for s in t.summarize(d)),
    )


def main(directory):
    d = {}
    print("rank date q r f near edges unique pairs clip")
    for item in t.sources((6, 7)):
        key = item[:2]
        if key in d:
            raise ValueError("duplicate key")
        flow, rows = t.analyze(directory, item)
        d[key] = [extend(r) for r in rows]
        print(*key, *flow, len(rows), sum(x.clip for x in rows), flush=True)
    print(
        "subset N groups wins/losses:S-L H-L H-S shape level near pre late rotate hybrid Hpre Hlate Hrotate"
    )
    for label, keep in [
        ("all", lambda x: True),
        ("inside", lambda x: x.close),
        ("outside", lambda x: not x.close),
    ]:
        data = t.subset(d, keep)
        table(label, data)
        for k, v in data.items():
            table(f"{k[0]}:{k[1]}", {k: v})
        for date in t.sizes(data):
            table(date, {k: v for k, v in data.items() if k[1] == date})
        for name, part in views(data):
            table(name, part)
        print(
            "pooled hit/miss/tie",
            *[
                "/".join(
                    str(sum(x.scores[i] == v for rows in data.values() for x in rows))
                    for v in (1, 0, 0.5)
                )
                for i in range(10)
            ],
        )
    print("verdict", decide(d))
    print("hybrid errors by q ticks; * tie, + inside")
    for (rank, date), rows in d.items():
        print(
            rank,
            date,
            *(
                f"{a[0]}:{b[0]}"
                + ("*" if score[6] == 0.5 else "")
                + ("+" if close else "")
                for (a, b), score, _, close in rows
                if score[6] != 1
            ),
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
