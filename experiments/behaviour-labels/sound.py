"""The finished labels against sound: 13 predictions, written before any sound time was joined to a label. Totals only.

    python3 sound.py S06_FOLDER clall.txt CODAS.csv BUZZ_RELEASE CLIP_FOLDER

S06 v2 tag files, S429C click list, S19A coda table, the S590Z release (its top folder) and the S07 clips.
Prints medians over tags, shares and counts. No row, time or depth of a single click or coda is printed."""
import argparse, collections, csv, hashlib, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from scipy.stats import binomtest, spearmanr
import labels as L
import second

SHA = {"clicks": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
       "codas": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       "manifest": "d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d"}
SHIFTS = [s * 60 for k in range(5, 21) for s in (-k, k)]
SURFACE, SHALLOW, DESCENT, BOTTOM, ASCENT = range(5)
LIST = {"sw16_134a": "sw16_134ad"}      # the list named 134a follows another depth record; 134ad is this wearer
SKIP = ("sw15_091a", 6432, 11.23)       # the sensors of 091a skip these seconds, the click list counts them (#429)
found = collections.defaultdict(dict)
MET = L.encounters()


def pinned(path, want):
    path = pathlib.Path(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != want:
        raise ValueError(f"{path.name}: not the file used here")
    return path


def move(x, m, s):
    """Sound x moved by s against labels m, only the seconds where both exist."""
    return (x, m) if s == 0 else (x[:-s], m[s:]) if s > 0 else (x[-s:], m[:s])


def score(name, tag, f):
    """f(shift) against the mean of its shifted values."""
    real = f(0)
    shifted = np.array([f(s) for s in SHIFTS], float)
    if real is not None and np.isfinite(real) and np.isfinite(shifted).any():
        found[name][tag] = real, np.nanmean(shifted)


def share(x, mask):
    def f(s):
        a, m = move(x, mask, s)
        return a[m].mean() if m.any() else np.nan
    return f


def clicking(c, n):
    """Seconds between two listed clicks at most 3 s apart."""
    o = np.zeros(n, bool)
    for a, b in zip(c[:-1], c[1:]):
        if b - a <= 3 and b >= 0:
            o[max(int(np.floor(a)), 0):int(np.floor(b)) + 1] = True
    return o


def trains(c):
    cut = np.r_[0, np.flatnonzero(np.diff(c) > 3) + 1, len(c)]
    return [(c[i], c[j - 1]) for i, j in zip(cut[:-1], cut[1:]) if j - i >= 10]


def same_depth(x, rest, P, ph):
    """Clicking in rest minus other time outside deep dives, in 5 m bins of depth."""
    def f(s):
        a = move(x, rest, s)[0]
        r, p, h = (move(x, v, s)[1] for v in (rest, P, ph))
        total = weight = 0
        for k in range(40):
            w = (p >= 5 * k) & (p < 5 * k + 5) & (h < DESCENT)
            u, v = w & r, w & ~r
            if u.any() and v.sum() >= 10:
                total += u.sum() * (a[u].mean() - a[v].mean())
                weight += u.sum()
        return total / weight if weight >= 60 else np.nan
    return f


def in_dives(tr, dives, ph, P, what):
    """Median over dives: does the first run start in `descent`, how deep, how far is the last click from the start of `ascent`."""
    def f(s):
        o = []
        for i, j in dives:
            w = [(max(a + s, i), min(b + s, j - 1)) for a, b in tr if b + s > i and a + s < j - 1]
            if i == 0 or not w:
                continue
            first, last, up = int(w[0][0]), int(w[-1][1]), np.flatnonzero(ph[i:j] == ASCENT)
            if what == "end":
                o += [abs(last - i - up[0])] if len(up) and j < len(ph) else []
            else:
                o.append(ph[first] == DESCENT if what == "in" else P[first])
        return np.nan if not o else np.mean(o) if what == "in" else np.median(o)
    return f


def rate(y, mask):
    """Codas per hour inside over outside, log2."""
    def f(s):
        a, m = move(y, mask, s)
        if m.sum() < 60:
            return np.nan
        u, v = a[m].sum() / m.sum(), a[~m].sum() / max((~m).sum(), 1)
        return np.log2((u * 3600 + .5) / (v * 3600 + .5))
    return f


def tags(folder, click_file, coda_file):
    clicks, codas, bouts = (collections.defaultdict(list) for _ in range(3))
    names = {LIST.get(t, t) for t in L.TAGS}
    with open(pinned(click_file, SHA["clicks"])) as f:
        for line in f:
            _, t, name, _ = line.split() if line.count(" ") == 3 else (0, 0, "", 0)
            if name.strip('"') in names:
                clicks[name.strip('"')].append(float(t))
    for r in csv.DictReader(open(pinned(coda_file, SHA["codas"]))):
        codas[r["Tag"][2:]].append((float(r["TsTo"]), r["Focal"]))
    for r in csv.DictReader(open(L.HERE / "bouts.csv")):
        bouts[r["tag"]].append(r)
    count, silent, dives_all, early, late, resting = collections.Counter(), 0, 0, 0, {}, []
    for tag, where in L.TAGS.items():
        on, off = int(where["on_whale_s"]), int(where["off_whale_s"])
        d = L.clean(tag, *L.read(folder, tag))
        P, n = L.persec(d["p"], d), off - on
        P = np.r_[P, np.full(max(n - len(P), 0), P[-1])][:n]
        ph, pb, rest = np.zeros(n, int), np.zeros(n, int), np.zeros(n, bool)
        for r in bouts[tag]:
            i, j = int(r["start_s"]) - on, int(r["end_s"]) - on
            ph[i:j], pb[i:j], rest[i:j] = L.PHASE.index(r["phase"]), L.PHASE.index(r["phase_b"]), r["behaviour"] == "drift_rest"
        level = np.zeros(n, bool)
        for r in bouts[tag]:
            level[int(r["start_s"]) - on:int(r["end_s"]) - on] = r["behaviour"] == "level_at_surface"
        c = np.unique(clicks[LIST.get(tag, tag)])
        if len(c):
            if tag == SKIP[0]:
                c = np.where(c > SKIP[1], c - SKIP[2], c)
            c = c - on
            early += int((c < 0).sum())
            deep = [(i, j) for i, j in L.runs(P > 5) if P[i:j].max() >= 200]
            good = [(i, j) for i, j in deep if ((c >= i) & (c < j)).sum() >= 100]
            dives_all, silent = dives_all + len(deep), silent + len(deep) - len(good)
            e = good[-1][1]             # a list may end early: score up to the last deep dive that has clicks
            x, tr = clicking(c, n)[:e], trains(c)
            for name, m in (("P1 clicking in surface", ph == SURFACE), ("P2 clicking in drift_rest", rest),
                            ("-- clicking in level_at_surface", level), ("-- clicking in shallow", ph == SHALLOW),
                            ("-- clicking in descent", ph == DESCENT), ("-- clicking in bottom", ph == BOTTOM), ("-- clicking in ascent", ph == ASCENT)):
                if m[:e].sum() >= 60:
                    score(name, tag, share(x, m[:e]))
            if rest[:e].sum() >= 60:
                score("P2b rest minus same depth", tag, same_depth(x, rest[:e], P[:e], ph[:e]))
            if (ph[:e] == ASCENT).sum() >= 60:
                up, down = share(x, ph[:e] == ASCENT), share(x, ph[:e] == BOTTOM)
                score("P4a ascent minus bottom", tag, lambda s: up(s) - down(s))
            for name, h, what in (("P3a first run in descent", ph, "in"), ("P3b depth of first run, m", ph, "depth"),
                                  ("P4b last click to ascent, s", ph, "end"), ("-- the same with phase_b, s", pb, "end")):
                score(name, tag, in_dives(tr, good, h, P, what))
        listed = codas[tag.split("_")[1]]
        early += sum(t < on for t, _ in listed)
        gone = [who for t, who in listed if t >= off]
        if gone:
            late[tag] = len(gone), sum(w == "1.0" for w in gone)
        own = [int(t) - on for t, who in listed if on <= t < off and who == "1.0"]
        other = [int(t) - on for t, who in listed if on <= t < off and who == "0.0"]
        if rest.any():
            resting.append((rest[own].sum(), rest[other].sum()))
        if len(own) < 5:
            continue
        y = np.bincount(own, minlength=n).astype(float)
        for name, m in (("P6a codas at surface", ph == SURFACE), ("P6b codas in descent < 150 m", (ph == DESCENT) & (P < 150)), ("P6c codas in bottom", ph == BOTTOM)):
            score(name, tag, rate(y, m))
            count[name, "inside"] += int(y[m].sum())
            count[name, "expected"] += m.mean() * len(own)
        count["codas in drift_rest", "expected"] += rest.mean() * len(own)
    for name in ("P6a codas at surface", "P6b codas in descent < 150 m", "P6c codas in bottom"):
        print(f"{name}: {count[name, 'inside']} listed, {count[name, 'expected']:.0f} expected by time")
    own, other = np.sum(resting, 0)
    print(f"codas in drift_rest, {len(resting)} tags: wearer {own} listed, {count['codas in drift_rest', 'expected']:.0f} expected by time (tags with 5 or more), others {other}")
    print(f"deep dives {dives_all}, with fewer than 100 listed clicks {silent}")
    print(f"P8 clicks and codas listed before attachment: {early}. Codas after release (all, wearer): {late}")


RULE = {"P1": (-1, lambda v: v < .05), "P2": (-1, lambda v: v < .05), "P2b": (-1, lambda v: v < 0), "P3a": (1, lambda v: v > .9),
        "P3b": (0, lambda v: 20 <= v <= 200), "P4a": (-1, lambda v: v < 0), "P4b": (-1, lambda v: v < 180),
        "P6a": (1, lambda v: v > 0), "P6b": (1, lambda v: v > 0), "P6c": (-1, lambda v: v < 0)}


def table():
    print("\nmedian tag, chance = sound moved by 5 to 20 min, tags and dates on the predicted side, sign test over dates, then over encounters (codas: log2 of the rate ratio)")
    for name in sorted(found, key=lambda k: (k[0] == "-", k)):
        x, z = np.array(list(found[name].values())).T
        side, met = RULE.get(name.split()[0], (0, None))
        days = collections.defaultdict(list)
        for t, a, b in zip(found[name], x, z):
            days[L.date(t)].append(a - b)
        line = f"{name:32s} tags {len(x):2d} median {np.median(x):7.2f} chance {np.median(z):7.2f}"
        if side:
            day = side * np.array([np.mean(v) for v in days.values()])
            tags_ok, up, n = int((side * (x - z) > 0).sum()), int((day > 0).sum()), int((day != 0).sum())
            p = binomtest(up, n).pvalue
            verdict = "FAIL" if not met(np.median(x)) or tags_ok < .6 * len(x) else "PASS" if tags_ok >= .8 * len(x) and p < .05 and len(days) >= 6 else "UNCLEAR"
            line += f" side {tags_ok}/{len(x)} dates {up}/{n} p {p:.4f} {verdict}"
            met_on = collections.defaultdict(list)      # added after the check: neighbouring dates are one encounter
            for t, a, b in zip(found[name], x, z):
                met_on[MET[L.date(t)]].append(side * (a - b))
            v = [np.mean(q) for q in met_on.values()]
            up, n = sum(q > 0 for q in v), sum(q != 0 for q in v)
            line += f" | encounters {up}/{n} p {binomtest(up, n).pvalue:.4f}"
        elif met:
            line += " limit " + ("met" if met(np.median(x)) else "NOT met")
        print(line)


def buzzes(root):
    """P5 on the authors' anonymous dive paths. Their tag names are withheld on purpose and are not matched here."""
    base = pathlib.Path(root) / "data"
    want = {}
    for r in csv.reader(open(pinned(base / "manifest.csv", SHA["manifest"]))):
        want.update({c.removeprefix("data/"): h for c in r for h in r if len(h) == 64 and "/" in c})
    read = lambda name: pinned(base / name, want[name])
    at, sums = collections.defaultdict(list), {k: collections.defaultdict(lambda: np.zeros(5)) for k in ("depth only (method B)", "path slope for pitch (method A)")}
    for r in csv.DictReader(open(read("dswp/buzz_events.csv"))):
        at[r["trajectory_id"]].append(int(float(r["buzz_start_s"])))
    for r in csv.DictReader(open(read("dswp/trajectory_index.csv"))):
        if not at[r["trajectory_id"]]:
            continue
        with np.load(read("dswp/" + r["file"]), allow_pickle=False) as f:
            x = f["xyz_m"]
        fs = int(float(r["sampling_rate_hz"]))
        n = len(x) // fs
        x = x[:n * fs].reshape(n, fs, 3).mean(1)
        v = np.gradient(x, axis=0)
        slope = -np.arctan2(v[:, 2], np.hypot(v[:, 0], v[:, 1]))
        k = np.clip(at[r["trajectory_id"]], 0, n - 1)
        for ph, o in zip((second.phases(x[:, 2]), L.phases(np.r_[0, x[:, 2], 0], np.r_[0, slope, 0])[1:-1]), sums.values()):
            moved = np.mean([(ph[(k + s) % n] == BOTTOM).sum() for s in SHIFTS])
            o[r["deployment_id"]] += len(k), (ph[k] == BOTTOM).sum(), (ph[k] == DESCENT).sum(), (ph[k] == ASCENT).sum(), moved
    for name, o in sums.items():
        A = np.array(list(o.values()))
        b, c = A[:, 1] / A[:, 0], A[:, 4] / A[:, 0]
        s = A.sum(0)
        print(f"P5 buzz starts, {name}: {s[0]:.0f} in {len(A)} deployments, median in bottom {np.median(b):.3f}, chance {np.median(c):.3f}, "
              f"higher in {(b > c).sum()}, all: bottom {s[1] / s[0]:.2f} descent {s[2] / s[0]:.2f} ascent {s[3] / s[0]:.2f}, limit .90 {'met' if np.median(b) > .9 else 'NOT met'}")


def noise(folder, clips):
    """P7, described only: the quiet part of the S07 clips that sit on the clock of 061b (recipient/wham.csv)."""
    tag = "sw15_061b"
    d = L.clean(tag, *L.read(folder, tag))
    P, (st, _) = L.persec(d["p"], d), L.strokes(d)
    n = len(P)
    stroke = L.mean(np.bincount(st.astype(int), minlength=n)[:n].astype(float), 30) * 30
    speed = np.abs(L.mean(np.gradient(L.mean(P, 5)), 10))
    level = collections.defaultdict(list)
    for name, r in {r["file"]: r for r in csv.DictReader(open(L.HERE.parent / "recipient" / "wham.csv")) if r["tag"] == "061b"}.items():
        fs, x = wavfile.read(pathlib.Path(clips) / name)
        y = sosfilt(butter(4, (100, 500), "band", fs=fs, output="sos"), x.astype(float) if x.ndim == 1 else x[:, 0].astype(float))[int(.05 * fs):]
        w = int(.01 * fs)
        power = (y[:len(y) // w * w].reshape(-1, w) ** 2).mean(1)
        level[int((float(r["start_s"]) + float(r["end_s"])) / 2)].append(10 * np.log10(np.percentile(power, 20) + 1e-9))
    t = np.array(sorted(level))
    N = np.array([np.mean(level[k]) for k in t])
    for name, v in (("strokes in 30 s", stroke), ("vertical speed", speed)):
        rho = spearmanr(N, v[t])[0]
        far = []
        for s in [m * 60 * g for m in range(5, 21) for g in (-1, 1)]:
            ok = (t + s >= 0) & (t + s < n)
            if ok.sum() > 20:
                far.append(spearmanr(N[ok], v[t[ok] + s])[0])
        print(f"P7 noise at 100-500 Hz and {name}: one tag, {len(t)} moments, rank correlation {rho:.2f}, as large in {(np.abs(far) >= abs(rho)).sum()} of {len(far)} shifts")


if __name__ == "__main__":
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("s06", "clicks", "codas", "buzz_release", "clips"):
        q.add_argument(a)
    q = q.parse_args()
    tags(q.s06, q.clicks, q.codas)
    table()
    print()
    buzzes(q.buzz_release)
    noise(q.s06, q.clips)
