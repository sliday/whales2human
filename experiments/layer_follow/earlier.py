"""Post-score transfer to previously studied Norwegian excursions. No retuning."""

import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import follow as f
import layer_pass

OLD = (("199a", "199b"), ("182a", "182b"), ("186a", "186b"))


def best(rows):
    if not rows:
        return None
    knots = [(r.y - r.h) / (r.q - r.h) for r in rows]

    def error(w):
        # Encode the forecast in the persistence column to reuse the specified weights.
        return f.mean_errors([r._replace(h=r.h + w * (r.q - r.h)) for r in rows])[0]

    return min((error(w), w) for w in [0, 1, *[k for k in knots if 0 <= k <= 1]])


def archive(root):
    data = {}
    for later, _, tracks in layer_pass.records(root):
        if not later:
            for key, a in tracks.items():
                data[key] = f.Track(*a)
    return data


def oracle(name, rows):
    v = best(rows)
    if v:
        print(
            name,
            "oracle n, min MAE, w, fixed C",
            len(rows),
            *(f"{x:.6f}" for x in (*v, f.mean_errors(rows)[1])),
        )
    else:
        print(name, "no scores")


def main(root):
    old = archive(root)
    recent = f.read(root / "S160W/Supplementary_data.Rdata")
    with redirect_stdout(StringIO()):
        newer = [
            r for r in f.panel(recent, 0) if r.triggered and not isinstance(r.y, str)
        ]
    oracle("241", [r for r in newer if r.group == "241"])
    oracle("2019", newer)
    print("Earlier only. Trigger and score columns as in expected.txt")
    panels = []
    for shift in [0, -20, 20]:
        print("clock shift seconds", shift)
        tab = f.panel(old, shift, OLD)
        on = [r for r in tab if r.triggered and not isinstance(r.y, str)]
        bg = [r for r in tab if not r.triggered and not isinstance(r.y, str)]
        print(
            "issued distinct-Q",
            sum(r.triggered for r in tab),
            sum(r.triggered and r.first for r in tab),
            "background shifts/total",
            sum(abs(r.y - r.h) >= 200 for r in bg),
            len(bg),
        )
        for x, y in OLD:
            for tag in (x, y):
                f.show(tag, [r for r in on if r.receiver == tag])
            f.show(x[:3], [r for r in on if r.group == x[:3]])
        f.show("earlier", on)
        if shift:
            print("retained", len({r.key for r in on} & {r.key for r in panels[0]}))
        panels.append(on)
    f.assess(panels[0], panels[1:], False, OLD)
    oracle("earlier", panels[0])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
