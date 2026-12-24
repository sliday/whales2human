"""Self-test of the W02 holder package (experiments/w02-steward/plan.md, "Self-test").

    python3 -I experiments/w02-steward/self_test.py --dialogues S01.csv --retag S19A.csv \
        --tags S06_DIR --work WORK_DIR

1. Converts the public inputs of #876 (development tags, the nine later tags, and the later
   tags plus sw103a) with convert_public.py and runs the holder runner on them.
2. Checks every published count (experiments/README.md#w02-on-the-later-dates, dive.md).
3. Compares the runner trip by trip with experiments/w02_later.py on the same source files,
   and the development selection with experiments/dive-events.csv.
4. Checks that the printed output holds no keys, times or dates, that the runner writes no
   file, that spent dates and bad inputs are refused without a traceback or a path, that the
   result does not depend on the order of input rows, clock shifts or a late release time,
   and runs synthetic fresh data sets (holder clock offsets, a shared descent, a wrong
   offset, a depth gap over a surfacing, two tags of one day without a common clock, a tag
   that comes off during a dive and records a pressure spike later).
5. Plan amendment 3: the request counts scored trips only, the proposal line needs HELD with
   undetermined trips as away and as back, and isolated deep readings are flagged (sw134a).
6. Plan amendment 4 (after the review posted in #1576 from sergey-nechaev's account, an autonomous
   Claude Code review): the hash of tags.csv is salted, a shifted depth zero and a pressure fault
   inside a dive are flagged (shifted and planted copies made in memory, with the review's counts),
   a nan appended as the last interval no longer hides click conflicts while one earlier still hides
   those of the later clicks (pinned), inf is refused, the proposal needs HELD without trips with a
   depth jump, and tags on adjacent dates that share codas are warned about.
7. Plan amendment 5 (after the second review from that account): a proposal needs HELD with every flagged trip (a
   depth jump or a missing sample in the window, or added time) counted against the rule. The review's planted faults
   on the later dates with sw103a, with and without missing samples beside them, are reproduced in memory and in
   copies of the depth files in WORK_DIR. Also pinned: blind spots (a 10 m/s ramp, deleted lines), a fresh synthetic
   run that only the new condition blocks, and sets of one trip.

Checks marked "regression pin" pin the runner's own new numbers on public data; checks on synthetic data test
behaviour with numbers of their own; all others reproduce published counts or the reviews' counts.

WORK_DIR must be outside the checkout. Prints PASS or FAIL per check and exits 1 on any FAIL.
Public data only: the source row numbers it prints are locators into public files.
"""
import argparse
import contextlib
import csv
import hashlib
import io
import math
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import w02_steward as R  # noqa: E402
import convert_public as C  # noqa: E402

FAILS, CHECKS = [], [0]


def check(name, got, want):
    ok = got == want
    CHECKS[0] += 1
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {got}" + ("" if ok else f" (expected {want})"))
    if not ok:
        FAILS.append(name)


def counts(ev):
    fa, fn, sa, sn, ok, p, diff = R.summary(ev)
    return {"trips": len(ev), "dates": len({e["date"] for e in ev}), "fast": f"{fa}/{fn}", "slower": f"{sa}/{sn}",
            "sound": ok, "movement": sum(e["descending"] == e["away"] for e in ev), "p": f"{p:.4g}",
            "diff": f"{diff:+.3f}", "verdict": R.verdict(ev)}


def convert(a, which):
    out = Path(a.work) / which
    subprocess.run([sys.executable, "-I", "-B", str(HERE / "convert_public.py"), "--dialogues", a.dialogues,
                    "--retag", a.retag, "--tags", a.tags, "--set", which, "--out", str(out)], check=True)
    return out


def original(a, which):
    """Trips from experiments/w02_later.py itself, on the same source files."""
    import w02_later as W
    dates = W.tag_dates(a.retag)
    dev = which == "dev"
    tags = W.DEV_TAGS if dev else W.LATER_TAGS
    calls = W.load_calls(a.dialogues, set(tags))
    deps = {t: W.load_depth(a.tags, t, dev) for t in tags}
    ex = W.duplicates(calls, tags, dates) | W.conflicts(calls)
    ev, _ = W.events(calls, deps, tags, dates, ex)
    ev = [dict(e, key=f"d{e['dialogue_row']}") for e in ev]
    if which == "a1":
        c103 = W.load_s19a_calls(a.retag, "sw103a")
        d103 = {"sw103a": W.load_depth(a.tags, "sw103a", False)}
        e103, _ = W.events(c103, d103, ["sw103a"], dates, W.conflicts(c103))
        ev += [dict(e, key=f"r{e['dialogue_row']}") for e in e103]
    return ev


def same_trips(mine, theirs):
    def k(e, key):
        return (e[key], e["fast"], e["descending"], e["away"], repr(e["span"]), repr(e["z5"]), repr(e["speed"]))
    a = sorted(k(e, "row") for e in mine)
    b = sorted(k(e, "key") for e in theirs)
    return a == b, len(a), len(b)


def rewrite(src, dst, edit_tags=None, edit_codas=None, reverse=False):
    """Copy an input folder, editing tags.csv / codas.csv rows with the given functions."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    for name, fn in (("tags.csv", edit_tags), ("codas.csv", edit_codas)):
        with open(src / name, newline="") as fh:
            rows = list(csv.DictReader(fh))
        fields = list(rows[0])
        if fn:
            rows = [fn(dict(r)) for r in rows]
        if reverse:
            rows = rows[::-1]
        with open(dst / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
    return dst


DURATIONS = [45, 8, 45, 8, 45, 8, 45]  # synthetic excursions: minutes of each dive, after 10 min at the surface


def synthetic(work, name="synthetic", gap=False, extra=False, chain=False, t2_offset=100.0, spike=False, fs=5.0,
              bottom=400.0):
    """A fresh-looking data set: 4 tags on 3 dates in 2019. Tags t1 and t2 ride two whales of one
    group (t2's clock runs 100 s behind; the holder gives the offsets). Each tag hears both whales.
    gap: the surfacing after t3's second excursion is missing from its depth file.
    extra: a tag t5 on t3's date, with its own codas and no clock offset.
    chain: also a tag t6 on that date with no wearer codas; it hears the whales of t3 and t5, so t3
    and t5 share a common clock only through t6.
    spike: t4 comes off 120 s into its sixth dive (a short one, after a slower opening) and floats;
    75 min later its pressure reads 2,000 m for 3 s.
    fs, bottom: sample rate and deepest depth of every dive (plan amendment 5 uses 1 Hz and 30 m)."""
    import numpy as np
    root = Path(work) / name
    if root.exists():
        shutil.rmtree(root)
    (root / "depth").mkdir(parents=True)
    z, starts, surf = [], [], []
    for dur in DURATIONS:  # long, short, ...
        surf.append((len(z), len(z) + int(600 * fs)))
        z += [2.0] * int(600 * fs)  # 10 min at the surface
        starts.append((len(z) / fs, dur > 20))
        n = int(dur * 60 * fs)
        ramp = np.minimum(np.arange(n) / fs * 1.5 + 2.0, bottom)
        z += list(np.minimum(ramp, ramp[::-1]))
    z += [2.0] * int(1800 * fs)
    plan = {"t1": ("2019-06-01", 0.0), "t2": ("2019-06-01", t2_offset), "t3": ("2019-06-04", None),
            "t4": ("2019-06-09", None)}
    if extra:
        plan["t5"] = ("2019-06-04", None)
    if chain:
        plan["t6"] = ("2019-06-04", None)
    tags, codas, cid = [], [], 0
    for tag, (date, off) in plan.items():
        lag = 100.0 if tag == "t2" else 0.0  # tag time = common time - lag
        zz = [repr(float(v)) for v in z[int(lag * fs):]]
        if gap and tag == "t3":
            a, b = surf[2]
            for i in range(a - int(10 * fs), b + int(10 * fs)):
                zz[i] = ""
        if spike and tag == "t4":
            off = int((starts[5][0] + 120) * fs)
            zz[off:] = ["0.5"] * (len(zz) - off)
            at = off + int(4500 * fs)
            zz[at:at + int(3 * fs)] = ["2000.0"] * int(3 * fs)
        with open(root / "depth" / f"{tag}.csv", "w") as fh:
            fh.write("depth_m\n" + "".join(v + "\n" for v in zz))
        tags.append([tag, date, f"depth/{tag}.csv", repr(fs), "0", "", "" if off is None else repr(off)])
        for start, long in starts:
            if tag == "t6":  # hears whales A and B (as t3 does) and t5's whale, makes no coda itself
                for t, g in ((start + 40.0, 0.1), (start + 43.0, 0.1), (start + 40.0, 0.11)):
                    cid += 1
                    gaps = " ".join(map(repr, [g if long else g + 0.1] * 4))
                    codas.append([tag, f"c{cid}", "0", repr(t), gaps, ""])
                continue
            if tag == "t5":  # its own whale, with gaps no other tag shares
                cid += 1
                gaps = " ".join(map(repr, [0.11] * 4 if long else [0.21] * 4))
                codas.append([tag, f"c{cid}", "1", repr(start + 40.0), gaps, "5.0"])
                continue
            gaps = " ".join(map(repr, [0.1] * 4 if long else [0.2] * 4))
            for who, t in (("A", start + 40.0), ("B", start + 43.0)):  # whale A wears t1 (and t3, t4); B wears t2
                mine = (who == "B") if tag == "t2" else (who == "A")
                cid += 1
                codas.append([tag, f"c{cid}", "1" if mine else "0", repr(t - lag), gaps, "5.0"])
    with open(root / "tags.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "date", "depth_file", "fs_hz", "t0_s", "release_s", "clock_offset_s"])
        w.writerows(tags)
    with open(root / "codas.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "coda_id", "wearer", "start_s", "ici_s", "n_clicks"])
        w.writerows(codas)
    return root


def leaks(text, res):
    """Tokens that look like keys, clock times, depths or dates in the printed output."""
    body = re.sub(r"\b[0-9a-f]{64}\b", "", text.replace(R.RULE, ""))
    body = re.sub(r"\d+\.\d+%|assignments reaching \d+: \d+/\d+", "", body)  # percentages, exchange counts
    bad = []
    keys = {c["row"] for v in res["calls"].values() for c in v} | {m["tag"] for m in res["meta"]}
    for tok in re.findall(r"[A-Za-z0-9_.:+-]+", body):
        if tok in keys:
            bad.append(tok)
    bad += re.findall(r"\b\d{4}-\d{2}-\d{2}\b", body)
    for x in re.findall(r"(?<![\w.])\d+\.\d+(?![\w.])", body):
        if float(x) >= 100:
            bad.append(x)
    for x in re.findall(r"(?<![\w.])\d{5,}(?![\w.])", body):
        bad.append(x)
    return bad


def run_cli(*args):
    p = subprocess.run([sys.executable, "-I", "-B", str(HERE / "w02_steward.py"), *args], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def no_hash_lines(out):
    return [x for x in out.splitlines() if not re.search(r"\b[0-9a-f]{64}\b", x)]


def score_text(res):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        R.score(res)
    return buf.getvalue()


@contextlib.contextmanager
def patched(name, make):
    """Replace a runner function for one block: shifted and planted copies stay in memory, never on disk."""
    old = getattr(R, name)
    setattr(R, name, make(old))
    try:
        yield
    finally:
        setattr(R, name, old)


def amendment4(work, folders, syn):
    import w02_later as W
    print("\n== plan amendment 4 (the review posted in #1576 from sergey-nechaev's account)")
    plain = {w: R.run(folders[w], allow_spent=True) for w in ("dev", "a1")}  # unshifted, unplanted runs
    outs = [run_cli(m, str(folders["a1"]), "--allow-spent")[1] for m in ("--inventory", "--score")]
    raw = (folders["a1"] / "tags.csv").read_bytes()
    salted = hashlib.sha256(R.SALT_TAGS + plain["a1"]["salt"] + raw).hexdigest()
    printed = [re.search(r"tags\.csv  ([0-9a-f]{64})", o).group(1) for o in outs]
    check("a1 tags.csv: its plain SHA-256 is printed in neither run; both print the salted hash, recomputable from the inputs",
          (any(hashlib.sha256(raw).hexdigest() in o for o in outs), printed == [salted, salted]), (False, True))
    one = work / "synthetic-one-tag"  # the review's guessing case: one tag, optional columns blank
    if one.exists():
        shutil.rmtree(one)
    shutil.copytree(syn, one)
    for name in ("tags.csv", "codas.csv"):
        rows = (syn / name).read_text().splitlines(keepends=True)
        (one / name).write_text(rows[0] + "".join(x for x in rows[1:] if x.startswith("t4,")))
    h1 = R.run(one)["hashes"]["tags.csv"]
    (one / "depth" / "t4.csv").write_text((one / "depth" / "t4.csv").read_text() + "2.0\n")
    h2 = R.run(one)["hashes"]["tags.csv"]
    check("one-tag tags.csv: the printed hash is not its SHA-256 and changes when one depth sample is added",
          (h1 != hashlib.sha256((one / "tags.csv").read_bytes()).hexdigest(), h1 != h2), (True, True))

    def shift(s):
        return lambda old: (lambda path, where: old(path, where) + s)
    for s, want in ((1, (0, 48)), (2, (11, 50))):  # below the review's table: the residual the plan states
        with patched("read_depth", shift(s)):
            res = R.run(folders["dev"], allow_spent=True)
        check(f"dev depth +{s} m: tags flagged of 12, trips selected (45 unshifted; regression pin)",
              (res["faults"]["zero"], len(res["events"])), want)
    for which, s, want in (("dev", 5, ("19/23", "2/28")), ("dev", 8, ("19/29", "2/25")), ("dev", 10, ("13/17", "12/21")),
                           ("a1", 5, ("9/9", "4/9")), ("a1", 8, ("9/10", "4/11")), ("a1", 10, ("9/9", "4/10")),
                           ("a1", -5, ("9/9", "4/9"))):
        with patched("read_depth", shift(s)):
            res = R.run(folders[which], allow_spent=True)
            out = score_text(res) if s == 5 and which == "a1" else ""
        c = counts(res["events"])
        f = res["faults"]
        check(f"{which} depth {s:+d} m: zero flagged on every tag (fast and slower as in the review's table, or unshifted)",
              (f["zero"] == f["tags"], c["fast"], c["slower"]), (True,) + want)
        if out:
            check("a1 depth +5 m: the score prints the zero line and its warning",
                  ("depth zero (plan amendment 4): 10 of 10 tags" in out, "WARNING: a shifted zero" in out), (True, True))

    for which, n in (("dev", 21), ("a1", 13)):
        res = plain[which]
        meta = {m["tag"]: m for m in res["meta"]}
        fs_of = {str(m["path"]): m["fs"] for m in res["meta"]}
        away = [e for e in res["events"] if e["away"]]
        at = defaultdict(list)
        for e in away:  # middle of the outcome window, as the review planted them inside the long dives
            at[str(meta[e["tag"]]["path"])].append(e["t5"] - meta[e["tag"]]["t0"] + 600.0)

        def plant(old):
            def read(path, where):
                z = old(path, where)
                for t in at.get(str(path), []):
                    i = round(t * fs_of[str(path)])
                    z[i:i + round(5 * fs_of[str(path)])] = 0.0
                return z
            return read
        with patched("read_depth", plant):
            res = R.run(folders[which], allow_spent=True)
            out = score_text(res)
        after = {e["row"]: e for e in res["events"]}
        check(f"{which}: 5 s at 0 m planted mid-window in each away trip: all flagged and all scored back (as in the "
              "review); warning and outcome-blind readout printed",
              (len(away), sum(after.get(e["row"], {}).get("jump", 0) for e in away),
               sum(after.get(e["row"], {}).get("away") == 0 for e in away),
               "WARNING: no sperm whale changes depth that fast" in out, "without every trip with a depth jump" in out),
              (n, n, n, True, True))

    def nan_other(old, where="last"):
        def read(folder):
            meta, calls, files = old(folder)
            for v in calls.values():
                for c in v:
                    if c["whale"] == "1":
                        continue
                    if where == "last":  # appended after the last interval
                        c["ici"] = c["ici"] + [math.nan]
                    elif c["ici"]:  # replacing the first or the middle interval
                        c["ici"] = list(c["ici"])
                        c["ici"][0 if where == "first" else len(c["ici"]) // 2] = math.nan
            return meta, calls, files
        return read
    k = lambda r: sorted((e["row"], e["fast"], e["descending"], e["away"]) for e in r["events"])
    for which, want in (("dev", (192, True, 1897, 90)), ("a1", (56, True, 636, 12))):
        base = plain[which]
        with patched("read_inputs", nan_other):
            res = R.run(folders[which], allow_spent=True)
            meta, calls, _ = R.read_inputs(folders[which])
        tags, dates = [m["tag"] for m in meta], {m["tag"]: m["date"] for m in meta}
        old = R.duplicates(calls, tags, dates) | W.conflicts(calls)
        check(f"{which}: a nan appended to every other-whale coda: rows excluded as without it, same trips, rows with a "
              "missing interval counted; with w02_later.py's np.min test as many as the review found",
              (len(res["excluded"]), k(res) == k(base), res["faults"]["nan rows"], len(old)), want)
    for which, where, want in (("dev", "first", (108, False, 2)), ("dev", "mid", (148, False, 2)),
                               ("a1", "first", (24, False, 1)), ("a1", "mid", (43, False, 1))):
        with patched("read_inputs", lambda old: nan_other(old, where)):
            res = R.run(folders[which], allow_spent=True)
            out = score_text(res) if (which, where) == ("a1", "first") else ""
        rows = {e["row"] for e in plain[which]["events"]}
        check(f"{which}: a nan as the {where} interval of every other-whale coda still hides the conflicts of the later "
              "clicks: rows excluded, same trips, trips on other rows (regression pin)",
              (len(res["excluded"]), k(res) == k(plain[which]), len({e["row"] for e in res["events"]} - rows)), want)
        if out:
            check("a1 nan as first interval: the score prints the count and its warning",
                  (f"coda rows with a missing interval (nan; plan amendment 4): {res['faults']['nan rows']}\n" in out
                   and res["faults"]["nan rows"] > 0,
                   "WARNING: the click-conflict screen cannot test" in out), (True, True))

    mid = rewrite(syn, work / "synthetic-midnight", lambda r: dict(r, date="2019-06-02") if r["tag"] == "t2" else r)
    res = R.run(mid)
    code, out = run_cli("--inventory", str(mid))
    f = res["faults"]
    check("midnight: t2 on the next date; the pair shares codas and is warned about, its shared descents are not linked "
          "(28 trips counted once, 21 with one date)",
          (f["adjacent"], f["adjacent sharing"], len(res["once"]), "1 pairs on dates one day apart share" in out,
           "WARNING: tags that share codas probably recorded" in out), (1, 1, 28, True, True))


def edit_depth(src, dst, edits):
    """Copy an input folder and rewrite depth files as text, so the runner's own parser reads them. edits maps a depth
    file (relative to the folder) to a function of its value lines, one per sample ('' for a missing one)."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    for rel, fn in edits.items():
        head, *vals = (dst / rel).read_text().splitlines()
        (dst / rel).write_text(head + "\n" + "".join(v + "\n" for v in fn(vals)))
    return dst


def amendment5(work, folders, syn):
    print("\n== plan amendment 5 (the second review posted in #1576 from sergey-nechaev's account)")
    base = R.run(folders["a1"], allow_spent=True)
    meta = {m["tag"]: m for m in base["meta"]}
    fs_of = {str(m["path"]): m["fs"] for m in base["meta"]}
    slow = [e for e in base["events"] if e["away"] and not e["fast"]]  # slower openings followed by a long stay
    at = defaultdict(list)
    for e in slow:  # halfway through the 1,205 s window, as the review planted them
        m = meta[e["tag"]]
        at[str(m["path"])].append(math.floor(m["fs"] * (e["t5"] - m["t0"])) + round(600 * m["fs"]))

    def planted(blank):
        """6 s at 0 m at each planted index, with `blank` seconds of missing samples on each side, written into the
        smoothed depth the rule uses, as the review did. In memory."""
        last = {}

        def rd(old):
            def read(path, where):
                last["path"] = str(path)
                return old(path, where)
            return read

        def ld(old):
            def load(raw, fs, release):
                d = old(raw, fs, release)
                n, k = round(6 * fs), math.ceil(blank * fs)
                for i in at.get(last["path"], []):
                    d["depth"][i - k:i + n + k] = math.nan
                    d["depth"][i:i + n] = 0.0
                return d
            return load
        stack = contextlib.ExitStack()
        stack.enter_context(patched("read_depth", rd))
        stack.enter_context(patched("load_depth", ld))
        return stack

    def table(res):
        ev, und, tr = res["events"], res["undetermined"], res["trips"]
        v = lambda x: (counts(x)["fast"], counts(x)["slower"], counts(x)["verdict"])
        return (v(ev), (sum(e["jump"] for e in tr), sum(e["gap"] for e in tr), res["faults"]["flagged"]),
                v([e for e in ev if not e["jump"]]), v([e for e in ev if not e["gap"]]), v(R.against(ev, und)))

    cond = ("verdict HELD", "HELD without trips with a depth jump", "HELD with flagged trips counted against the rule")
    what = ("frozen rule (fast, slower, verdict); trips with a jump, with a gap, flagged; without jump trips; "
            "without gap trips; with flagged trips counted against the rule")
    check(f"a1 as published (the review's first row): {what}", table(base),
          (("9/9", "4/9", "WEAKENED"), (0, 0, 0), ("9/9", "4/9", "WEAKENED"), ("9/9", "4/9", "WEAKENED"),
           ("9/9", "4/9", "WEAKENED")))
    for blank, row, want in (
            (0, "second", (("9/9", "0/9", "HELD"), (4, 0, 4), ("9/9", "0/5", "HELD"), ("9/9", "0/9", "HELD"),
                           ("9/9", "4/9", "WEAKENED"))),
            (1, "third", (("9/9", "0/9", "HELD"), (0, 4, 4), ("9/9", "0/9", "HELD"), ("9/9", "0/5", "HELD"),
                          ("9/9", "4/9", "WEAKENED")))):
        with planted(blank):
            res = R.run(folders["a1"], allow_spent=True)
            out = score_text(res)
        label = (f"a1, 6 s at 0 m written into the smoothed depth halfway through the window of each of the {len(slow)} "
                 f"slower trips scored away, {blank} s missing on each side (the review's {row} row)")
        check(f"{label}: {what}", table(res), want)
        c = dict(R.proposal(res))
        mark = next((x for x in out.splitlines() if x.startswith("  with every flagged trip counted against")), "")
        check(f"{label}: proposal conditions (verdict HELD, HELD without jump trips, HELD with flagged trips counted "
              "against the rule); flagged line, warning and readout printed",
              (tuple(c[k] for k in cond), "flagged trips (plan amendment 5): 4 of 18 trips" in out,
               "WARNING: leaving out a faulty trip may leave out a counterexample" in out, "fast 9/9 away, slower 4/9 away" in mark,
               "not all met: no proposal" in out), ((True, True, False), True, True, True, True))

    def in_files(name, delete=False):
        """The same faults written into a copy of the depth files, with the 1 s on each side blank or deleted."""
        edits = {}
        for path, idx in at.items():
            n, k = round(6 * fs_of[path]), math.ceil(fs_of[path])

            def edit(vals, idx=idx, n=n, k=k):
                vals = list(vals)
                for i in sorted(idx, reverse=True):  # from the end, so a deletion moves no fault still to come
                    vals[i:i + n] = ["0.0"] * n
                    if delete:
                        del vals[i + n:i + n + k]
                        del vals[i - k:i]
                    else:
                        vals[i + n:i + n + k] = [""] * k
                        vals[i - k:i] = [""] * k
                return vals
            edits[Path(path).relative_to(folders["a1"])] = edit
        return edit_depth(folders["a1"], work / name, edits)
    res = R.run(in_files("a1-planted-blank"), allow_spent=True)
    check("a1, the same faults written into a copy of the depth files with 1 s of blank lines on each side, read by the "
          "runner's parser: at 10 Hz the smoothed depth still shows each jump (regression pin); trips with a jump, with "
          "a gap, flagged; frozen rule; with flagged trips counted against the rule",
          table(res)[1:2] + table(res)[:1] + table(res)[4:],
          ((4, 4, 4), ("9/9", "0/9", "HELD"), ("9/9", "4/9", "WEAKENED")))
    res = R.run(in_files("a1-planted-deleted", delete=True), allow_spent=True)
    check("a1, the same faults with the 1 s of lines on each side deleted instead: the format cannot show a deleted "
          "line (no gap), and the deep and false readings become neighbours, so each jump is counted (regression pin); "
          "trips with a jump, with a gap, flagged; frozen rule; with flagged trips counted against the rule",
          table(res)[1:2] + table(res)[:1] + table(res)[4:],
          ((4, 0, 4), ("9/9", "0/9", "HELD"), ("9/9", "4/9", "WEAKENED")))

    one = synthetic(work, "synthetic-1hz", fs=1.0, bottom=30.0)  # no smoothing at 1 Hz; 30 m dives
    b1 = R.run(one)
    e1 = next(e for e in b1["events"] if e["tag"] == "t3" and e["fast"])
    i1 = math.floor(e1["t5"]) + 600  # fs 1, t0 0: halfway through its window, at 30 m

    def one_fault(name, vals):
        res = R.run(edit_depth(one, work / name, {Path("depth/t3.csv"): lambda v: v[:i1] + vals + v[i1 + len(vals):]}))
        x = next(e for e in res["events"] if e["row"] == e1["row"])
        return (x["away"], x["jump"], x["gap"], res["faults"]["flagged"], counts(res["events"])["fast"])
    check("synthetic at 1 Hz with 30 m dives, unplanted: fast trips away (base of the next two pins)",
          (counts(b1["events"])["trips"], counts(b1["events"])["fast"], counts(b1["events"])["slower"],
           b1["faults"]["flagged"]), (28, "16/16", "0/12", 0))
    check("residual: 30, 20, 10, 0, 0, 0, 0, 0, 0, 10, 20, 30 m written into a fast trip's window at 1 Hz changes by "
          "10 m/s, not more, so it is no jump: the trip scores as a return and is not flagged (away, jump, gap; flagged "
          "trips; fast; regression pin)",
          one_fault("synthetic-1hz-ramp", [repr(float(x)) for x in (30, 20, 10, 0, 0, 0, 0, 0, 0, 10, 20, 30)]),
          (0, 0, 0, 0, "15/16"))
    check("30 m, one blank line, 6 s at 0 m, one blank line, 30 m written into the same window at 1 Hz, where nothing "
          "is smoothed: no jump, but the gap flags the trip (away, jump, gap; flagged trips; fast; regression pin)",
          one_fault("synthetic-1hz-blank", ["30.0", ""] + ["0.0"] * 6 + ["", "30.0"]), (0, 0, 1, 1, "15/16"))

    # end to end: a fresh synthetic run that meets every other proposal condition; only the new one blocks it
    sp = synthetic(work, "synthetic-e2e", spike=True)  # t4's sixth trip reaches into added time (slower, back)
    res = R.run(sp)
    code, out = run_cli("--score", str(sp))
    c = dict(R.proposal(res))
    check("end to end, base: a fresh synthetic run with one trip in added time meets every proposal condition, the "
          "new one included (flagged trips, conditions not met, printed all met)",
          (res["faults"]["flagged"], [k for k, v in c.items() if not v], "request met yes; all met" in out),
          (1, [], True))
    pick = defaultdict(list)
    for e in res["events"]:
        pick[(e["tag"], e["fast"])].append(e)

    def mid(e, s):
        return math.floor(5.0 * e["t5"]) + round(s * 5.0)  # fs 5, t0 0
    mark = {"t1": [(mid(pick[("t1", 1)][0], 600), [""] * 5)],  # fast, 1 s missing, no surfacing seen: undetermined;
            # its shared descent on t2 is scored, so the request still counts that chain
            "t3": [(mid(pick[("t3", 0)][0], 200), [""] * 5), (mid(pick[("t3", 0)][1], 200), [""] * 5),  # slower, gap
                   (mid(pick[("t3", 1)][0], 600), None)],  # fast, a jump: 2 s read 50 m too deep
            "t4": [(mid(pick[("t4", 1)][0], 600), None)]}

    def edit(marks):
        def fn(vals):
            vals = list(vals)
            for i, v in marks:
                vals[i:i + 10 if v is None else i + len(v)] = ([repr(float(x) + 50.0) for x in vals[i:i + 10]]
                                                               if v is None else v)
            return vals
        return fn
    e2e = edit_depth(sp, work / "synthetic-e2e-flagged", {Path(f"depth/{t}.csv"): edit(m) for t, m in mark.items()})
    res = R.run(e2e)
    outs = {m: run_cli(m, str(e2e))[1] for m in ("--inventory", "--score")}
    c = dict(R.proposal(res))
    flag = [[x for x in o.splitlines() if x.startswith("flagged trips")] for o in outs.values()]
    check("end to end, 6 flagged trips written into the depth files (1 undetermined, 2 slower with a gap, 2 fast with a "
          "jump, 1 in added time): frozen rule 14/14 against 0/12 HELD, every other condition met, with the flagged trips "
          "counted against the rule 12/15 against 3/12 WEAKENED, so no proposal; inventory and score print the same "
          "flagged line",
          (len(res["undetermined"]), counts(res["events"])["fast"], counts(res["events"])["slower"], R.verdict(res["events"]),
           [k for k, v in c.items() if not v], counts(R.against(res["events"], res["undetermined"]))["fast"],
           counts(R.against(res["events"], res["undetermined"]))["slower"],
           counts(R.against(res["events"], res["undetermined"]))["verdict"],
           "not all met: no proposal" in outs["--score"], len(flag[0]) == len(flag[1]) == 1 and flag[0] == flag[1] and "6 of 27 trips" in flag[0][0]),
          (1, "14/14", "0/12", "HELD", ["HELD with flagged trips counted against the rule"], "12/15", "3/12", "WEAKENED",
           True, True))

    # small sets: one tag, one trip (plain, flagged by a jump, undetermined by NaN lines); no crash in either run
    tiny = work / "synthetic-tiny"
    if tiny.exists():
        shutil.rmtree(tiny)
    shutil.copytree(syn, tiny)
    rows = (syn / "tags.csv").read_text().splitlines(keepends=True)
    (tiny / "tags.csv").write_text(rows[0] + "".join(x for x in rows[1:] if x.startswith("t4,")))
    rows = (syn / "codas.csv").read_text().splitlines(keepends=True)
    wear = [x for x in rows[1:] if x.startswith("t4,") and x.split(",")[2] == "1"]
    (tiny / "codas.csv").write_text(rows[0] + "".join(x for x in rows[1:] if x.startswith("t4,") and x not in wear[1:]))
    e = R.run(tiny)["events"][0]
    i = mid(e, 600)
    for label, vals, want in (("one trip", None, (1, 0, 0, "INSUFFICIENT", "FROZEN RULE, all trips: 1 trips")),
                              ("one trip, flagged by a jump", "jump", (1, 0, 1, "INSUFFICIENT", "fast 0/1 away")),
                              ("one trip, undetermined (1 s of NaN lines)", ["NaN"] * 5,
                               (0, 1, 1, "INSUFFICIENT", "FROZEN RULE, all trips: 0 trips"))):
        f = tiny if vals is None else edit_depth(tiny, work / "synthetic-tiny-edit", {Path("depth/t4.csv"): edit(
            [(i, None if vals == "jump" else vals)])})
        res = R.run(f)
        outs = [run_cli(m, str(f)) for m in ("--inventory", "--score")]
        check(f"small set, {label}: both runs exit 0 without a traceback; trips scored, undetermined, flagged, verdict, "
              "printed", (all(cd == 0 and "Traceback" not in o for cd, o in outs), len(res["events"]),
                          len(res["undetermined"]), res["faults"]["flagged"], R.verdict(res["events"]),
                          want[4] in outs[1][1]), (True,) + want[:4] + (True,))


def main():
    ap = argparse.ArgumentParser()
    for k in ("--dialogues", "--retag", "--tags", "--work"):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    if Path(a.work).resolve().is_relative_to(HERE.parent.parent.resolve()):
        raise SystemExit("WORK_DIR must be outside the checkout")
    work = Path(a.work)

    expect = {
        "dev": {"trips": 45, "dates": 7, "fast": "19/20", "slower": "2/25", "sound": 42, "movement": 43},
        "later": {"trips": 14, "dates": 5, "fast": "9/9", "slower": "2/5", "sound": 12, "movement": 12,
                  "p": "0.02747", "verdict": "HELD"},
        "a1": {"trips": 18, "dates": 6, "fast": "9/9", "slower": "4/9", "sound": 14, "movement": 16,
               "p": "0.01471", "diff": "+0.556", "verdict": "WEAKENED"},
    }
    # one trip per shared descent: a1 is #876 review 2's published count; dev and later are regression pins
    expect_once = {"dev": (43, "17/18", "2/25", 40, 41, "HELD"), "later": (12, "7/7", "2/5", 10, 10, "HELD"),
                   "a1": (16, "7/7", "4/9", 12, 14, "WEAKENED")}
    folders = {}
    for which in ("dev", "later", "a1"):
        print(f"\n== {which}")
        folders[which] = convert(a, which)
        res = R.run(folders[which], allow_spent=True)
        ev = res["events"]
        got = counts(ev)
        for k, v in expect[which].items():
            check(f"{which} {k}", got[k], v)
        orig = original(a, which)
        ok, n1, n2 = same_trips(ev, orig)
        check(f"{which} trip by trip identical to w02_later.py ({n1} vs {n2} trips)", ok, True)
        check(f"{which} trips with missing depth, undetermined, without speed (none in public files)",
              (int(sum(e["gap"] for e in res["trips"])), len(res["undetermined"]),
               int(sum(e["speed"] != e["speed"] for e in ev))), (0, 0, 0))
        iso = res["isolated"]
        check(f"{which} isolated deep readings: tags, minutes added, trips reaching into them (sw134a in the later sets)",
              (iso["tags"], round(iso["added_min"]), iso["trips"]), (0, 0, 0) if which == "dev" else (1, 188, 0))
        f = res["faults"]
        check(f"{which} amendment 4 lines: tags with a shifted zero, trips with a depth jump, tags with one anywhere in "
              "the attachment window (file starts and #1927 faults), rows with a nan interval, pairs of tags on adjacent "
              "dates (not printed), of them sharing codas",
              (f["zero"], f["jump"], f["jump tags"], f["nan rows"], f["adjacent"], f["adjacent sharing"]),
              {"dev": (0, 0, 7, 0, 0, 0), "later": (0, 0, 4, 0, 2, 0), "a1": (0, 0, 5, 0, 2, 0)}[which])
        conds = dict(R.proposal(res))
        check(f"{which} amendment 5: flagged trips, verdict with them counted against the rule (as the frozen verdict), "
              "proposal condition",
              (f["flagged"], R.verdict(R.against(ev, res["undetermined"])),
               conds["HELD with flagged trips counted against the rule"]),
              {"dev": (0, "HELD", True), "later": (0, "HELD", True), "a1": (0, "WEAKENED", False)}[which])
        if which == "later":
            m = next(m for m in R.read_inputs(folders[which])[0] if m["tag"] == "sw134a")
            d = R.load_depth(R.read_depth(m["path"], "sw134a"), m["fs"], None)
            check("later sw134a attachment end with and without its spike (dive.md: 25,155 s and 13,875 s)",
                  (round(d["end"] / d["fs"]), round(d["trim"] / d["fs"])), (25155, 13875))
        o = counts(res["once"])
        pin = "" if which == "a1" else ", regression pin"
        check(f"{which} shared descents counted once (trips, fast, slower, sound, movement, verdict{pin})",
              (o["trips"], o["fast"], o["slower"], o["sound"], o["movement"], o["verdict"]), expect_once[which])
        if which != "dev":  # 30-min sensitivity of w02-later-plan.md line 28 (dev tags now also get the 60 s rule)
            mine = sorted(e["row"] for e in ev if e["tail_min"] >= 30)
            theirs = sorted(e["key"] for e in orig if e["tail_min"] >= 30)
            check(f"{which} trips whose window ends >= 30 min before the attachment end, same as w02_later.py",
                  (mine == theirs, len(mine)), (True, len(theirs)))
        if which == "later":
            check("later 30-min sensitivity verdict (w02_later.py --later: 14 events, HELD)",
                  (len([e for e in ev if e["tail_min"] >= 30]), R.verdict([e for e in ev if e["tail_min"] >= 30])),
                  (14, "HELD"))
            o = R.summary(res["once"])
            check("later one per shared descent p (regression pin)", f"{o[5]:.4f}", "0.0455")
        if which == "dev":
            exp, reach, total = R.exchange(ev)
            check("dev within-tag expectation", f"{exp:.2f}", "26.24")
            dis = [e for e in ev if e["fast"] != e["descending"]]
            check("dev disagreements (sound right, movement right)",
                  (len(dis), sum(e["fast"] == e["away"] for e in dis)), (5, 2))
            with open(HERE.parent / "dive-events.csv", newline="", encoding="utf-8") as fh:
                man = {int(r["dialogue_row"]): r for r in csv.DictReader(fh)}
            mine = {int(e["row"][1:]): e for e in ev}
            both = set(man) & set(mine)
            agree = sum(all(int(man[r][k]) == mine[r][k] for k in ("fast", "descending", "away")) for r in both)
            check("dev manifest rows (shared, identical decisions, only manifest, only selected)",
                  (len(both), agree, sorted(set(man) - set(mine)), sorted(set(mine) - set(man))),
                  (44, 44, [1553], [1550]))
            info = res["clock"]["info"]
            check("dev same-date pairs without a common clock (106a/b, 078a/b, 078b/c), trips on them",
                  (info["pairs with trips and no common clock"], info[R.LOOSE]), (3, 9))
        if which == "a1":
            sw103 = sorted(int(e["row"][1:]) for e in ev if e["tag"] == "sw103a")
            check("a1 sw103a S19A lines", sw103, [3092, 3120, 3173, 3189])
            offs = R.pair_offsets(res["calls"], [m["tag"] for m in res["meta"]],
                                  {m["tag"]: m["date"] for m in res["meta"]})
            check("a1 sw091a/b clock offset (review2: -2000.202 s)", f"{offs.get(('sw091a', 'sw091b')):+.3f}", "-2000.202")
            off = offs[("sw091a", "sw091b")]
            a91 = [e for e in ev if e["tag"] == "sw091a"]
            b91 = [e for e in ev if e["tag"] == "sw091b"]
            linked = sorted((x["row"], y["row"]) for x in a91 for y in b91 if abs((y["t5"] - off) - x["t5"]) <= 120)
            check("a1 the two shared 1 April descents of review2 (2645-2740, 2702-2765)",
                  linked, [("d2645", "d2740"), ("d2702", "d2765")])
            check("a1 linked trip pairs", res["links"]["linked trip pairs"], 2)
            kept = {e["row"] for e in res["once"]}
            dropped = sorted(e["row"] for e in ev if e["row"] not in kept)
            later = sorted(y["row"] if (y["t5"] - off) > x["t5"] else x["row"] for x in a91 for y in b91
                           if (x["row"], y["row"]) in linked)
            check("a1 one per shared descent drops the later trip of each 1 April pair", dropped, later)
            fa, fn, sa, sn, ok, p, diff = R.summary(res["once"])
            check("a1 one per shared descent p = review2 section 3 (0.0288)", f"{p:.4f}", "0.0288")

    print("\n== invariances (a1 and dev)")
    k = lambda f: sorted((e["row"], e["fast"], e["descending"], e["away"]) for e in R.run(f, allow_spent=True)["events"])
    sh = rewrite(folders["a1"], work / "a1-shifted", lambda r: dict(r, t0_s="3600.0"),
                 lambda r: dict(r, start_s=repr(float(r["start_s"]) + 3600.0)))
    check("a1 with every clock shifted by 3600 s and t0_s = 3600: same trips and decisions",
          k(folders["a1"]) == k(sh), True)
    rv = rewrite(folders["a1"], work / "a1-reversed", reverse=True)
    outs = [run_cli("--score", str(f), "--allow-spent")[1] for f in (folders["a1"], rv)]
    check("a1 with tags.csv and codas.csv rows reversed: same printout apart from hashes",
          no_hash_lines(outs[0]) == no_hash_lines(outs[1]), True)
    rec = rewrite(folders["dev"], work / "dev-recovery", lambda r: dict(r, release_s="10000000"))
    check("dev with release_s past the record end (a recovery time): the same 45 trips as with W02's flags",
          k(rec) == k(folders["dev"]), True)
    for label, o91 in (("correct", "2000.202"), ("one hour off", "5600.202")):
        ho = rewrite(folders["a1"], work / "a1-offsets",
                     lambda r: dict(r, clock_offset_s={"sw091a": "0", "sw091b": o91}.get(r["tag"], "")))
        res = R.run(ho, allow_spent=True)
        check(f"a1 holder offsets for sw091a/b {label}: disagreements, trips kept once",
              (res["clock"]["info"]["holder offsets disagree"], len(res["once"])),
              (0 if label == "correct" else 1, 16))

    print("\n== privacy and refusals")
    for mode in ("--score", "--inventory"):
        code, out = run_cli(mode, str(folders["a1"]), "--allow-spent")
        check(f"{mode} exit code", code, 0)
        if mode == "--score":  # readouts published in #876 (dive.md, review 2)
            for txt in ("Clopper-Pearson 95% 52.4% to 93.6%; always 'away' 13/18",
                        "disagreements 6, sound right 2, movement right 4",
                        "not descending: fast 2/2 away, slower 0/5 away",
                        "  descending: fast 7/7 away, slower 4/4 away",
                        "without D1 (2015): FAILED", "largest date 7/18 trips",
                        "shared descents counted once: 16 trips on 6 dates; fast 7/7 away, slower 4/9 away"):
                check(f"a1 printed readout '{txt.strip()}'", txt in out, True)
        res = R.run(folders["a1"], allow_spent=True)
        check(f"{mode} output holds no keys, clock times, depths or dates", leaks(out, res), [])
    code, out = run_cli("--inventory", str(folders["a1"]))
    check("spent dates refused without --allow-spent", (code != 0, "refused" in out), (True, True))
    code, out = run_cli("--score", str(folders["a1"]))
    check("spent dates refused in --score", (code != 0, "refused" in out, "FROZEN" in out), (True, True, False))
    src = (HERE / "w02_steward.py").read_text()
    writes = re.findall(r"open\([^)]*['\"][wax]b?['\"]|write_text|write_bytes|savetxt|to_csv|\.write\(", src)
    check("runner source has no file-writing call", writes, [])
    check("inventory prints no outcome field", "away" in src.split("def inventory")[1].split("def line")[0], False)

    print("\n== synthetic fresh data (2019)")
    syn = synthetic(work)
    code, out = run_cli("--inventory", str(syn))
    check("synthetic inventory runs", code, 0)
    print("\n".join("      " + x for x in out.splitlines() if x.startswith(("  D", "all trips", "plan request"))))
    code, out = run_cli("--score", str(syn))
    check("synthetic score runs (n_clicks written as 5.0)", code, 0)
    res = R.run(syn)
    c = counts(res["events"])
    check("synthetic trips (4 tags x 7 excursions)", c["trips"], 28)
    check("synthetic fast/slower", (c["fast"], c["slower"]), ("16/16", "0/12"))
    check("synthetic one trip per shared descent (t1 and t2 share 7)", len(res["once"]), 21)
    check("synthetic verdict and request", (R.verdict(res["events"]), R.request(res)[0]), ("HELD", True))
    check("synthetic score: every proposal condition the printout can show is met",
          "request met yes; all met" in out, True)
    fast = {id(e) for e in [e for e in res["events"] if e["fast"]][:6]}
    alt = dict(res, events=[e for e in res["events"] if id(e) not in fast],
               undetermined=[dict(e, away=None) for e in res["events"] if id(e) in fast])
    conds = dict(R.proposal(alt))
    check("proposal needs HELD with undetermined trips as away and as back (6 fast trips undetermined: "
          "verdict HELD, as back 10/16 against 0/12, sound 22/28)",
          (R.verdict(alt["events"]), R.verdict(alt["events"] + [dict(e, away=0) for e in alt["undetermined"]]),
           conds["verdict HELD"], conds["HELD with undetermined trips as away and as back"]),
          ("HELD", "WEAKENED", True, False))
    first = {id(e) for e in [e for e in res["events"] if e["fast"]][:14]}
    alt = dict(res, events=[dict(e, added=1) if id(e) in first else e for e in res["events"]])
    conds = dict(R.proposal(alt))
    check("proposal needs HELD without trips in time added by isolated deep readings (14 of 16 fast trips "
          "marked: verdict HELD, without them INSUFFICIENT)",
          (conds["verdict HELD"], conds["HELD without trips in time added by isolated deep readings"]), (True, False))
    alt = dict(res, events=[dict(e, jump=1) if id(e) in first else e for e in res["events"]])
    conds = dict(R.proposal(alt))
    check("proposal needs HELD without trips with a depth jump (amendment 4; the same 14 fast trips marked)",
          (conds["verdict HELD"], conds["HELD without trips with a depth jump"]), (True, False))
    check("synthetic output holds no keys, clock times, depths or dates", leaks(out, res), [])

    res = R.run(synthetic(work, "synthetic-offset", t2_offset=3700.0))
    check("synthetic with t2's offset one hour off: disagreement counted, coda estimate used",
          (res["clock"]["info"]["holder offsets disagree"], len(res["once"])), (1, 21))

    gp = synthetic(work, "synthetic-gap", gap=True)
    code, out = run_cli("--inventory", str(gp))
    check("gap: inventory counts the trip with missing depth, outcome-blind",
          (code, "missing depth: 1 of 27 trips" in out), (0, True))
    check("gap: inventory request counts trips without missing depth (19, a lower bound), and shows 20 with it",
          ("in their window): 19 trips on 3 dates, NOT met" in out,
           "with trips that have missing depth in their window: 20 trips" in out), (True, True))
    code, out = run_cli("--score", str(gp))
    res = R.run(gp)
    check("gap: one trip undetermined and excluded, never scored away",
          (len(res["undetermined"]), len(res["events"]), res["undetermined"][0]["fast"]), (1, 26, 0))
    check("gap: the request counts scored trips only (20 with shared descents counted once, 19 scored)",
          (len(res["once"]), len(res["once_scored"]),
           "scored trips only): 19 trips on 3 dates, NOT met" in out), (20, 19, True))
    check("gap: outcome-blind line without every trip with a gap",
          "without every trip with a gap (outcome-blind): 26 trips" in out, True)
    check("gap: bounds printed (undetermined set away and back)",
          ("with them away: 27 trips" in out and "slower 1/12 away" in out and "with them back: 27 trips" in out), True)
    check("gap: output holds no keys, clock times, depths or dates", leaks(out, res), [])

    sp = synthetic(work, "synthetic-spike", spike=True)
    outs = {mode: run_cli(mode, str(sp)) for mode in ("--inventory", "--score")}
    flag = [[x for x in o.splitlines() if x.startswith(("isolated deep readings", "  WARNING: such"))]
            for _, o in outs.values()]
    check("spike: a tag comes off mid-dive, spikes 75 min later; same warning in inventory and score",
          (flag[0] == flag[1], len(flag[0]), "on 1 tag(s), adding 75 min in total; 1 trips" in flag[0][0]),
          (True, 2, True))
    res = R.run(sp)
    out = outs["--score"][1]
    late = [e for e in res["events"] if e["added"]]
    check("spike: the frozen rule keeps the trip (slower opening, floating tag scored back) and the readout drops it",
          (len(res["events"]), [(e["fast"], e["away"]) for e in late],
           "reaches into time added by isolated deep readings (outcome-blind): 26 trips" in out), (27, [(0, 0)], True))
    check("spike: output holds no keys, clock times, depths or dates", leaks(out, res), [])
    rel = sum(600 + d * 60 for d in DURATIONS[:5]) + 600 + 120  # t4 came off 120 s into its sixth dive
    rf = rewrite(sp, work / "synthetic-spike-release", lambda r: dict(r, release_s=repr(float(rel))) if r["tag"] == "t4" else r)
    res = R.run(rf)
    check("spike: with release_s from tag records the window ends before the spike; no warning, trip gone",
          (res["isolated"]["tags"], len(res["events"])), (0, 26))

    un = synthetic(work, "synthetic-unaligned", extra=True)
    res = R.run(un)
    info = res["clock"]["info"]
    check("unaligned: t3 and t5 share a day with no offset; both kept, not linked",
          (len(res["events"]), info["pairs with trips and no common clock"], info[R.LOOSE],
           len(res["once"])), (35, 1, 14, 28))
    code, out = run_cli("--inventory", str(un))
    check("unaligned: inventory warns", "WARNING: 14 trips are on tags lacking a common clock" in out, True)
    ch = synthetic(work, "synthetic-chain", extra=True, chain=True)
    res = R.run(ch)
    info = res["clock"]["info"]
    check("chain: t3 and t5 share a common clock only through t6; their shared descents are linked",
          (len(res["events"]), info["pairs with trips and no common clock"], info[R.LOOSE], res["links"]["linked trip pairs"],
           len(res["once"])), (35, 0, 0, 14, 21))

    # plan amendment 7: a tag that never goes deeper than 10 m (E = 0), on the date of t1 and t2, with one wearer coda
    sh = rewrite(syn, work / "synthetic-shallow")
    with open(sh / "tags.csv", "a", newline="") as fh:
        csv.writer(fh).writerow(["t7", "2019-06-01", "depth/t7.csv", "5.0", "0", "", ""])
    (sh / "depth" / "t7.csv").write_text("depth_m\n" + "2.0\n" * 3000)
    with open(sh / "codas.csv", "a", newline="") as fh:
        csv.writer(fh).writerow(["t7", "c-shallow", "1", "100.0", "0.1 0.1 0.1 0.1", "5"])
    outs = [run_cli(mode, str(sh)) for mode in ("--inventory", "--score")]
    base, res = R.run(syn), R.run(sh)
    every = lambda r: sorted((e["tag"], e["row"], e["fast"], e["descending"], e["away"]) for e in r["trips"])
    bi, si = base["clock"]["info"], res["clock"]["info"]
    check("a tag never deeper than 10 m on the date of t1 and t2: both runs exit 0 without a traceback; it gives no trip; "
          "every trip with its outcome, the excluded rows and the counts with shared descents counted once are unchanged; "
          "the clock counts differ only by its 2 more same-date tag pairs (amendment 7, regression pin)",
          (all(cd == 0 and "Traceback" not in o for cd, o in outs), sum(e["tag"] == "t7" for e in res["trips"]),
           every(res) == every(base), res["excluded"] == base["excluded"],
           (len(res["once"]), len(res["once_scored"])) == (len(base["once"]), len(base["once_scored"])),
           {k: si[k] - bi[k] for k in set(si) | set(bi) if si[k] != bi[k]}),
          (True, 0, True, True, True, {"same-date tag pairs": 2}))
    ok = rewrite(syn, work / "synthetic-fs011", lambda r: dict(r, fs_hz="0.11") if r["tag"] == "t3" else r)
    outs = [run_cli(mode, str(ok)) for mode in ("--inventory", "--score")]
    check("fs_hz 0.11, just above the 0.1 Hz bound: read as 0.11, and both runs exit 0 without a traceback "
          "(amendment 7, regression pin)",
          ([m["fs"] for m in R.read_inputs(ok)[0] if m["tag"] == "t3"], [cd == 0 and "Traceback" not in o for cd, o in outs]),
          ([0.11], [True, True]))

    print("\n== bad inputs: a message, no traceback, no path")
    bad = rewrite(syn, work / "synthetic-bad", lambda r: dict(r, depth_file="depth/none.csv") if r["tag"] == "t3" else r)
    for label, folder, want in (
            ("missing depth file", bad, "depth file of tags.csv line 4: not found"),
            ("release_s under 60 s after t0_s", rewrite(syn, work / "synthetic-rel", lambda r: dict(r, release_s="30")),
             "release_s must be at least 60 s after t0_s"),
            ("n_clicks 5.5", rewrite(syn, work / "synthetic-n", None, lambda r: dict(r, n_clicks="5.5")),
             "n_clicks must be a whole number"),
            ("an interval inf (amendment 4)", rewrite(syn, work / "synthetic-inf", None,
                                                      lambda r: dict(r, ici_s=r["ici_s"] + " inf")),
             "ici_s must hold numbers"),
            ("a depth file whose only finite sample is its first (amendment 7, regression pin)",
             edit_depth(syn, work / "synthetic-first", {Path("depth/t3.csv"): lambda v: v[:1] + [""] * (len(v) - 1)}),
             "depth file of tags.csv line 4: a depth record has no finite sample after its first"),
            ("fs_hz 0.05, where a 5 s visit holds no sample (amendment 7, regression pin)",
             rewrite(syn, work / "synthetic-slow", lambda r: dict(r, fs_hz="0.05") if r["tag"] == "t3" else r),
             "tags.csv line 4: fs_hz must be above 0.1"),
            ("fs_hz exactly 0.1, where round(5 * 0.1) = 0 (amendment 7, regression pin)",
             rewrite(syn, work / "synthetic-slow01", lambda r: dict(r, fs_hz="0.1") if r["tag"] == "t3" else r),
             "tags.csv line 4: fs_hz must be above 0.1"),
            ("release_s inf (amendment 7, regression pin)",
             rewrite(syn, work / "synthetic-rel-inf", lambda r: dict(r, release_s="inf") if r["tag"] == "t3" else r),
             "tags.csv line 4: release_s must be finite"),
            ("t0_s inf (amendment 7, regression pin)",
             rewrite(syn, work / "synthetic-t0-inf", lambda r: dict(r, t0_s="inf") if r["tag"] == "t3" else r),
             "tags.csv line 4: t0_s must be finite"),
            ("clock_offset_s -inf (amendment 7, regression pin)",
             rewrite(syn, work / "synthetic-off-inf", lambda r: dict(r, clock_offset_s="-inf") if r["tag"] == "t1" else r),
             "tags.csv line 2: clock_offset_s must be finite")):
        code, out = run_cli("--inventory", str(folder))
        check(f"{label}: refused with a message", (code != 0, want in out, "Traceback" in out, str(work) in out),
              (True, True, False, False))
    short = work / "synthetic-short"
    rewrite(syn, short)
    (short / "tags.csv").write_text((short / "tags.csv").read_text() + "t9,2019-06-09\n")
    code, out = run_cli("--inventory", str(short))
    check("short tags.csv row: refused with a message", (code != 0, "wrong number of fields" in out, "Traceback" in out),
          (True, True, False))
    (short / "tags.csv").write_bytes((syn / "tags.csv").read_bytes())
    (short / "codas.csv").write_bytes((syn / "codas.csv").read_bytes() + "t1,c\xe9,0,1.0,0.1 0.1 0.1 0.1,\n".encode("latin-1"))
    code, out = run_cli("--inventory", str(short))
    check("codas.csv not UTF-8: refused with a message", (code != 0, "unreadable" in out, "Traceback" in out),
          (True, True, False))
    s06 = rewrite(syn, work / "synthetic-s06", lambda r: dict(r, tag="sw16_115a") if r["tag"] == "t3" else r,
                  lambda r: dict(r, tag="sw16_115a") if r["tag"] == "t3" else r)
    code, out = run_cli("--inventory", str(s06))
    check("a tag named like an S06 v2 deployment is refused", (code != 0, "refused" in out), (True, True))

    amendment4(work, folders, syn)
    amendment5(work, folders, syn)

    print(f"\n{f'ALL PASS ({CHECKS[0]} checks)' if not FAILS else f'{len(FAILS)} FAIL: ' + '; '.join(FAILS)}")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
