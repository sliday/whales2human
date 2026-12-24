"""Do standing results hold if a caller number means one whale only inside one conversation?
Plan: experiments/number-two/plan.md

  python3 -I rerun.py check  D            the renamed tables differ from the originals in the caller number only
  python3 -I rerun.py worlds D N [A B]    made-up whales, no real sequence is scored; A B: only sorts A to B-1 of the six
  python3 -I rerun.py score  D            the real score
  python3 -I rerun.py sort   D            seven programs that we sorted as "short window" or "others pooled"

D holds S01/sperm-whale-dialogues.csv, S01/DominicaCodas.csv, S19A/dswp-2014-2016-retagged-maor-2025.csv,
S05/Haifa_annotations.csv, S04/*.xls and Remote/*.xls. Needs NumPy and xlrd.

The programs of the other authors run unchanged. Only the table they read is changed: number 2 of conversation 7
becomes 702. Their check of the file is told the checksum of the original. The wearer stays number 1.
"""
import contextlib, csv, hashlib, io, json, math, os, pathlib, random, re, runpy, subprocess, sys, tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EXP = HERE.parent
S01, S19 = "S01/sperm-whale-dialogues.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PIN = {S01: "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       S19: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"}
DRAWS = 40                       # wrong cuts of the real tables
PROCS = 3


# ---------- tables ----------
def table(path, pin):
    raw = pathlib.Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin, "other version of the table"
    rd = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    return rd.fieldnames, list(rd)


def conversations(D):
    """Rows of both tables with the conversation of each. S19A: its column Bout. S01: the Bout of the file, if the
    file has one Bout in S19A; else the Bout of the S19A row of the same tag within 2 ms, else the nearest in time."""
    f1, a = table(D / S01, PIN[S01])
    f9, b = table(D / S19, PIN[S19])
    of_file, by_tag = defaultdict(set), defaultdict(list)
    for r in b:
        r["talk"] = int(float(r["Bout"]))
        r["file"] = r["REC"]
        of_file[r["Tag"], r["REC"]].add(r["talk"])
        by_tag[r["Tag"]].append((float(r["TsTo"]), r["talk"]))
    for r in a:
        tag = r["REC"][:6]
        k = of_file.get((tag, r["REC"]), ())
        r["Tag"], r["file"] = tag, r["REC"]
        r["talk"] = next(iter(k)) if len(k) == 1 else min(by_tag[tag], key=lambda x: abs(x[0] - float(r["TsTo"])))[1]
    return (f1, a), (f9, b)


def cut_wrong(rows, rng, level):
    """As many cuts as the real ones, at other moments: inside each file (or tag) the cuts are turned around."""
    groups = defaultdict(list)
    for r in rows:
        groups[r["Tag"] if level == "tag" else r["file"]].append(r)
    for g in groups.values():
        g.sort(key=lambda r: float(r["TsTo"]))
        cuts = [i for i in range(1, len(g)) if g[i]["talk"] != g[i - 1]["talk"]]
        s = rng.randrange(3, len(g) - 3) if cuts else 0
        new = {(c + s) % len(g) for c in cuts}
        k = 1
        for i, r in enumerate(g):
            k += i in new
            r["part"] = k


def write(folder, D, tables, how, seed=0, level="file"):
    """A folder like D, with the caller numbers renamed. Returns {new checksum: original checksum}."""
    folder = pathlib.Path(folder)
    swap = {}
    for name in ("S01", "S19A"):
        (folder / name).mkdir(parents=True)
    for name in ("S04", "S05", "Remote"):
        if (D / name).exists():
            (folder / name).symlink_to((D / name).resolve())
    if (D / "S01/DominicaCodas.csv").exists():
        (folder / "S01/DominicaCodas.csv").symlink_to((D / "S01/DominicaCodas.csv").resolve())
    for (fields, rows), path in zip(tables, (S01, S19)):
        if how == "wrong":
            cut_wrong(rows, random.Random(seed), level)
        talks = defaultdict(set)
        for r in rows:
            talks[r["file"]].add(r["talk"])
        several = {f for f, k in talks.items() if len(k) > 1}
        out = io.StringIO(newline="")
        w = csv.DictWriter(out, fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            n = r["Whale"].strip()
            rename = n not in ("", "1") and n.isdigit() and (how in ("talk", "wrong") or (how == "2 March" and r["Tag"] == "sw061b"))
            if how == "split":                       # numbers stay, a file with several conversations becomes several files
                w.writerow(dict(r, REC=f'{r["REC"]}_k{r["talk"]}') if r["file"] in several else r)
                continue
            w.writerow(dict(r, Whale=str(100 * (r["part"] if how == "wrong" else r["talk"]) + int(n))) if rename else r)
        raw = out.getvalue().encode()
        (folder / path).write_bytes(raw)
        swap[hashlib.sha256(raw).hexdigest()] = PIN[path]
    return swap


# ---------- run one program of another author ----------
def child(name, folder, swap, light):
    real = hashlib.sha256

    class Sha:                                       # tells the original checksum for the renamed table, else the true one
        def __init__(self, data=b"", **k):
            self.h = real(data)
            self.update = self.h.update

        def hexdigest(self):
            x = self.h.hexdigest()
            return swap.get(x, x)

        def digest(self):
            return bytes.fromhex(self.hexdigest())
    hashlib.sha256 = Sha

    def file_digest(f, _):
        return Sha(f.read())
    hashlib.file_digest = file_digest
    sys.path.insert(0, str(EXP))
    D = pathlib.Path(folder)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        res = PROGRAMS[name][0](D, out, light)
    print(json.dumps(res))


def script(path, *args):
    sys.argv = [str(EXP / path), *map(str, args)]
    sys.path.insert(0, str((EXP / path).parent))
    os.chdir(EXP.parent)
    try:
        runpy.run_path(str(EXP / path), run_name="__main__")
    except SystemExit as e:
        if e.code not in (0, None):
            raise


def num(s):
    return [float(x) for x in re.findall(r"[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?", s)]


# Each reader returns {result: dict(x=distance from "no effect", yes=the author's own verdict, n=cases, ...)}
def role_free(D, out, light):
    if light:                                        # made-up whales: only the count, not the 999 simulations
        m = runpy.run_path(str(EXP / "role_free.py"), run_name="m")
        g = m["analyze"].__globals__
        g["simulate"] = g["rotate"] = lambda r: None
        m["analyze"](*next(m["datasets"](D)), False)
    else:
        script("role_free.py", D)
    block = out.getvalue().split("S01 full")[1].split("S01 both")[0]
    o, e, r, lo, hi = num(re.search(r"^kept (.*)$", block, re.M)[1])
    day = re.search(r"^2015-03-02 \d+ (\S+)", block, re.M)
    return {"T-129": dict(x=r - 1, yes=lo > 1, n=o, show=f"{o:.0f} starts against {e:.1f}, ratio {r:.3f}, without one date {lo:.2f} to {hi:.2f}; 2 March {day[1] if day else '-'}")}


def voice(D, out, light):
    m = runpy.run_path(str(EXP / "voice_dependence.py"), run_name="m")
    if light:
        ex, _, _ = m["load"](D / S01, True)
        g = m["family"].__globals__
        g["FLIPS"] = 2000
        z, _, _ = m["family"](ex, m["SHIFTS"]["conventional"], 49, m["SEED"])
        s = m["held_out_scores"](z, ex, m["GROUPS"]["primary"])
        p, x, n = m["p_upper"](list(s.values())), sum(s.values()) / len(s), len(s)
        return {"T-1027": dict(x=x, yes=p < .05 and x > 0, n=n, show=f"score {x:+.3f}, p {p:.4f}, {n} exchanges")}
    script("voice_dependence.py", "--dialogues", D / S01)
    t = out.getvalue()
    x, pos, n, p = re.search(r"displaced by 2-10 s.*?PRIMARY: everything else +mean score ([-+.\d]+) +(\d+)/(\d+) positive +p ([.\d]+)", t, re.S).groups()
    d = re.search(r"2015-03-02 +exchanges +(\d+) +mean score ([-+.\d]+)", t)
    return {"T-1027": dict(x=float(x), yes="READING: structure beyond the co-onset count" in t, n=int(n),
                           show=f"score {x}, {pos}/{n} exchanges positive, p {p}; 2 March {d[2] if d else '-'} in {d[1] if d else 0}; " + re.search(r"READING: (.*)", t)[1])}


def order(D, out, light):
    script("coda_1389.py", D / S01, D / "S04")
    t = out.getvalue()
    s = re.search(r"^summary S01 matched (.*)$", t, re.M)
    v = num(s[1]) if s else []
    if len(v) < 5:
        return {"T-1389": dict(x=float("nan"), yes=False, n=0, show="no matched case")}
    o = [num(x)[1:] for x in re.findall(r"^omit S01 (.*)$", t, re.M)]
    dates, n, rank, med, last = v
    keep = re.search(r"^selected S01 all (\d+) (\d+) matched (\d+) (\d+) (\d+) (\d+)", t, re.M)
    return {"T-1389": dict(x=rank - last, yes=rank > last and rank > med and (len(o) == 2 and min(o[0][0], o[1][0]) > 0), n=int(n),
                           show=f"{n:.0f} cases on {dates:.0f} dates: longer {rank:.4f}, last {last:.4f}, middle {med:.4f}; worst date left out {o[1][0] if len(o) == 2 else float('nan'):+.3f}; first screen {keep.groups()}")}


def idle(D, out, light):
    script("idle_roles.py", D / S19)
    t, res = out.getvalue(), {}
    for h, need, name in (("H2", .10, "T-765 idle time"), ("H4", None, "T-765 own rhythm")):
        a = re.search(rf"^all {h} (.*)$", t, re.M)
        if not a:
            res[name] = dict(x=float("nan"), yes=False, n=0, show="no case")
            continue
        dates, n, x, y = num(a[1])[:4]
        worst = min((num(l)[-2] - num(l)[-1] for l in re.findall(rf"^omit {h} \S+ (.*)$", t, re.M)), default=-1)
        ok = n >= 25 and dates >= 4 and worst > 0 and (x - y >= need if need else x >= .60)
        res[name] = dict(x=x - y, yes=ok, n=int(n), show=f"{n:.0f} cases on {dates:.0f} dates: {x:.4f} against {y:.4f}, worst date left out {worst:+.4f}")
    return res


def windows(D, out, light):
    m = runpy.run_path(str(EXP / "tempo-agreement-windows/score.py"), run_name="m")
    g = m["score_contrast"].__globals__
    if light:
        g["PERM_B"] = 49
    if light in (0, None):
        script("tempo-agreement-windows/score.py", "--s01", D / S01, "--s19a", D / S19)
        t = out.getvalue()
        c = {}
        for corpus in ("S01", "S19A"):
            part = t.split(f"=== {corpus} (")[1].split("===", 1)[0] + t.split(f"=== {corpus} (")[1].split("===", 1)[1].split("\n===")[0]
            c[corpus] = {k: num(re.search(rf"^  {k} +\|(.*)$", part, re.M)[1].replace("CI95", "").replace("p_c", "")) for k in ("W_0_5", "W_5_10", "W_10_15", "W_5_15", "step_imm")}
        # days, ep, calls, near, ref, step, lo, hi, null, excess, p, ...
        a = c["S01"]
        return {"tempo windows": dict(x=a["W_0_5"][9], yes=a["W_0_5"][6] > 0 and a["W_5_15"][6] > 0, n=int(a["W_0_5"][2]),
                                      show=t.split("\n")[0] + "; " + "; ".join(f"{k} {q} {v[9]:+.4f} (step {v[5]:+.4f}, {v[6]:+.4f} to {v[7]:+.4f}, p {v[10]:.3f})" for k in c for q, v in c[k].items()))}
    rows, counts = m["load_s01_keep_one"](D / S01)
    c = m["analyze_corpus"]("S01", rows, counts)["contrasts"]
    a, b = c["W_0_5"], c["W_5_15"]
    return {"tempo windows": dict(x=a["excess"], yes=a["ci95"][0] > 0 and b["ci95"][0] > 0, n=a["calls"],
                                  show=f'W_0_5 {a["excess"]:+.4f} ({a["ci95"]}), W_5_15 {b["excess"]:+.4f} ({b["ci95"]})')}


def join(D, out, light):
    """T-548 with one baseline per voice: the function that its option --posthoc-voice calls, without the rotations."""
    m = runpy.run_path(str(EXP / "join_cycle.py"), run_name="m")
    rows = m["load"](D, m["manifest"]())
    dates = m["tag_dates"](rows)
    bad = m["flag_duplicates"](rows, dates)
    r = m["quick"](rows, dates, bad, stratum="voice", jack=True)
    alone = sum(len(k) == 1 for _, k, _ in r["rs"])
    day = [x for x in r["D"] if x[0] == "2015-03-02"]
    return {"T-548": dict(x=r["beta"][0], yes=r["lo"] > 1, n=r["n_ev"] - alone,
                          show=f'hazard ratio {math.exp(r["beta"][0]):.4f} ({r["lo"]:.4f} to {r["hi"]:.4f}), {r["n_ev"]} starts, {alone} alone in their risk set, 2 March {math.exp(m["fit"](day, m["FULL"])[0]):.3f}')}


def direction(D, out, light):
    """Test 2a of T-1852, the calls of its run_all with the same seeds, for the sequences by number."""
    m = runpy.run_path(str(EXP / "coda_order_reversibility.py"), run_name="m")
    w, _, _, flow = m["load_s19a"](D / S19)
    seed = m["SEED"]
    r = [m["evaluate_direction"](w, a, b, seed=seed + k) for a, b, k in (("COUNT", "no_repeat", 201), ("COUNT", "strict_no_pm1", 202), ("RHYTHM_DET", "no_repeat", 203))]
    if not all(q["n_trans"] for q in r):
        return {"T-1852": dict(x=float("nan"), yes=False, n=0, show="no sequence left")}
    a, _, c = r
    yes = a["p_dir"] < .025 and c["p_dir"] < .025 and a["l1o_p_range"][1] < .05 and c["l1o_p_range"][1] < .05
    no = a["p_dir"] >= .025 and c["p_dir"] >= .025
    return {"T-1852": dict(x=-math.log10(min(a["p_dir"], c["p_dir"])), yes=yes, no=no, n=a["n_trans"],
                           show="; ".join(f'{q["n_seqs"]} sequences, {q["n_trans"]} steps, p {q["p_dir"]:.4f}, supported {q["supported"]}' for q in r))}


def switch(D, out, light):
    """T-1752, a standing "not shown". T-2595 has read it by conversation before: 1,590 pairs, +.049, p about .045."""
    m = runpy.run_path(str(EXP / "joint_switch.py"), run_name="m")
    import numpy as np
    rows = m["load"](str(D / S01), "plan")
    s = m["Steps"](rows)
    real, null, p = s.test([r["kind"] for r in rows], 200 if light else 2000, np.random.default_rng(1))
    return {"T-1752": dict(x=float(real[0][0]), yes=bool(p[0] < .05), no=bool(p[0] >= .05), n=int(s.pairs.shape[1]),
                           show=f"{len(s.voices)} voices, {s.pairs.shape[1]} pairs, correlation {real[0][0]:+.4f}, after rotation {null[:, 0].mean():+.4f}, p {p[0]:.4f}")}


# program: (reader, how the wrong cuts are made)
PROGRAMS = {"switch": (switch, "file"), "role_free": (role_free, "file"), "join": (join, "file"), "voice": (voice, "file"), "order": (order, "file"),
            "direction": (direction, "tag"), "windows": (windows, "file"), "idle": (idle, "file")}


def run(name, D, tables, how, seed=0, light=0):
    with tempfile.TemporaryDirectory() as t:
        swap = write(pathlib.Path(t) / "d", D, tables, how, seed, PROGRAMS[name][1])
        p = subprocess.run([sys.executable, "-I", __file__, "_child", name, str(pathlib.Path(t) / "d"), json.dumps(swap), str(light)], capture_output=True, text=True,
                           env={"PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"})
    if p.returncode:
        return {"error": p.stderr.strip().split("\n")[-1]}
    return json.loads(p.stdout.strip().split("\n")[-1])


# ---------- the rule ----------
def reading(old, new, wrong):
    """old, new: one result as published and by conversation. wrong: the same after wrong cuts (list, or a function that makes it)."""
    if old.get("no"):                                # a standing no
        if new.get("no") and new["n"] >= old["n"] / 2:
            return "stands"
        w = wrong() if callable(wrong) else wrong
        return "changes" if new["yes"] and new["n"] >= old["n"] / 2 and sum(q["yes"] for q in w) <= len(w) // 40 else "cannot be told"
    if not old["yes"]:
        return "no standing answer"
    if new["yes"] and new["x"] >= old["x"] / 2:
        return "stands"
    if new["n"] < old["n"] / 2:
        return "cannot be told"
    w = wrong() if callable(wrong) else wrong
    as_low = sum(not q["x"] > new["x"] for q in w)
    return "changes" if as_low <= len(w) // 40 else "cannot be told"


# ---------- made-up whales ----------
def world(tables, rng, stays, kind=None, link=0.):
    """The real timetable (conversations, numbers, how many codas each has), filled with made-up whales.
    Each whale has the habits of a real voice of another date: its row of codas and the length of its pauses. No whale
    listens to another. stays: number 2 is one whale in the whole tag; else a new whale in each conversation.
    kind "join": the share `link` of the codas of the others starts 0.2-0.4 s after another whale's start, with its shape.
    kind "habits": all whales of a conversation, the wearer too, have the habits of one voice, new in each conversation.
    Nobody follows anybody, but numbers that run through several conversations all change at their borders.
    kind "switch": when a whale changes the number of its clicks, each other whale of the conversation takes up new
    habits (those of another real voice) at its next coda, in the share `link` of the cases."""
    new = []
    for fields, rows in tables:
        body = [f for f in fields if f in ("nClicks", "Duration", "guy_coda_type", "decision_tree_coda_type") or re.fullmatch(r"(ICI|IPI)\d+", f)]
        ici = [f for f in fields if re.fullmatch(r"ICI\d+", f)]
        voices = defaultdict(list)
        for r in rows:
            voices[r["Tag"], r["talk"], r["Whale"]].append(r)
        for v in voices.values():
            v.sort(key=lambda r: float(r["TsTo"]))
        long = [(k, v) for k, v in voices.items() if len(v) >= 6 and k[2].isdigit()]
        whale, made = {}, []
        for (tag, talk, who), v in voices.items():
            key = (tag, talk) if kind == "habits" else (tag, who) if stays or who == "1" else (tag, talk, who)
            while key not in whale or whale[key][0][0][:5] == tag[:5]:
                whale[key] = long[rng.randrange(len(long))]
            d = whale[key][1]
            pauses = [float(b["TsTo"]) - float(a["TsTo"]) for a, b in zip(d, d[1:])]
            pauses = [p for p in pauses if p < 15] or [4.]
            lo, hi = float(v[0]["TsTo"]), float(v[-1]["TsTo"])
            t, at = lo + rng.uniform(0, max(1., (hi - lo) / 10)), rng.randrange(len(d))
            for i, r in enumerate(v):
                src, f = d[(at + i) % len(d)], math.exp(rng.gauss(0, .03))
                q = dict(r, **{b: src[b] for b in body})
                total = 0.
                for c in ici:
                    g = float(src[c] or 0)
                    if g > 0:
                        g *= f * math.exp(rng.gauss(0, .01))
                        q[c] = f"{g:.7f}"
                        total += g
                q["Duration"], q["TsTo"], q["_e"] = f"{total:.7f}", f"{t:.4f}", t + total
                made.append(q)
                t = max(t + total + .3, t + pauses[rng.randrange(len(pauses))])
        def dress(q, src):                           # shape of another coda, 3% off as a whole and 1% in each gap
            f, total = math.exp(rng.gauss(0, .03)), 0.
            for b in body:
                if not b.startswith("IPI"):
                    q[b] = src[b]
            for c in ici:
                g = float(src[c] or 0)
                if g > 0:
                    g *= f * math.exp(rng.gauss(0, .01))
                    q[c] = f"{g:.7f}"
                    total += g
            q["Duration"] = f"{total:.7f}"
        talks = defaultdict(list)
        for q in made:
            talks[q["Tag"], q["talk"]].append(q)
        if kind == "switch":
            for g in talks.values():
                g.sort(key=lambda q: float(q["TsTo"]))
                last, due, habit = {}, set(), {}
                for q in g:
                    w = q["Whale"]
                    called = w in due
                    due.discard(w)
                    if called:
                        habit[w] = [long[rng.randrange(len(long))][1], 0]
                    if w in habit:
                        d, i = habit[w]
                        dress(q, d[i % len(d)])
                        habit[w][1] += 1
                    if w in last and last[w] != q["nClicks"] and not called:
                        due |= {p["Whale"] for p in g if p["Whale"] != w and rng.random() < link}
                    last[w] = q["nClicks"]
        if kind == "join":
            for g in talks.values():
                g.sort(key=lambda q: float(q["TsTo"]))
                for i, q in enumerate(g):
                    lead = [p for p in g[max(0, i - 4):i] if p["Whale"] != q["Whale"]]
                    if q["Whale"] != "1" and lead and rng.random() < link:
                        t = float(lead[-1]["TsTo"]) + rng.uniform(.2, .4)
                        dress(q, lead[-1])
                        q["TsTo"] = f"{t:.4f}"
        order = {id(r): i for i, r in enumerate(rows)}
        made.sort(key=lambda q: (q["file"], float(q["TsTo"])))
        new.append((fields, made))
    return new


FAST = ("switch", "role_free", "join", "voice", "order", "idle", "windows")


SORTS = ((True, None, 0.), (False, None, 0.), (True, "join", .3), (False, "join", .3), (False, "switch", .35), (False, "habits", 0.))


def worlds(D, n, first=0, last=9):
    real = conversations(D)
    print(f"{n} made-up tables of each sort, {DRAWS} wrong cuts where the rule asks for them. Answers of the rule:")
    for stays, kind, link in SORTS[first:last]:
        got = defaultdict(lambda: defaultdict(int))
        size = defaultdict(list)

        def one(k):
            t = world(real, random.Random(f"{stays}{kind}{k}"), stays, kind, link)
            res = []
            for name in FAST:
                a, b = run(name, D, t, "published", light=1), run(name, D, t, "talk", light=1)
                bad = {}
                for key in a:
                    if key == "error":
                        res.append((name, "error " + a[key], None))
                        continue

                    def wrong():
                        for s in range(DRAWS):
                            if s not in bad:
                                bad[s] = run(name, D, t, "wrong", s, 1)
                        return [bad[s][key] for s in range(DRAWS)]
                    res.append((key, reading(a[key], b[key], wrong), (a[key]["x"], b[key]["x"])))
            return res
        with ThreadPoolExecutor(PROCS) as pool:
            for res in pool.map(one, range(n)):
                for key, ans, x in res:
                    got[key][ans] += 1
                    if x:
                        size[key].append(x)
        print(f'\nnumber 2 is {"one whale in the whole tag" if stays else "a new whale in each conversation"}, '              + {None: "no link between whales", "join": "30% of the calls of the others start with another whale", "switch": "whales change their habits together, 35%", "habits": "every conversation has its own habits, no link"}[kind])
        for key, v in got.items():
            x = [q for q in size[key] if all(map(math.isfinite, q))]
            m = [sorted(q[i] for q in x)[len(x) // 2] if x else float("nan") for i in (0, 1)]
            print(f"  {key:18s} middle effect by file {m[0]:+.3f}, by conversation {m[1]:+.3f} | {dict(v)}", flush=True)


# ---------- the real tables ----------
def check(D):
    tables = conversations(D)
    for how in ("published", "talk", "2 March", "split", "wrong"):
        with tempfile.TemporaryDirectory() as t:
            write(pathlib.Path(t) / "d", D, tables, how, 1)
            for (_, rows), path in zip(tables, (S01, S19)):
                fields, orig = table(D / path, PIN[path])
                with (pathlib.Path(t) / "d" / path).open(newline="") as f:
                    new = list(csv.DictReader(f))
                other = sum(a[c] != b[c] for a, b in zip(orig, new) for c in fields if c != "Whale")
                print(f'{how}, {path}: {len(new)} rows, other fields changed {other}{" (the file name)" if how == "split" else ""}, numbers changed {sum(a["Whale"] != b["Whale"] for a, b in zip(orig, new))}, '
                      f'numbers per file summed {len({(r["REC"], r["Whale"]) for r in new})}')


def score(D):
    tables = conversations(D)
    for name, (_, level) in PROGRAMS.items():
        old, new, day, parts = (run(name, D, tables, h) for h in ("published", "talk", "2 March", "split"))
        light = 2 if name == "windows" else 0

        def wrong(s):
            return run(name, D, [(f, [dict(r) for r in rows]) for f, rows in tables], "wrong", s, light)
        with ThreadPoolExecutor(PROCS) as pool:
            bad = list(pool.map(wrong, range(DRAWS)))
        for key in old:
            print(f"\n{key} ({name})")
            if key == "error" or "error" in new:
                print("  ", old, new)
                continue
            for lab, r in (("as published", old), ("by conversation", new), ("2 March only", day), ("file split", parts)):
                q = r.get(key)
                print(f'  {lab:16s} ' + (f'{q["show"]}  [own verdict holds: {q.get("no", q["yes"])}]' if q else str(r)))
            w = [b[key] for b in bad if key in b]
            x = sorted(q["x"] for q in w)
            ok = [q for q in x if math.isfinite(q)]
            print(f'  wrong cuts       {len(w)} draws, effect {sum(ok) / len(ok):+.4f} ({x[0]:+.4f} to {x[-1]:+.4f}), cases {sorted(q["n"] for q in w)[len(w) // 2]}, own verdict holds in {sum(q.get("no", q["yes"]) for q in w)}, '
                  f'as low as the real cuts {sum(not q > new[key]["x"] for q in x)}')
            print(f'  effect {old[key]["x"]:+.4f} -> {new[key]["x"]:+.4f}, cases {old[key]["n"]} -> {new[key]["n"]}. READING: {reading(old[key], new[key], w)}', flush=True)


def sort(D):
    """Programs that we left out of the list. If the sorting is right, their output hardly depends on the numbers."""
    tables = conversations(D)
    jobs = {"w03-part5-date-split.py": (S01, "S01/DominicaCodas.csv"), "reply_direction.py": (S19,), "moved_boundary.py": (S01, "S05/Haifa_annotations.csv"),
            "uneven-return/run.py": (S01,), "opening_memory.py": (S01,), "copy_verdict.py": (S19,), "coda_1095.py": (S19,)}
    for p, args in jobs.items():
        text = []
        for how in ("published", "talk"):
            with tempfile.TemporaryDirectory() as t:
                swap = write(pathlib.Path(t) / "d", D, tables, how)
                q = subprocess.run([sys.executable, "-I", __file__, "_script", p, json.dumps([str(pathlib.Path(t) / "d" / a) for a in args]), json.dumps(swap)], capture_output=True, text=True)
                text.append(q.stdout.replace(t, "") if not q.returncode else "ERROR " + q.stderr.strip().split("\n")[-1])
        a, b = (x.split("\n") for x in text)
        diff = [(x, y) for x, y in zip(a, b) if x != y]
        print(f"\n{p}: {len(a)} lines, {len(diff) + abs(len(a) - len(b))} differ" + (f" [{a[0][:200]}]" if a[0].startswith("ERROR") else ""))
        for x, y in diff[:6]:
            print("  -", x[:200], "\n  +", y[:200])


def main():
    mode = sys.argv[1]
    if mode == "_child":
        return child(sys.argv[2], sys.argv[3], json.loads(sys.argv[4]), int(sys.argv[5]))
    if mode == "_script":
        real = globals()["child"]
        PROGRAMS["_"] = (lambda D, out, light: script(sys.argv[2], *json.loads(sys.argv[3])) or out.getvalue(), "file")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            real("_", ".", json.loads(sys.argv[4]), 0)
        return print(json.loads(buf.getvalue().strip().split("\n")[-1]))
    D = pathlib.Path(sys.argv[2]).resolve()
    if mode == "check":
        check(D)
    elif mode == "worlds":
        worlds(D, int(sys.argv[3]), *map(int, sys.argv[4:6]))
    elif mode == "score":
        score(D)
    elif mode == "sort":
        sort(D)


if __name__ == "__main__":
    main()
