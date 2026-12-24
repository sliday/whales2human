"""Pages that the first list missed. Plan: the note of plan.md on the review by @DenisSergeevitch.

  python3 -I added.py D [published] [entropy habit three who]

published: only the tables as they are, to see that we get the published numbers. Needs pandas for T-1805.
The authors' programs run unchanged on renamed tables, as in rerun.py. The numbers of T-1388 come from its habit.py, and
for wrong cuts and made-up habits from the same sum written with NumPy (class Habit), which must first give the same table.
"""
import contextlib, io, json, math, os, pathlib, re, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import rerun as r  # noqa: E402

LIKE = .32            # likeness of two calls of one caller within 10 s, as published by T-1388
NEEDED = .80          # share of made-up tables with a planted effect in which a standing "no" must be lost


# ---------- T-1805: the order of calls of one caller ----------
def entropy(path):
    sys.argv = ["score.py"]
    m = runpy.run_path(str(r.EXP / "call-entropy/score.py"), run_name="m")
    parts = m["callers"](path)["Dominica, by caller"]
    name, h, true, null, n = m["one"](("Dominica, by caller", parts, "real", 14))       # 14 is the seed of this row in his run
    d, p = sum(null) / len(null) - true, (1 + sum(x <= true for x in null)) / (1 + len(null))
    f, chance, q = m["direction"](parts)
    return dict(x=d, yes=p < .05 and d > 0, n=n, show=f"{len(parts)} sequences, {sum(map(len, parts))} calls, {n} without repeats; order still takes {d:+.3f} bits, p {p:.4f}; with repeats {h[2] - h[0]:.2f}; forward against backward p {q:.4f}")


# ---------- T-1388: how long do two calls of one caller end alike? ----------
class Habit:
    def __init__(self, path):
        import numpy as np
        sys.argv = ["habit.py", str(path)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            m = runpy.run_path(str(r.EXP / "last-gap/habit.py"), run_name="m")
        self.text, self.np = out.getvalue(), np
        g = list(m["calls"].values())
        rows = [x for v in g for x in v]
        at = {id(x): i for i, x in enumerate(rows)}
        self.rec = np.repeat(np.arange(len(g)), [len(v) for v in g])
        self.who = np.unique([str(x["who"]) for x in rows], return_inverse=True)[1]
        self.z = np.array([x["Ending"] for x in rows])
        tags = {t: i for i, t in enumerate(dict.fromkeys(x["tag"] for x in rows))}
        p = [(at[id(a)], at[id(v[j])], k, tags[a["tag"]]) for v in g for i, a in enumerate(v) for j in range(i)
             for k, (lo, hi) in enumerate(m["BINS"]) if lo < abs(a["t"] - v[j]["t"]) <= hi]
        self.i, self.j, self.k, self.tag = np.array(p).T
        self.nt = len(tags)

    def difference(self, who, z):
        """Same caller minus another, each date once, for the four bins; and the pairs of one caller."""
        np, same = self.np, who[self.i] == who[self.j]
        cell, v = self.k * self.nt + self.tag, z[self.i] * z[self.j]
        size = 4 * self.nt
        n1, n0 = np.bincount(cell[same], minlength=size), np.bincount(cell[~same], minlength=size)
        with np.errstate(all="ignore"):
            d = np.bincount(cell[same], v[same], size) / n1 - np.bincount(cell[~same], v[~same], size) / n0
        d[(n1 < 5) | (n0 < 5)] = np.nan
        return np.nanmean(d.reshape(4, -1), 1), n1.reshape(4, -1).sum(1)

    def test(self, z, rng, runs=200):
        np = self.np
        real, n = self.difference(self.who, z)
        start = np.searchsorted(self.rec, self.rec)
        fake = np.zeros(4)
        for _ in range(runs):
            o = np.lexsort((rng.random(len(z)), self.rec))             # labels change places inside a recording
            fake += self.difference(self.who[o], z)[0] >= real
        return real, (1 + fake) / (runs + 1), n

    def power(self, voice, rng, worlds=200):
        """A lasting habit: each voice has its own ending, so that two of its calls are alike by LIKE at any distance."""
        np, found = self.np, self.np.zeros(4)
        for _ in range(worlds):
            z = math.sqrt(LIKE) * rng.standard_normal(voice.max() + 1)[voice] + math.sqrt(1 - LIKE) * rng.standard_normal(len(voice))
            found += self.test(z, rng, 100)[1] < .05
        return found / worlds


def habit(path, planted=False):
    h = Habit(path)
    np = h.np
    d, p, n = h.test(h.z, np.random.default_rng(1))
    text = re.findall(r"^Ending .*difference (\S+) .*labels (\S+)  pairs (\d+)", h.text, re.M)
    assert [float(a) for a, _, _ in text] == [round(float(x), 3) for x in d] and [int(c) for *_, c in text] == n.tolist(), "not the table of habit.py"
    out = {"near": dict(x=float(d[0]), yes=bool(p[0] < .05 and d[0] > 0), n=int(n[0]), show="; ".join(f"{b}: {float(a):+.3f}, p {q}, {c} pairs" for b, (a, q, c) in zip(("to 10 s", "10-30 s", "30-100 s", "100-1,000 s"), text))),
           "far": dict(x=float(d[3]), yes=bool(p[3] < .05 and d[3] > 0), no=bool(p[3] >= .05), n=int(n[3]), show=f"{d[3]:+.3f}, p {p[3]:.3f}, {n[3]} pairs of one caller")}
    if planted:
        voice = np.unique(np.stack([h.rec, h.who]), axis=1, return_inverse=True)[1].ravel()
        out["far"]["power"] = [float(x) for x in h.power(voice, np.random.default_rng(2))]
    return out


JOBS = {"entropy": lambda p, planted: {"T-1805": entropy(p)}, "habit": lambda p, planted: {f"T-1388 {k}": v for k, v in habit(p, planted).items()}}


def run(D, T, job, how, seed=0, planted=0, level="file"):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "d"
        r.write(d, D, [(f, [dict(x) for x in rows]) for f, rows in T], how, seed, level)
        q = subprocess.run([sys.executable, "-I", __file__, "_child", job, str(d / r.S19), str(planted)], capture_output=True, text=True,
                           env={"PATH": os.environ["PATH"], "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"})
    assert not q.returncode, q.stderr[-600:]
    return json.loads(q.stdout.strip().split("\n")[-1])


def rename(D, T, job, only):
    level = "tag" if job == "entropy" else "file"                 # T-1805 joins a number over the tag, T-1388 inside a file
    names = {"published": "as published", "talk": "by conversation", "2 March": "2 March only", "split": "file split"}
    got = {h: run(D, T, job, h, planted=int(job == "habit" and h in ("published", "talk"))) for h in (["published"] if only else names)}
    bad = []
    if not only:
        with ThreadPoolExecutor(2) as pool:
            bad = list(pool.map(lambda s: run(D, T, job, "wrong", s, 0, level), range(r.DRAWS)))
    for key in got["published"]:
        print(f"\n{key}")
        for h, q in got.items():
            print(f"  {names[h]:16s} {q[key]['show']}  [own verdict holds: {q[key].get('no', q[key]['yes'])}]" + (f"; a planted lasting habit is found in {q[key]['power'][3]:.1%} of 200 tables" if "power" in q[key] else ""))
        if only:
            continue
        old, new, w = got["published"][key], got["talk"][key], [b[key] for b in bad]
        x = sorted(q["x"] for q in w)
        read = r.reading(old, new, w)
        if old.get("no") and read == "stands" and new["power"][3] < NEEDED:
            read = "cannot be told"
        print(f"  wrong cuts       {len(w)} draws, effect {sum(x) / len(x):+.3f} ({x[0]:+.3f} to {x[-1]:+.3f}), cases {sorted(q['n'] for q in w)[len(w) // 2]}, own verdict holds in {sum(q.get('no', q['yes']) for q in w)}, as low as the real cuts {sum(q <= new['x'] for q in x)}")
        print(f"  effect {old['x']:+.4f} -> {new['x']:+.4f}, cases {old['n']} -> {new['n']}. READING: {read}", flush=True)


def three(D, T, only):
    """The three programs that the review named. Their pages have no standing answer, so nothing is read, only printed."""
    want = {"tempo_loop.py": r"^(?:all mean .*|common .*|excluded .*)$", "conductor.py": r"^(?:all7 (?:mean|gain) .*|excluded .*)$", "interleaved.py": r"^(?:all .*|null mean .*|draws reaching .*|rotation mean .*)$"}
    for p, keep in want.items():
        print(f"\n{p}")
        for how in ("published",) if only else ("published", "talk", "split"):
            with tempfile.TemporaryDirectory() as t:
                d = pathlib.Path(t) / "d"
                swap = r.write(d, D, [(f, [dict(x) for x in rows]) for f, rows in T], how)
                q = subprocess.run([sys.executable, "-I", r.__file__, "_script", p, json.dumps([str(d / r.S01)]), json.dumps(swap)], capture_output=True, text=True)
            text = q.stdout if not q.returncode else "ERROR " + q.stderr.strip().split("\n")[-1]
            print(f"  {how}: " + " | ".join(x[:230] for x in (re.findall(keep, text, re.M) if not q.returncode else [text])), flush=True)


def who(D, T, only):
    """Chosen after the run of "habit": whose calls are the pairs of one caller at 100 to 1,000 s? Mean product of two endings."""
    print("\nT-1388 far, pairs of one caller at 100 to 1,000 s by tag")
    for how in ("published", "talk"):
        with tempfile.TemporaryDirectory() as t:
            d = pathlib.Path(t) / "d"
            r.write(d, D, [(f, [dict(x) for x in rows]) for f, rows in T], how)
            sys.argv = ["habit.py", str(d / r.S19)]
            with contextlib.redirect_stdout(io.StringIO()):
                m = runpy.run_path(str(r.EXP / "last-gap/habit.py"), run_name="m")
        cell = {}
        for (tag, _), g in m["calls"].items():
            for i, a in enumerate(g):
                for b in g[:i]:
                    if 100 < abs(a["t"] - b["t"]) <= 1000 and a["who"] == b["who"]:
                        cell.setdefault((tag, "wearer" if a["own"] else "others"), []).append(a["Ending"] * b["Ending"])
        print(f"  {how}: " + "; ".join(f"{t} {w} {sum(v) / len(v):+.3f} in {len(v)}" for (t, w), v in sorted(cell.items())), flush=True)


def main():
    if sys.argv[1] == "_child":
        return print(json.dumps(JOBS[sys.argv[2]](sys.argv[3], int(sys.argv[4]))))
    D, rest = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2:]
    only, T = "published" in rest, r.conversations(D)
    for part in [x for x in rest if x != "published"] or ("entropy", "habit", "three", "who"):
        {"three": three, "who": who}[part](D, T, only) if part in ("three", "who") else rename(D, T, part, only)


if __name__ == "__main__":
    main()
