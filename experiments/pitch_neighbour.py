"""T-2536. Test the pitch forecast. Clock and input checks adapted from #2532."""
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
OFFSETS = {a: (b, -d) for a, b, d, _ in PAIRS}
OFFSETS.update({b: (a, d) for a, b, d, _ in PAIRS})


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
    control = [b'"sw19_248a"', b'"sw19_248b"']
    selected.update({name: [] for name in control})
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
        m = loadmat(file, variable_names=["fs", "p", "Aw"], squeeze_me=True)
        z = np.column_stack([m[k] for k in ("p", "Aw")]).astype(float)
        if m["fs"] != 10 or z.shape[1] != 4:
            raise ValueError(tag)
        r = limits[tag]
        t = np.sort(selected[('"'+tag+'"').encode()])
        tags[x] = Tag(x, t, z, (int(r["on_whale_s"])+30)*S, (int(r["off_whale_s"])-30)*S)
    return tags, [np.sort(selected[k]) for k in control]


def motion(tag, start, seconds):
    i = tag.index(start, start+seconds*S)
    if i is None or i+10*seconds > len(tag.samples):
        return None
    z = tag.samples[i:i+10*seconds].reshape(seconds, 10, 4).mean(1)
    length = np.linalg.norm(z[:, 1:], axis=1)
    if not np.isfinite(z).all() or length.min() <= 1e-9:
        return None
    pitch = np.degrees(np.arcsin(np.clip(z[:, 1]/length, -1, 1)))
    return (*pitch, z[:, 0].mean(), z[-8:, 0].mean()-z[:8, 0].mean())


def marks(times, end, seconds):
    i, j = times.searchsorted([end-seconds*S, end])
    return times[i:j]-end


def regular(times):
    if len(times) < 18 or times[-1]-times[0] < 20*S:
        return False
    gaps = np.diff(times)
    return gaps.min() >= S//4 and gaps.max() <= 3*S//2


def copied(a, b):
    diff = a[:, None]-8*S-b
    d = np.sort(diff[abs(diff) <= 8*S])
    n = (d.searchsorted(d+4000000, side="right") - np.arange(len(d))).max(initial=0)
    return n >= 4 and 5*n >= min(len(a), len(b))


def rhythm(times):
    y = np.log(np.diff(times)/S)
    s = (times[1:]+times[:-1])/(2*S)
    angle = np.pi*(s-4)/4
    x = np.column_stack([np.ones(len(y)), s, np.cos(angle), np.sin(angle)])
    coef, _, rank, _ = np.linalg.lstsq(x, y, rcond=1e-10)
    if rank == 4:
        return y.mean(), y.std(), *coef[1:]


def drop(pitch):
    cycles = np.array(pitch).reshape(-1, 8)
    return cycles[:, :4].mean()-cycles[:, 4:].mean()


def collect(tags, shift):
    rows = {}
    for left, right, offset, _ in PAIRS:
        for name, other, delta in ((left, right, -offset), (right, left, offset)):
            a, b = tags[other], tags[name]
            count = Counter()
            end = b.off+30*S+(JUMP if name == "091a" else 0)
            for t in range(40*S, end+1, 40*S):
                u = t+delta*(S//100)-(8+shift)*S
                ma, mb = motion(a, u-24*S, 24), motion(b, t-24*S, 24)
                if not ma or not mb or min(ma[-2], mb[-2]) < 200:
                    count["motion"] += 1
                    continue
                ta, tb = marks(a.marks, u, 24), marks(b.marks, t, 24)
                if not regular(tb):
                    count["B marks"] += 1
                    continue
                if not regular(ta):
                    count["A marks"] += 1
                    continue
                if b.index(t-40*S, t) is None:
                    count["wear"] += 1
                    continue
                if copied(ta, marks(b.marks, t, 40)):
                    count["copy"] += 1
                    continue
                ra, rb = rhythm(ta), rhythm(tb)
                if not ra or not rb:
                    count["rank"] += 1
                    continue
                future = motion(b, t, 8)
                if not future:
                    count["missing"] += 1
                    continue
                count["scored"] += 1
                # First 31 are B's. The last column is A's timed cue.
                x = mb + rb + ma + ra[:4]
                assert len(x) == 61
                rows[name, t//S] = (x, drop(future[:8]), drop(ma[:24]))
            assert sum(count.values()) == end//(40*S)
            print(shift, "B", name, sum(count.values()), dict(count))
    return rows


def fit(x, y, train):
    a, b = x[train], y[train]
    mean, sd = a.mean(0), a.std(0)
    sd[sd <= 1e-10] = 1
    z = (a-mean)/sd
    beta = np.linalg.solve(z.T@z + .1*len(b)*np.eye(len(sd)), z.T@(b-b.mean()))
    return b.mean()+((x[~train]-mean)/sd)@beta, beta[-1]/sd[-1]


def score(rows, groups, show=False):
    keys = sorted(k for k in rows if GROUP[k[0][:3]] in groups)
    x, y, own = map(np.array, zip(*(rows[k] for k in keys)))
    tags = np.array([name for name, _ in keys])
    group = np.array([GROUP[s[:3]] for s in tags])
    loss = np.empty((len(keys), 5))
    cue = x[:, -1]
    slopes, checks = [], []
    for g in sorted(groups):
        test = group == g
        assert test.any() and (~test).any()
        for j, width in enumerate((31, 60, 61)):
            pred, slope = fit(x[:, :width], y, ~test)
            loss[test, j] = (pred-y[test])**2
        slopes.append(slope)
        checks.append(np.corrcoef(cue[test], own[test])[0, 1])
        sign = pred-2*slope*cue[test]
        loss[test, 3] = (sign-y[test])**2
        # A test-only change in a raw cue changes the fixed fit linearly.
        for tag in sorted(set(tags[test])):
            sub = tags == tag
            d = cue[sub]
            resid = pred[tags[test] == tag]-y[sub]
            loss[sub, 4] = np.mean([(resid+slope*(np.roll(d, k)-d))**2
                                    for k in range(1, len(d)) or [0]], axis=0)
        if show:
            print(g, "n slope self", test.sum(), round(slope, 6), round(checks[-1], 5),
                  "loss", loss[test].mean(0).round(6))
    assert np.isfinite(loss).all()
    if show:
        for date in GROUP:
            pick = [s.startswith(date) for s in tags]
            print(date, sum(pick), loss[pick].mean(0).round(6) if any(pick) else "-")
        j = np.argmax(loss[:, 2]-loss[:, 1])
        print("worst", keys[j], "observed", round(y[j], 5), "errors squared", loss[j].round(6))
    return dict(zip(keys, loss)), sum(s > 0 for s in slopes), sum(c > 0 for c in checks)


def summary(loss, groups):
    avg, sizes = [], []
    for g in sorted(groups):
        v = [r for (name, t), r in loss.items() if GROUP[name[:3]] == g]
        sizes.append(len(v))
        avg.append(np.mean(v, 0) if v else np.full(5, np.nan))
    a = np.array(avg)
    print(sizes, "loss", a.mean(0).round(6))
    return a.mean(0), min(sizes), sum(a[:, 2] < a[:, 1])


def late_check(tags, rows, original, groups):
    # Same training rows. Only the test cosine is replaced.
    keys = sorted(rows)
    x, y, _ = map(np.array, zip(*(rows[k] for k in keys)))
    matched = {}
    for g in sorted(groups):
        test = np.array([GROUP[b[:3]] == g for b, t in keys])
        p, slope = fit(x, y, ~test)
        for j, k in enumerate(np.flatnonzero(test)):
            name, sec = keys[k]
            partner, delta = OFFSETS[name]
            a, b = tags[partner], tags[name]
            end = (sec+48)*S
            u = end+delta*(S//100)-8*S
            ma = motion(a, u-24*S, 24)
            if not ma or ma[-2] < 200 or b.index(end-40*S, end) is None:
                continue
            ta = marks(a.marks, u, 24)
            if not regular(ta) or copied(ta, marks(b.marks, end, 40)):
                continue
            r = rhythm(ta)
            if not r:
                continue
            assert np.isclose((p[j]-y[k])**2, original[keys[k]][2])
            late = p[j]+slope*(r[3]-x[k, -1])
            matched[keys[k]] = [*original[keys[k]][:3], (late-y[k])**2]
    print("B context early late")
    removed, wins = set(), 0
    for g in sorted(groups):
        part = {k: v for k, v in matched.items() if GROUP[k[0][:3]] == g}
        if len(part) < 2:
            print("late check inconclusive", g, len(part))
            return
        avg = np.mean(list(part.values()), 0)
        best = min(part, key=lambda k: (part[k][2]-part[k][3], k))
        removed.add(best)
        wins += avg[2] < avg[3]
        print("late", g, len(part), avg.round(6), "omit", best)
    full, _, _ = summary(matched, groups)
    fewer, _, _ = summary({k: v for k, v in matched.items() if k not in removed}, groups)
    print("early advantage", full[2] < min(full[1], full[3]) and wins >= 3 and fewer[2] < fewer[3])


def same_wearer(control):
    for offset in (6586*S, 6587001400000):
        for b in (0, 1):
            a = 1-b
            counts = Counter()
            matched = []
            for T in range(40, 22027, 40):
                if T-160 < 7633 or T+120 > 22026:
                    continue
                t, u = T*S-b*offset, (T-8)*S-a*offset
                if not regular(marks(control[b], t, 24)):
                    counts["B irregular"] += 1
                    continue
                past = marks(control[b], t, 40)
                windows = [marks(control[a], u+d*S, 24) for d in (0, -120, 120)]
                if not regular(windows[0]):
                    counts["A irregular"] += 1
                    continue
                counts["eligible"] += 1
                counts["rejected"] += int(copied(windows[0], past))
                if all(map(regular, windows)):
                    matched.append(((16434+T)//3600, [copied(w, past) for w in windows]))
            print("248", offset/S, "B", "ab"[b], dict(counts), "matched", len(matched))
            if len(matched) < 20:
                print("inconclusive")
            if not matched:
                continue
            n = np.sum([r for _, r in matched], axis=0)
            print("reject at 0 -120 +120", n)
            if len(matched) >= 20:
                print("pass", n[0] >= .95*len(matched) and max(n[1:]) <= .05*len(matched))
            for h in sorted({h for h, r in matched}):
                other = [r for hour, r in matched if hour != h]
                if other:
                    print("without", h, len(other), np.mean(other, 0).round(4))


def local_match(a, b):
    for i in range(5, len(a)):
        for j in range(5, len(b)):
            if abs(a[i]-8*S-b[j]) <= 3*S:
                d = a[i-5:i+1]-8*S-b[j-5:j+1]
                if np.max(abs(d-np.median(d))) <= 3000000:
                    return True
    return False


def survivors(tags, rows):
    # Per date: original hits, hits in B's predictors, common n, actual, previous, next.
    counts = {d: np.zeros(6, int) for d in GROUP}
    for name in sorted(OFFSETS):
        partner, delta = OFFSETS[name]
        times = sorted(t*S for tag, t in rows if tag == name)
        aa = [marks(tags[partner].marks, t+delta*(S//100)-8*S, 24) for t in times]
        for j, t in enumerate(times):
            b = marks(tags[name].marks, t, 40)
            assert not copied(aa[j], b)
            c = counts[name[:3]]
            hit = local_match(aa[j], b)
            if hit:
                c[0] += 1
                c[1] += local_match(aa[j], b[b >= -24*S])
                print("local match", name, t//S)
            prev, nxt = aa[j-1], aa[(j+1) % len(aa)]
            if not copied(prev, b) and not copied(nxt, b):
                c[2:] += [1, hit, local_match(prev, b), local_match(nxt, b)]
    for date, c in counts.items():
        print("survivors", date, c)
    print("local matches", len(rows), sum(counts.values()))


def run(tags, control):
    groups = set(GROUP.values())
    print("Loss order B context timed reverse rotate")
    results = {}
    supported = robust = True
    for shift in (0, -1, 1):
        rows = collect(tags, shift)
        have = {GROUP[k[0][:3]] for k in rows}
        if have != groups:
            print("inconclusive, missing group", shift, groups-have)
            return
        results[shift], slopes, checks = score(rows, groups, True)
        print("shift", shift, "positive slope and self counts", slopes, checks)
        (b, ctx, full, rev, rot), size, wins = summary(results[shift], groups)
        supported &= size >= 20
        robust &= full < ctx
        if shift == 0:
            nominal = rows
            primary = (slopes >= 3 and checks >= 3 and wins >= 3 and
                       full <= .99*min(b, ctx) and full < min(rev, rot))
    common = set.intersection(*(set(r) for r in results.values()))
    for shift, loss in results.items():
        print("common", shift)
        v, _, _ = summary({k: r for k, r in loss.items() if k in common}, groups)
        robust &= v[2] < v[1]
    for g in sorted(groups):
        print("omit", g)
        loss, _, _ = score(nominal, groups-{g})
        v, _, _ = summary(loss, groups-{g})
        robust &= v[2] < v[1]
    print("support", bool(supported), "primary", bool(primary), "robust", bool(robust))
    print("inconclusive" if not supported else "held here" if primary and robust else "failed")
    late_check(tags, nominal, results[0], groups)
    same_wearer(control)
    survivors(tags, nominal)


if __name__ == "__main__":
    run(*load(Path(sys.argv[1]), Path(sys.argv[2])))
