"""Verify decision-by-decision and recount with explicit rational weights."""

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate as g
import twin as t
import verify as v


def recount(data):
    out = [Fraction(0)] * 10
    files = [k for k, rows in data.items() if rows]
    dates = {d for _, d in files}
    for key in files:
        rows = data[key]
        weight = Fraction(
            1, len(rows) * sum(k[1] == key[1] for k in files) * len(dates)
        )
        for x in rows:
            indices = [0, 1, 2, 3, 4, 5, 0, 3, 4, 5]
            if not x.close:
                indices[-4:] = [1] * 4
            scores = [x.scores[i] for i in indices]
            assert tuple(scores) == g.extend(x).scores
            for i, s in enumerate(scores):
                out[i] += weight * Fraction(float(s))
    return np.array(out, float)


def main(directory):
    d = {}
    for item in t.sources((6, 7)):
        key = item[:2]
        assert key not in d
        d[key] = v.check(item, directory)
        print(*key, len(d[key]), "verified")
    assert len(d) == 10
    for label, keep in [
        ("all", lambda x: True),
        ("inside", lambda x: x.close),
        ("outside", lambda x: not x.close),
    ]:
        data = {k: [x for x in rows if keep(x)] for k, rows in d.items()}
        for name, part in [(label, data), *g.views(data)]:
            if not any(part.values()):
                print(name, "NA")
                continue
            s = recount(part)
            ext = {k: [g.extend(x) for x in rows] for k, rows in part.items()}
            np.testing.assert_allclose(t.summarize(ext), s, atol=1e-12, rtol=0)
            print(
                name,
                "S L H",
                *(f"{100 * s[i]:.5f}" for i in [0, 1, 6]),
                "H-L H-S pp",
                *(f"{100 * (s[6] - s[i]):.5f}" for i in [1, 0]),
            )
    print("all peak links, decisions, clip, gate and weighted contrasts agree")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
