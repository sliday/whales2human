"""Paired tag spectra. See two-tag-shape-plan.md. Run with assertions."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from vowel_move import HASH, TIMES, Coda, flags, same

PAIRS = {"119a": ("119b", -1870.161), "078a": ("078c", -2466.838),
         "090a": ("090b", -1449.715), "091a": ("091b", -2000.202)}
SPEC = "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def load(root):
    tags, rec, wear = defaultdict(list), {}, {}
    roles = root / "S19A.csv"
    spectra = root / "clickspec.csv"
    bounds = HERE / "behaviour-labels/deployments.csv"
    for path, digest in [(roles, HASH[TIMES]), (spectra, SPEC), (bounds, WEAR)]:
        data = path.read_bytes()
        if path == bounds:
            data = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Check version of {path.name}")

    days = {a[:3] for a in PAIRS}
    with bounds.open(newline="") as f:
        for r in csv.DictReader(f):
            wear[r["tag"][-4:]] = int(r["on_whale_s"])+30, int(r["off_whale_s"])-30
    with roles.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            c = Coda(i, r)
            if c.tag[:3] in days:
                tags[c.tag].append(c)
                rec[c] = r["REC"]
    for calls in tags.values():
        calls.sort(key=lambda c: (c.start, c.row))
    assert len({c.num for c in rec}) == len(rec)

    clicks = defaultdict(list)
    with spectra.open(newline="") as f:
        rows = csv.reader(f)
        hz = np.array(next(rows)[2:], float)
        edges = 1500 * 2**(np.arange(7)/2)
        bins = [(hz >= lo) & (hz < hi) for lo, hi in pairwise(edges)]
        for num, i, *powers in rows:
            assert int(i) == len(clicks[num])+1
            p = np.array(powers, float)
            band = np.array([p[mask].mean() for mask in bins])
            assert np.all(band > 0) and np.isfinite(band).all()
            db = 10 * np.log10(band)
            clicks[num].append(db-db.mean())
    shape = {}
    for c in rec:
        lo, hi = wear[c.tag]
        if (c.valid and 3 <= c.n == len(clicks[c.num]) and lo <= c.start and c.end <= hi):
            x = np.median(clicks[c.num][:3], axis=0)
            shape[c] = x-x.mean()
    return tags, rec, wear, shape


def attempts(tags, rec, wear, shape, a, b, offset, delayed):
    claims = {k: [c for c in tags[k] if c.claimed] for k in (a, b)}
    counts = Counter()
    pending = []
    for cue in claims[a]:
        counts["claims"] += 1
        if cue not in shape:
            counts["unusable"] += 1
            continue
        window = [c for c in tags[b] if abs(c.start-cue.start-offset) <= .5]
        close = cue.start+offset+.5
        available = max([cue.end+offset, close] + [c.end for c in window])+.05
        links = [c for c in window if same(c, cue)]
        if (len(links) != 1 or links[0].focal_field != "0.0"
                or int(links[0].whale) < 2 or min(links[0].gaps) <= 0):
            counts["copy"] += 1
            continue
        copy = links[0]
        t = available if delayed else max(copy.end, cue.end+offset)+.05
        if not (wear[b][0] <= copy.start and t+10 <= wear[b][1] and t-offset <= wear[a][1]):
            counts["wear"] += 1
            continue
        if any(c is not q and c.end >= q.start and c.start <= stop
               for q, stop in [(cue, t-offset), (copy, t)] for c in claims[q.tag]):
            counts["overlap"] += 1
            continue
        past = [[c for c in claims[q.tag] if 0 < q.start-c.start <= 30
                 and rec[c] == rec[q]][-3:] for q in (cue, copy)]
        if not all(past) or any(c not in shape for h in past for c in h):
            counts["history"] += 1
            continue
        pending.append((t, cue.row, cue, copy, *past))
    used = set()
    for t, _, cue, copy, x, y in sorted(pending):
        if y[-1] in used:
            counts["repeat"] += 1
            continue
        used.add(y[-1])
        counts["attempts"] += 1
        yield cue, copy, x, y, t
    assert counts["claims"] == sum(counts.values())-counts["claims"]
    print(a, "to", b, dict(counts))

def run(data, delayed):
    tags, rec, _, shape = data
    bad = flags(tags, {tag: tag[:3] for tag in tags})
    losses, misses, targets = [], Counter(), set()
    for first, (second, lag) in PAIRS.items():
        for a, b, offset in [(first, second, lag), (second, first, -lag)]:
            trials = list(attempts(*data, a, b, offset, delayed))
            scored = []
            for cue, copy, x, y, t in trials:
                mean_a, mean_b = (np.mean([shape[c] for c in h], axis=0) for h in (x, y))
                last, q = shape[y[-1]], shape[x[-1]]
                own = .8*last + .2*mean_b
                context = own + .1*(mean_a-mean_b)
                change = .1*(shape[cue]-q)
                old = .1*(q-shape[x[-2]]) if len(x) > 1 else 0
                pred = [last, own, context, context+change, context-change, context+old]

                after = [c for c in tags[b] if c.claimed and c.start > t]
                loc = [cue.row, copy.row, x[-1].row, y[-1].row]
                if not after:
                    reason = "missing"
                elif not .2 <= after[0].start-t <= 10:
                    reason = "timing"
                elif len(after) > 1 and after[1].start == after[0].start:
                    reason = "tie"
                elif rec[after[0]] != rec[copy] or after[0] not in shape:
                    reason = "segment/quality"
                else:
                    dest = after[0]
                    targets.add(dest)
                    rhythm = bool(cue.ctype and cue.ctype == x[-1].ctype == y[-1].ctype)
                    clean = all((c.tag, c.row) not in bad for c in [cue, *x, *y, dest])
                    scored.append((loc+[dest.row], pred, change, shape[dest], rhythm, clean))
                    continue
                misses[reason] += 1
                print("miss", *loc, after[0].row if after else "-", reason)

            # Across all nonzero rotations, each other change is used once.
            for i, (loc, pred, change, target, rhythm, clean) in enumerate(scored):
                err = np.mean((np.array(pred)-target)**2, axis=1)
                decoys = [r[2] for j, r in enumerate(scored) if i != j] or [change]
                shifted = np.mean((pred[2]+np.array(decoys)-target)**2)
                values = np.append(err, shifted)
                print("score", a, b, *loc, int(rhythm), int(clean), *np.round(values, 6))
                losses.append((a[:3], a, rhythm, clean, values))
    print("scored", len(losses), "targets", len(targets), "misses", dict(misses))
    return losses


def report(rows):
    def average(subset):
        dates = defaultdict(list)
        for day, *_, loss in subset:
            dates[day].append(loss)
        return np.mean([np.mean(v, axis=0) for v in dates.values()], axis=0)

    print("repeat own context cue opposite older rotations")
    for day in (a[:3] for a in PAIRS):
        group = [r for r in rows if r[0] == day]
        print(day, len(group), dict(Counter(r[1] for r in group)),
              np.round(average(group), 6) if group else "-")
    for label, subset in [("all", rows), ("rhythm", [r for r in rows if r[2]]),
                          ("credit", [r for r in rows if r[3]])]:
        print(label, len(subset), np.round(average(subset), 6) if subset else "-")
    for k, level in enumerate(("date", "direction")):
        for key in sorted({r[k] for r in rows}):
            other = [r for r in rows if r[k] != key]
            if other:
                m = average(other)
                print("omit", level, key, "context minus cue", round(m[2]-m[3], 6))


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    for delayed in (False, True):
        print("delayed" if delayed else "original")
        report(run(data, delayed))
