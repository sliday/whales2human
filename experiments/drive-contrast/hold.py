"""Test the locked voltage choice against new pairs of pressure cuts."""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choose as c
import receive as r


def stats(real):
    right = [j for j, v in real.items() if v == [j]]
    wrong = [j for j, v in real.items() if len(v) == 1 and v != [j]]
    many = [j for j, v in real.items() if len(v) > 1]
    empty = [j for j, v in real.items() if not v]
    plus = [j for j, v in real.items() if v == [(j + 1) % 180]]
    return right, wrong, many, empty, plus


def decide(choice, days, wrong, shams):
    if shams:
        return "invalid"
    if choice != 7 or len(days) != 2 or wrong:
        return "reject"
    return "pass" if all(5 * a >= 4 * n and a > b for n, a, b in days) else "reject"


def labels(keys):
    return "all" if keys == list(range(180)) else str(keys)


def panel(root, second):
    folder = root / "pressure"
    lib = c.bank(c.waves(root, second))
    real, late = {}, {}
    for j in r.KEPT:
        name = f"{j}-{second}"
        (dist,) = np.fromfile(folder / (name + ".f64"), dtype="<f8")
        c.require(0 < dist < 150, "invalid range")
        delay = round(dist * 100000 / 1450)
        ys = [c.wave(folder / f"{name}-{k}.f32") for k in range(4)]
        a, b = (c.match(lib, ys, delay + lag) for lag in (0, 13700))
        real[j], late[j] = c.scan.hits(a), c.scan.hits(b)
        top = np.argsort(-a, kind="stable")[:2]
        best = " ".join(f"{k}:{a[k]:.6f}" for k in top)
        print(
            j,
            second,
            f"{a[j]:.6f}",
            best,
            labels(real[j]),
            f"{b.max():.6f}",
            labels(late[j]),
        )
    return real, late


def report(choice, utc, sets):
    order = (12, 7) if choice == 12 else (7, 12)
    days = []
    wrong = shams = 0
    for date in sorted({utc[j][:10] for j in r.KEPT}):
        ids = [j for j in r.KEPT if utc[j][:10] == date]
        matches = []
        for s in order:
            real, late = sets[s]
            good, bad, multi, empty, next_key = stats({j: real[j] for j in ids})
            shifted = sum(len(late[j]) for j in ids)
            print(
                date,
                s,
                "n",
                len(ids),
                "correct",
                good,
                "wrong",
                bad,
                "ties",
                multi,
                "no hit",
                empty,
                "+1",
                next_key,
                "sham keys",
                shifted,
            )
            matches.append(set(good))
            shams += shifted
            if s == choice:
                wrong += len(bad)
        a, b = matches
        days.append((len(ids), len(a), len(b)))
        print(
            "keep only",
            date,
            "compare",
            *order,
            "hits",
            len(a),
            len(b),
            "gained",
            sorted(a - b),
            "lost",
            sorted(b - a),
        )
    print(
        "choice",
        choice,
        "shifted hits",
        shams,
        "verdict",
        decide(choice, days, wrong, shams),
    )


def main(root):
    utc = c.catalog(root)
    rows = r.check_panel(utc)
    choice_bytes = (c.HERE / "choice.txt").read_bytes()
    c.require(
        sha256(choice_bytes).hexdigest()
        == "a893a9c062a6d345ba74871841d4f61c0518d355956132d8ee6265b3ab9ca6cc",
        "choice lock",
    )
    pairs = [
        list(map(int, x.split())) for x in choice_bytes.decode().splitlines()[3:-1]
    ]
    c.require([j for j, _, _ in pairs] == list(range(180)), "key order")
    choice = c.pick([a for _, a, _ in pairs], [b for _, _, b in pairs])
    c.require(
        choice_bytes.decode().splitlines()[-1] == f"choice {choice}", "different choice"
    )
    c.require(
        r.manifest(root / "pressure") == (c.HERE / "pressure.sha256").read_text(),
        "pressure digests",
    )
    print(
        "scheduled",
        len(rows),
        "paired",
        len(r.KEPT),
        "range exclusions",
        sorted(set(rows) - set(r.KEPT)),
    )
    print("event second listed_score first:score second:score hits max_sham sham_hits")
    sets = {s: panel(root, s) for s in r.SECONDS}
    report(choice, utc, sets)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
