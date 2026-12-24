"""T-2532. A's pace and B's next sideways speed. See scan-neighbour-plan.md."""
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

S = 10**9
JUMP = 1123*(S//100)
HERE = Path(__file__).with_name("behaviour-labels")
PAIRS = [("061b", "061c", 383384, 1), ("078a", "078b", 122422, 2),
         ("090a", "090b", 144972, 3), ("091a", "091b", 201147, 3),
         ("100a", "100b", 275100, 4)]
GROUP = {b[:3]: g for b, _, _, g in PAIRS}


@dataclass
class Tag:
    name: str
    marks: np.ndarray
    samples: np.ndarray
    on: int
    off: int

    def index(self, start, end):
        """First 10 Hz sample in a covered half-open interval on the click clock."""
        if self.name == "091a":
            if start <= 6432*S+JUMP and end >= 6432*S:
                return None
            if start > 6432*S+JUMP:
                start, end = start-JUMP, end-JUMP
        if self.on <= start and end <= self.off:
            return -(-start//(S//10))
        return None


def load(path, folder):
    wear = (HERE/"deployments.csv").read_bytes().replace(b"\r\n", b"\n")
    if sha256(wear).hexdigest() != "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee":
        raise ValueError("Check wear table")
    limits = {r["tag"]: r for r in csv.DictReader(wear.decode().splitlines())}
    pins = {k: h for h, k in map(str.split, (HERE/"inputs.sha256").read_text().splitlines())}
    names = [x for p in PAIRS for x in p[:2]]
    selected = {('"sw15_'+x+'"').encode(): [] for x in names}
    digest = sha256()
    with path.open("rb") as f:
        for line in f:
            digest.update(line)
            r = line.split()
            if len(r) == 4 and r[2] in selected:
                selected[r[2]].append(round(Decimal(r[1].decode())*S))
    if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Check clall.txt")
    tags = {}
    for x in names:
        tag = "sw15_"+x
        file = folder/(tag+"prh10.mat")
        if sha256(file.read_bytes()).hexdigest() != pins[file.name]:
            raise ValueError("Check "+file.name)
        m = loadmat(file, variable_names=["fs", "p", "Aw", "Mw"], squeeze_me=True)
        z = np.column_stack([m[k] for k in ("p", "Aw", "Mw")]).astype(float)
        if m["fs"] != 10 or z.shape[1] != 7:
            raise ValueError(tag)
        r = limits[tag]
        t = np.sort(selected[('"'+tag+'"').encode()])
        tags[x] = Tag(x, t, z, (int(r["on_whale_s"])+30)*S, (int(r["off_whale_s"])-30)*S)
    return tags


def motion(tag, start):
    i = tag.index(start, start+20*S)
    if i is None or i+200 > len(tag.samples):
        return None
    z = tag.samples[i:i+200].reshape(4, 50, 7).mean(1)
    if not np.isfinite(z).all():
        return None
    up, m = z[:, 1:4], z[:, 4:]
    size = np.linalg.norm(up, axis=1, keepdims=True)
    if size.min() <= 1e-9:
        return None
    up /= size
    north = m-up*(up*m).sum(1, keepdims=True)
    size = np.linalg.norm(north, axis=1, keepdims=True)
    if size.min() <= 1e-9:
        return None
    north /= size
    h = np.arctan2(np.cross(north, up)[:, 0], north[:, 0])
    tilt = np.arcsin(np.clip(up[:, 0], -1, 1))
    arc = np.abs((np.diff(h)+np.pi) % (2*np.pi)-np.pi)*np.cos((tilt[1:]+tilt[:-1])/2)
    y = np.log(.1+np.degrees(arc.sum())/15)
    return float(y), float(z[:, 0].mean()), float(np.degrees(tilt.mean()))


def history(tag, end):
    prev, last = motion(tag, end-40*S), motion(tag, end-20*S)
    if prev and last and min(prev[1], last[1]) >= 200:
        return (prev[0], last[0], last[1]/100, (last[1]-prev[1])/20, last[2]/30)


def pace(tag, end):
    i, j, k = tag.marks.searchsorted([end-40*S, end-20*S, end])
    windows = []
    for x in (tag.marks[i:j], tag.marks[j:k]):
        if len(x) < 12 or x[-1]-x[0] < 15*S:
            return None
        gaps = np.diff(x)
        if gaps.min() < S//4 or gaps.max() > 3*S//2:
            return None
        windows.append(float(np.log(np.median(gaps)/S)))
    return tuple(windows)


def copied(a, b, u, t):
    r, s = a.marks.searchsorted([u-40*S, u])
    i, j = b.marks.searchsorted([t-58*S, t])
    diff = (a.marks[r:s, None]-u-10*S)-(b.marks[i:j]-t)
    d = np.sort(diff[abs(diff) <= 8*S])
    n = (d.searchsorted(d+4000000, side="right") - np.arange(len(d))).max(initial=0)
    return n >= 4 and 5*n >= min(s-r, j-i)

def inputs(a, b, u, t):
    own, other = history(b, t), history(a, u)
    if not own or not other:
        return None, "motion"
    gaps = pace(b, t)
    if not gaps:
        return None, "B pace"
    features = own+tuple(v/.2 for v in gaps)+other
    ratio = pace(a, u)
    if not ratio:
        return features, "A pace"
    if b.index(t-58*S, t) is None:
        return features, "wear"
    if copied(a, b, u, t):
        return features, "copy"
    return features, ratio[0]-ratio[1]


@dataclass
class Row:
    b: str
    t: int
    x: tuple
    cue: float | None
    y: float


def records(tags, shift):
    rows = []
    for left, right, offset, _ in PAIRS:
        for name, partner, delta in ((left, right, -offset), (right, left, offset)):
            a, b = tags[partner], tags[name]
            count = Counter()
            end = b.off+30*S+(JUMP if name == "091a" else 0)
            for t in range(60*S, end+1, 60*S):
                u = t+delta*(S//100)-(10+shift)*S
                x, cue = inputs(a, b, u, t)
                status = cue if isinstance(cue, str) else "update"
                count[status] += 1
                if x is None:
                    continue
                follow = motion(b, t)
                if follow is None:
                    count["missing "+status] += 1
                    continue
                rows.append(Row(name, t//S, x, cue if status == "update" else None, follow[0]))
            print(name, dict(count))
    return rows


def losses(rows):
    # Records are already ordered by day, B, t for stable ties.
    day = np.array([r.b[:3] for r in rows])
    group = np.array([GROUP[d] for d in day])
    x = np.array([r.x for r in rows])
    y = np.array([r.y for r in rows])
    cue = np.array([r.cue for r in rows], dtype=float)
    active = np.isfinite(cue)
    moved = np.zeros(len(rows))
    for b in sorted({r.b for r in rows}):
        pos = [i for i, r in enumerate(rows) if r.b == b and active[i]]
        moved[pos] = np.roll(cue[pos], len(pos)//2)
        print(b, "complete, usable", sum(r.b == b for r in rows), len(pos))
    base, context = np.empty(len(rows)), np.empty(len(rows))
    for i, r in enumerate(rows):
        train = np.flatnonzero(group != group[i])
        if not len(train):
            raise ValueError("No training group")
        square = (x[train]-x[i])**2
        for n, out in ((7, base), (12, context)):
            order = np.argsort(square[:, :n].sum(1), kind="stable")
            out[i] = y[train[order[:40]]].mean()
    step = .2*np.where(active, cue, 0)
    pred = np.column_stack([base, context, context+step, context+.2*moved, context-step])
    return day, group, x, active, cue, pred, (pred-y[:, None])**2

def average(values, mask, day, group):
    daily = {d: values[mask & (day == d)].mean(0) for d in np.unique(day[mask])}
    parts = [np.mean([v for d, v in daily.items() if GROUP[d] == g], axis=0)
             for g in np.unique(group[mask])]
    return np.mean(parts, axis=0)


def run(tags, shift, saved):
    print("A clock", shift)
    rows = records(tags, shift)
    if len({GROUP[r.b[:3]] for r in rows}) < 2:
        return "insufficient"
    day, group, x, active, cue, pred, loss = losses(rows)
    prior = x[:, 1]-x[:, 0]
    still = active & (prior*cue <= 0)

    saved[shift] = {(r.b, r.t): loss[i] for i, r in enumerate(rows) if active[i]}

    def report(label, mask):
        if not mask.any():
            print(label, 0)
            return None
        v = average(loss, mask, day, group)
        print(label, int(mask.sum()), *(round(float(z), 8) for z in v))
        return v

    full = np.ones(len(rows), bool)
    print("same tag product", round(float(average(prior*.2*(x[:, 5]-x[:, 6]), full, day, group)), 8))
    print("sample n B context update rotated opposite")
    for d in GROUP:
        report(d, active & (day == d))
    report("full", full)
    v = report("usable", active)
    q = report("no prior match", still)
    print("changed, better, worse", int((pred[:, 2] != pred[:, 1]).sum()),
          int((loss[:, 2] < loss[:, 1]).sum()), int((loss[:, 2] > loss[:, 1]).sum()))
    if shift == 0 and active.any():
        ix = np.flatnonzero(active)
        gain = loss[ix, 1]-loss[ix, 2]
        for label, i in [("largest cost", ix[gain.argmin()]), ("largest gain", ix[gain.argmax()])]:
            print(label, rows[i].b, rows[i].t, "log ratio, context, update, outcome",
                  *(round(float(z), 5) for z in (cue[i], pred[i, 1], pred[i, 2], rows[i].y)))
    deleted = [report("without "+str(g), active & (group != g)) for g in sorted(set(GROUP.values()))]
    if (active.sum() < 100 or still.sum() < 30 or
            any((active & (group == g)).sum() < 10 for g in set(GROUP.values()))):
        return "insufficient"
    if shift:
        return "pass" if v[2] < v[1] else "fail"
    ok = (v[2] <= .99*min(v[0], v[1]) and v[2] < min(v[3:]) and q[2] < q[1]
          and all(z[2] < z[1] for z in deleted))
    return "pass" if ok else "fail"


def diagnose(saved):
    common = set.intersection(*(set(s) for s in saved.values()))
    print("common", dict(Counter(b[:3] for b, _ in sorted(common))))
    for shift, scores in saved.items():
        day = np.array([b[:3] for b, _ in scores])
        group = np.array([GROUP[d] for d in day])
        err = np.array(list(scores.values()))
        if common:
            result = average(err, np.array([k in common for k in scores]), day, group)
            print("intersection", shift, *(round(float(z), 8) for z in result))
        if shift or not len(scores):
            continue
        gain = err[:, 1]-err[:, 2]
        times = sorted((t+(2751 if b == "100b" else 0), b, i)
                       for i, (b, t) in enumerate(scores) if b.startswith("100"))
        stretches, prev = [], -np.inf
        for t, _, i in times:
            if t-prev >= 480:
                stretches.append([])
            stretches[-1].append(i)
            prev = t
        for n, ix in enumerate(stretches, 1):
            print("stretch", n, len(ix), "wins", int((gain[ix] > 0).sum()),
                  "gain", round(float(gain[ix].mean()), 8))
        for name, cuts in [("stretch", stretches), ("row", [[i] for _, _, i in times])]:
            results = [average(gain, ~np.isin(np.arange(len(scores)), ix), day, group) for ix in cuts]
            if results:
                print("delete", name, *(round(float(z), 8) for z in (min(results), max(results))))


if __name__ == "__main__":
    data = load(*map(Path, sys.argv[1:]))
    saved = {}
    tests = [run(data, shift, saved) for shift in (0, -5, 5)]
    print("0 -5 +5", tests, "verdict",
          "inconclusive" if "insufficient" in tests else "retire" if "fail" in tests else "candidate")
    if len(saved) == 3:
        diagnose(saved)
