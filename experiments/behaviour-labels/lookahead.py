"""How far do the published labels lean on later samples? Cut each record every 10 min, label it again and compare.
python3 lookahead.py S06_FOLDER [PART PARTS]   writes counts per cut to standard output, summary with --sum FILES"""
import sys
import numpy as np
from labels import BEHAVIOUR, PHASE, TAGS, clean, method_a, read, runs

FINISHED = 60       # s back at the surface before a dive counts as finished


def cuts(folder, tag, rng):
    raw, fs = read(folder, tag)
    full, on = method_a(clean(tag, raw, fs)), int(TAGS[tag]["on_whale_s"])
    n = len(full["depth"])
    for t in range(900, n, 600):
        then = method_a(clean(tag, raw, fs, until=on + t))
        assert len(then["depth"]) == t
        if t == 900:            # once per record: scrambling everything after the cut must change nothing
            late, i = {k: v.copy() for k, v in raw.items()}, int(round((on + t) * fs))
            for v in late.values():
                v[i:] = rng.permutation(v[i:], axis=0)
            again = method_a(clean(tag, late, fs, until=on + t))
            assert all(np.array_equal(then[k], again[k]) for k in then), tag
        deep = runs(full["depth"] > 5)
        started = max([a for a, b in deep if a < t <= b + FINISHED], default=t)      # seconds of the dive still under way
        yield t, full, then, started


def main(folder, part=0, parts=1):
    rng = np.random.default_rng(0)
    for tag in list(TAGS)[int(part)::int(parts)]:
        for t, full, then, started in cuts(folder, tag, rng):
            for key, names in (("phase", PHASE), ("behaviour", BEHAVIOUR)):
                f, k = full[key][:t], then[key]
                print(tag, t, key, "now", names[f[-1]], names[k[-1]])
                for lag in (10, 30, 60, 120):
                    print(tag, t, key, f"ago{lag}", names[f[-lag]], names[k[-lag]])
                old = np.arange(t) < min(started, t - FINISHED)
                print(tag, t, key, "finished", int((f[old] != k[old]).sum()), int(old.sum()))


def total(files):
    rows = [line.split() for f in files for line in open(f)]
    print(len({(r[0], r[1]) for r in rows}), "cuts of", len({r[0] for r in rows}), "records")
    for key, names in (("phase", PHASE), ("behaviour", BEHAVIOUR)):
        for when in ("now", "ago10", "ago30", "ago60", "ago120"):
            q = [r for r in rows if r[2] == key and r[3] == when]
            print(f"{key}, {when}: differs from the published label in {np.mean([r[4] != r[5] for r in q]):.3f} |",
                  ", ".join(f"{k} {np.mean([r[4] != r[5] for r in z]):.2f} of {len(z)}" for k in names if (z := [r for r in q if r[4] == k])))
        q = np.array([[int(r[4]), int(r[5])] for r in rows if r[2] == key and r[3] == "finished"])
        print(f"{key}, dives finished {FINISHED} s before: {q[:, 0].sum()} of {q[:, 1].sum()} seconds differ")


if __name__ == "__main__":
    total(sys.argv[2:]) if sys.argv[1] == "--sum" else main(*sys.argv[1:])
