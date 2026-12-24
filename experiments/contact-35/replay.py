"""Perturb only the two coda origins, not their lengths or internal marks."""

import sys
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "phase-echo")]
import audit as a


def translate(rows, da, db):
    out = []
    edits = {3758: da, 3759: db}
    for m in rows:
        if m.row in (3758, 3759):
            if m.row not in edits or not a.same_bin(m.t[0], edits[m.row]):
                raise ValueError("ambiguous or incompatible start")
            d = edits.pop(m.row)
            m = replace(m, t=tuple(x + d for x in m.t))
        out.append(m)
    if edits:
        raise ValueError("row not found")
    return out


def run(root):
    a.verify(root)
    if (
        sha256((HERE.parent / "end-lock/rounds.py").read_bytes()).hexdigest()
        != "c8332395a65ece642ce6002ec03e97604df20d524d2d6eb9adb231958bc3fca9"
    ):
        raise ValueError("parent")
    import verify as v

    e = v.e
    raw = a.read(root, "dialogues.csv")
    marks = [e.r.from_csv(i, d) for i, d in raw.items() if d["REC"][2:6] in e.r.MAIN]
    assert len(marks) == 3083
    orig = a.times(raw[3758])[2] - a.times(raw[3759])[1]
    prim, _ = v.audit(marks)
    train = [(t, y) for t, y in prim if t.rec[2:6] in v.EARLY and type(y) is int]
    assert len(train) == 309
    print(
        "dA dB continuous_us integer_us issued scored changed keys/forecast/outcome own shared update gain (ms) then n & gain over mean for inventory, order, order+screen"
    )
    for da, db in [
        (0, 0),
        (-34, 0),
        (-35, 0),
        (-36, 0),
        (-40, 0),
        (40, 0),
        (-40, -40),
        (40, 40),
        (-20, 20),
    ]:
        edited = translate(marks, da, db)
        calls = {m.row: m for m in edited}
        ticks = calls[3758].t[2] - calls[3759].t[1]
        issues, _ = v.audit(edited)
        later = [(t, y) for t, y in issues if t.rec[2:6] not in v.EARLY]
        preds = {}
        w = []
        for t, y in later:
            p = e.fit(t, train)
            assert p == v.refit(t, train)
            preds[t.key] = ((p.own, p.base, p.guess(t.s)), y)
            if type(y) is int:
                w.append((t, p, y))
        assert len(preds) == len(later)
        if not (da or db):
            base = preds
        diff = [len(preds.keys() ^ base.keys())] + [
            sum(preds[k][idx] != base[k][idx] for k in preds.keys() & base.keys())
            for idx in (0, 1)
        ]
        z = e.errors(w)
        assert (len(preds), len(z)) == (60, 59)
        vectors, _ = v.alternatives(z, edited)
        controls = []
        for j in (0, 4, 5):
            gains = []
            for flips, flags in vectors:
                if not flags[j]:
                    continue
                dummy = [
                    replace(
                        h,
                        loss=(
                            h.loss[0],
                            h.loss[1],
                            abs(
                                h.truth
                                - v.pred(h, -h.t.s if h.t.key in flips else h.t.s)
                            ),
                        ),
                    )
                    for h in z
                ]
                gains.append(e.saving(dummy))
            controls.extend([len(gains), e.ms(e.saving(z) - F(sum(gains), len(gains)))])
        print(
            da,
            db,
            orig + da - db,
            ticks,
            len(preds),
            len(z),
            *diff,
            e.ms(*e.losses(z)[:3], e.saving(z)),
            *controls,
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
