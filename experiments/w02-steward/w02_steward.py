"""W02 held test for data holders: the frozen W02 rule, run privately on unreleased tags.

Plan: experiments/w02-steward/plan.md, with amendments 1 to 7. The rule is
experiments/w02-later-plan.md as implemented by experiments/w02_later.py at the #876 merge
(26405685). The selection and scoring functions below are copied from that file. The plan
lists where they differ from it: "Which rule is frozen", amendment 2 (items 3, 4 and 9),
amendment 4 (item 4) and amendment 7.

    python3 -I w02_steward.py --inventory INPUT_DIR   # outcome-blind trip counts, run as often as needed
    python3 -I w02_steward.py --score INPUT_DIR       # once: aggregate counts and the verdict

INPUT_DIR holds tags.csv, codas.csv and one depth file per tag (schema in README.md).
The script prints aggregates only. It writes no file and has no option to print trips,
times, depths, tag keys, coda keys, locations or identities. Python 3.9+, NumPy, SciPy;
no network. Install NumPy and SciPy in a virtual environment: -I ignores pip --user installs.
"""
import argparse
import csv
import datetime
import hashlib
import math
import platform
import re
import sys
from collections import defaultdict, Counter
from math import comb
from pathlib import Path

import numpy as np
import scipy
from scipy.ndimage import median_filter
from scipy.stats import beta, fisher_exact

RULE = "experiments/w02_later.py at the #876 merge (26405685)"
SUBSTITUTE = True  # amendment 1 of w02-later-plan.md (as in w02_later.py)
# The 14 dates of S06 v2, the S01 dialogue table and S19A; all already scored for W02 or F04 (plan, "Which tags qualify").
SPENT_DATES = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26",
               "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10", "2016-04-12", "2016-04-24",
               "2016-05-12", "2016-05-13"}
# The 27 S06 v2 prh deployments.
S06_V2 = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061a", "sw061b", "sw061c",
          "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b", "sw090c", "sw091a", "sw091b",
          "sw097a", "sw100a", "sw100b", "sw103a", "sw115a", "sw115b", "sw133a", "sw133b", "sw134a"}
# Plan, "How large a run must be": trips with shared descents counted once, on 3 or more dates.
REQUEST_TRIPS, REQUEST_DATES = 20, 3
# Shared descent: fifth clicks within 120 s on a common clock, the link of #876's post hoc
# review script (w02_later_review2.py, section 3). Reported beside the verdict (amendment 2).
SHARED_S = 120.0
OFFSET_TOL_S = 2.0  # a holder offset further than this from the coda estimate is a disagreement
SALT_TAG = b"W02 trip-table salt\n"
LOOSE = "trips on tags lacking a common clock with another tag of their date that has trips"
# Plan amendment 3, a warning only: a tag's last readings deeper than 10 m are isolated if they span
# under 60 s and the reading deeper than 10 m before them is 20 min or more earlier.
ISOLATED_SPAN_S, ISOLATED_QUIET_S = 60.0, 1200.0
# Plan amendment 4, warnings only (outcome-blind): a tag whose shallowest 1% of smoothed readings in its record
# reads deeper than ZERO_DEEPER_M or shallower than -ZERO_SHALLOWER_M (a shifted zero; depth is positive downwards,
# and amendment 5 changed this wording, not the bounds), and a trip whose 1,205 s window holds a change of smoothed
# depth faster than JUMP_MPS over round(fs) samples, about 1 s (a pressure fault inside a dive; at 2 Hz or below the
# median window is one sample, so "smoothed" is the raw depth there). The hash of tags.csv is salted.
ZERO_DEEPER_M, ZERO_SHALLOWER_M, JUMP_MPS = 1.0, 3.0, 10.0
SALT_TAGS = b"W02 tags.csv salt\n"
# Plan amendment 5: a trip is flagged if its 1,205 s window holds a depth jump or a missing sample, or reaches into time
# added by isolated deep readings. A proposal needs HELD with every flagged trip counted against the rule (fast as back,
# slower as away): leaving a faulty trip out may leave out a counterexample, and a fault whose edges are missing can
# escape the jump count.


# ------------------------------------------------------------------ input reading (new)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def num(x, what):
    x = x.strip()
    if x in ("", "nan", "NaN", "NA", "na"):
        return math.nan
    try:
        return float(x)
    except ValueError:
        raise SystemExit(f"{what}: not a number") from None


def s06_name(tag):
    m = re.fullmatch(r"sw(?:1[4-6]_?)?(\d{3}[a-z])", tag.strip().lower())
    return m is not None and "sw" + m.group(1) in S06_V2


def csv_rows(path, name, required):
    """Rows of a UTF-8 CSV file with their line numbers. Errors name the file, never its path."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            rd = csv.DictReader(fh)
            miss = set(required) - set(rd.fieldnames or [])
            if miss:
                raise SystemExit(f"{name}: missing columns {sorted(miss)}")
            out = []
            for r in rd:
                if None in r or any(v is None for v in r.values()):
                    raise SystemExit(f"{name} line {rd.line_num}: wrong number of fields")
                out.append((rd.line_num, r))
            return out
    except FileNotFoundError:
        raise SystemExit(f"{name}: not found in the input folder") from None
    except (OSError, UnicodeDecodeError, csv.Error) as x:
        raise SystemExit(f"{name}: unreadable ({type(x).__name__}); it must be a UTF-8 CSV file") from None


def read_inputs(folder):
    folder = Path(folder)
    files = {"tags.csv": folder / "tags.csv", "codas.csv": folder / "codas.csv"}
    meta = []
    for k, r in csv_rows(files["tags.csv"], "tags.csv", ("tag", "date", "depth_file", "fs_hz")):
        try:
            date = datetime.date.fromisoformat(r["date"].strip()).isoformat()
        except ValueError:
            raise SystemExit(f"tags.csv line {k}: date must be YYYY-MM-DD") from None
        fs = num(r["fs_hz"], f"tags.csv line {k} fs_hz")
        if not (fs > 0 and math.isfinite(fs)):
            raise SystemExit(f"tags.csv line {k}: fs_hz must be positive")
        if round(5 * fs) < 1:  # plan amendment 7: a 5 s visit must hold at least one sample
            raise SystemExit(f"tags.csv line {k}: fs_hz must be above 0.1")
        t0 = num(r.get("t0_s") or "0", f"tags.csv line {k} t0_s")
        t0 = 0.0 if math.isnan(t0) else t0
        rel = num(r.get("release_s") or "", f"tags.csv line {k} release_s")
        off = num(r.get("clock_offset_s") or "", f"tags.csv line {k} clock_offset_s")
        for name, x in (("t0_s", t0), ("release_s", rel), ("clock_offset_s", off)):  # plan amendment 7
            if math.isinf(x):
                raise SystemExit(f"tags.csv line {k}: {name} must be finite")
        if not math.isnan(rel) and rel - t0 < 60:
            raise SystemExit(f"tags.csv line {k}: release_s must be at least 60 s after t0_s")
        if not r["depth_file"].strip():
            raise SystemExit(f"tags.csv line {k}: depth_file missing")
        meta.append({"tag": r["tag"].strip(), "date": date, "fs": fs, "t0": t0, "line": k,
                     "release": None if math.isnan(rel) else rel, "offset": None if math.isnan(off) else off,
                     "path": folder / r["depth_file"].strip()})
    keys = [m["tag"] for m in meta]
    if len(set(keys)) != len(keys) or "" in keys:
        raise SystemExit("tags.csv: tag keys must be unique and non-empty")
    for m in meta:
        files[f"depth:{m['tag']}"] = m["path"]
    calls, seen = defaultdict(list), set()
    for k, r in csv_rows(files["codas.csv"], "codas.csv", ("tag", "coda_id", "wearer", "start_s", "ici_s")):
        tag = r["tag"].strip()
        if tag not in keys:
            raise SystemExit(f"codas.csv line {k}: tag not in tags.csv")
        cid = r["coda_id"].strip()
        if not cid or cid in seen:
            raise SystemExit(f"codas.csv line {k}: coda_id must be unique and non-empty")
        seen.add(cid)
        w = r["wearer"].strip()
        if w not in ("1", "0", ""):
            raise SystemExit(f"codas.csv line {k}: wearer must be 1, 0 or blank")
        ici = [num(x, f"codas.csv line {k} ici_s") for x in r["ici_s"].split()]
        if any(math.isinf(x) for x in ici):  # plan amendment 4
            raise SystemExit(f"codas.csv line {k}: ici_s must hold numbers (nan for a missing interval)")
        nc = num(r.get("n_clicks") or "", f"codas.csv line {k} n_clicks")
        if math.isnan(nc):
            n = len(ici) + 1
        elif not math.isfinite(nc) or nc != int(nc) or nc < 1:
            raise SystemExit(f"codas.csv line {k}: n_clicks must be a whole number")
        else:
            n = int(nc)  # "5" and "5.0" both read as 5
        t = num(r["start_s"], f"codas.csv line {k} start_s")
        if not math.isfinite(t):
            raise SystemExit(f"codas.csv line {k}: start_s missing")
        calls[tag].append({"row": cid, "ord": k, "tag": tag, "t": t, "n": n, "ici": ici,
                           "whale": "1" if w == "1" else "0", "end": t + sum(ici)})
    for v in calls.values():
        v.sort(key=lambda c: (c["t"], c["ord"]))
    return meta, calls, files


def read_depth(path, where):
    vals = []
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            rd = csv.reader(fh)
            head = next(rd, None)
            if not head or head[0].strip() != "depth_m":
                raise SystemExit(f"{where}: first line must be the header depth_m")
            for k, r in enumerate(rd, start=2):
                vals.append(num(r[0] if r else "", f"{where}, line {k}"))
    except FileNotFoundError:
        raise SystemExit(f"{where}: not found") from None
    except (OSError, UnicodeDecodeError, csv.Error) as x:
        raise SystemExit(f"{where}: unreadable ({type(x).__name__}); it must be a UTF-8 CSV file") from None
    vals = np.array(vals, float)
    if len(vals) < 2 or not np.isfinite(vals).any():
        raise SystemExit(f"{where}: no depth samples")
    return vals


# ------------------------------------------------------------------ frozen rule (copied from w02_later.py)

def load_depth(raw, fs, release):
    """w02_later.load_depth, with plan amendment 2: if a release (detachment) time is given the
    record stops 30 s before it (dev path), and the 60 s rule below now applies in every case."""
    raw = np.asarray(raw, float).copy()
    if release is not None:
        raw = raw[:round(fs * (release - 30))]
    if len(raw) < 2:
        raise SystemExit("a depth record has no samples before its release time")
    raw[0] = raw[1]
    if not np.isfinite(raw).any():  # plan amendment 7: checked after sample 0 is replaced
        raise SystemExit("a depth record has no finite sample after its first")
    w = 2 * round(0.25 * fs) + 1  # 5 samples at 10 Hz, as in dive.py
    good = np.isfinite(raw)
    filled = np.where(good, raw, np.interp(np.arange(len(raw)), np.flatnonzero(good), raw[good]))
    depth = np.roll(median_filter(filled, w, mode="nearest"), w // 2)
    depth[:w - 1] = np.nan
    depth[~good] = np.nan
    # attachment window: 60 s after the last sample deeper than 10 m
    deep = np.flatnonzero(depth > 10)
    end = min(len(depth), int(deep[-1]) + round(60 * fs) + 1) if len(deep) else 0
    # Plan amendment 3: where the window would end without isolated last deep readings (a pressure
    # spike after the tag came off). Reported only; the frozen end above is kept.
    trim, isolated = end, 0
    if len(deep):
        cut = np.flatnonzero(np.diff(deep) >= ISOLATED_QUIET_S * fs)
        first, last = np.r_[deep[0], deep[cut + 1]], np.r_[deep[cut], deep[-1]]
        k = len(first)
        while k > 1 and last[k - 1] - first[k - 1] < ISOLATED_SPAN_S * fs:
            k -= 1
        isolated = len(first) - k
        if isolated:
            trim = min(len(depth), int(last[k - 1]) + round(60 * fs) + 1)
    # Plan amendment 4: the shallowest 1% of the smoothed readings of the record (the attachment window alone can
    # hold too little surface time: sw115b's has 1.2%). Reported only.
    seen = depth[np.isfinite(depth)]
    q01 = float(np.quantile(seen, 0.01)) if len(seen) else math.nan
    lag, win = max(1, round(fs)), depth[:end]  # plan amendment 4: a depth jump anywhere in the attachment window
    jumps = bool(np.any(np.abs(win[lag:] - win[:-lag]) > JUMP_MPS * lag / fs)) if end > lag else False
    return {"fs": fs, "depth": depth, "end": end, "trim": trim, "isolated": isolated, "q01": q01, "jumps": jumps}


def same(a, b, tol=0.003):
    return a["n"] == b["n"] and all(abs(x - y) <= tol for x, y in zip(a["ici"][:4], b["ici"][:4]))


def duplicates(calls, tags, dates):
    dup = set()
    for x in tags:
        for y in tags:
            if x >= y or dates.get(x) != dates.get(y) or not calls.get(x) or not calls.get(y):
                continue
            dts = np.array([b["t"] - a["t"] for a in calls[x] for b in calls[y]
                            if a["n"] >= 5 and same(a, b)])
            if len(dts) < 5:
                continue
            bins = np.floor(dts / 2.0)
            vals, cnt = np.unique(bins, return_counts=True)
            centre = (vals[np.argmax(cnt)] + 0.5) * 2.0
            near = dts[np.abs(dts - centre) <= 1.0]
            if len(near) < 5:
                continue
            off = float(np.median(near))
            for a in calls[x]:
                if a["whale"] != "1" or a["n"] < 5:
                    continue
                for b in calls[y]:
                    if b["whale"] == "1" and abs(b["t"] - a["t"] - off) <= 2 and same(a, b):
                        dup.add(a["row"])
                        dup.add(b["row"])
    return dup


def conflicts(calls):
    """Amendment 2: a wearer row with a click within 1 ms of a click of ANY other row on its tag."""
    def clicks(c):
        return c["t"] + np.concatenate([[0.0], np.cumsum(c["ici"])])

    bad = set()
    for v in calls.values():
        for c in v:
            if c["whale"] != "1":
                continue
            kc = clicks(c)
            for o in v:
                if o is c or abs(o["t"] - c["t"]) > 30:
                    continue
                # plan amendment 4: clicks after a nan interval have no known time and are skipped; np.min,
                # as in w02_later.py, returned nan for such a pair and missed every conflict in it
                if np.any(np.abs(kc[:, None] - clicks(o)[None, :]) <= 0.001):
                    bad.add(c["row"])
                    break
    return bad


def events(calls, deps, tags, dates, excluded, outcomes=True):
    """w02_later.events. With outcomes=False the 1,200 s outcome is not computed (inventory).
    Plan amendment 2: a trip with a missing depth sample in its 1,205 s window and no observed
    visit gets away = None (undetermined); "gap" marks any missing sample in that window.
    Plan amendment 3: "added" marks a window that reaches into time added by isolated deep readings.
    Plan amendment 4: "jump" marks a window with a change of smoothed depth faster than JUMP_MPS over 1 s."""
    out, log = [], defaultdict(int)
    for tag in tags:
        rec = deps[tag]
        fs, depth, end, t0, trim = rec["fs"], rec["depth"], rec["end"], rec["t0"], rec["trim"]
        L5, H, cov = round(5 * fs), round(1200 * fs), round(1205 * fs)
        near = np.nan_to_num(depth[:end], nan=99.0) <= 10  # a visit is seen only on observed samples
        # plan amendment 7: a window shorter than a visit (or empty, E = 0) holds no visit
        vis = (np.convolve(near.astype(int), np.ones(L5, int), "valid") == L5) if end >= L5 else np.zeros(0, bool)
        vstart = np.flatnonzero(vis)
        taken_excursion = set()
        for c in calls.get(tag, []):
            if c["whale"] != "1" or c["n"] < 5:
                continue
            span = sum(c["ici"][:4])
            if len(c["ici"]) < 4 or not math.isfinite(span):  # plan step 3: four first gaps finite
                log["wearer row without four finite gaps"] += 1
                continue
            fifth = math.floor(fs * (c["t"] + span - t0))
            if fifth < 0 or fifth >= end or not np.isfinite(depth[fifth]) or depth[fifth] <= 10:
                continue
            exc = int(np.searchsorted(vstart, fifth))  # number of visit starts before the fifth click
            if exc in taken_excursion:
                continue
            if c["row"] in excluded:
                log["eligible call excluded (duplicate or conflict)"] += 1
                if not SUBSTITUTE:
                    taken_excursion.add(exc)
                continue
            taken_excursion.add(exc)
            if fifth + cov > end:
                log["first call without 1205 s coverage"] += 1
                continue
            i6, i1 = round((c["t"] - 6 - t0) * fs), round((c["t"] - 1 - t0) * fs)
            speed = (depth[i1] - depth[i6]) / 5 if i6 >= 0 else math.nan
            lag, seg = max(1, round(fs)), depth[fifth:fifth + cov]  # plan amendment 4 (nan pairs never count)
            jump = int(np.any(np.abs(seg[lag:] - seg[:-lag]) > JUMP_MPS * lag / fs))
            e = {"date": dates.get(tag, "?"), "tag": tag, "row": c["row"], "span": span,
                 "z5": float(depth[fifth]), "speed": speed, "fast": int(span < 0.5),
                 "descending": int(speed >= 0.9), "t5": c["t"] + span,
                 "gap": int(not np.isfinite(depth[fifth:fifth + cov]).all()), "added": int(fifth + cov > trim),
                 "jump": jump,
                 "tail_min": (end - fifth - cov) / fs / 60}
            if outcomes:
                ahead = vstart[(vstart >= fifth) & (vstart < fifth + H)]
                nxt = vstart[vstart >= fifth]
                e["away"] = int(len(ahead) == 0)
                e["return_min"] = (nxt[0] - fifth) / fs / 60 if len(nxt) else math.nan
                if e["away"] and e["gap"]:
                    e["away"] = None  # no surfacing seen, but one could hide in the gap
            out.append(e)
    return out, log


def summary(ev):
    fa = sum(e["away"] for e in ev if e["fast"])
    fn = sum(e["fast"] for e in ev)
    sa = sum(e["away"] for e in ev if not e["fast"])
    sn = len(ev) - fn
    correct = sum(e["fast"] == e["away"] for e in ev)
    p = fisher_exact([[fa, fn - fa], [sa, sn - sa]], alternative="greater")[1] if fn and sn else math.nan
    diff = (fa / fn if fn else math.nan) - (sa / sn if sn else math.nan)
    return fa, fn, sa, sn, correct, p, diff


def verdict(ev):
    fa, fn, sa, sn, correct, p, diff = summary(ev)
    if len(ev) < 10 or fn < 3 or sn < 3 or len({e["date"] for e in ev}) < 3:
        return "INSUFFICIENT"
    if diff >= 0.5 and correct >= 0.8 * len(ev) and p <= 0.05:
        return "HELD"
    if diff < 0.25 or p > 0.20:
        return "FAILED"
    return "WEAKENED"


def exchange(rows):
    """dive.report: exact within-tag exchange distribution of correct sound forecasts."""
    distribution = Counter({0: 1})
    for tag in sorted({r["tag"] for r in rows}):
        group = [r for r in rows if r["tag"] == tag]
        n = len(group)
        fast = sum(r["fast"] for r in group)
        away = sum(r["away"] for r in group)
        ways = Counter()
        for both in range(max(0, away + fast - n), min(fast, away) + 1):
            ways[n - fast - away + 2 * both] = comb(away, both) * comb(n - away, fast - both)
        updated = Counter()
        for a, x in distribution.items():
            for b, y in ways.items():
                updated[a + b] += x * y
        distribution = updated
    total = sum(distribution.values())
    expected = sum(k * v for k, v in distribution.items()) / total
    sound = sum(r["fast"] == r["away"] for r in rows)
    reach = sum(v for k, v in distribution.items() if k >= sound)
    return expected, reach, total


# ------------------------------------------------------------------ shared descents (reported, plan amendment 2)

def pair_offsets(calls, tags, dates):
    """Clock offset t_y - t_x per same-date tag pair (x < y), estimated exactly as in duplicates()."""
    offs = {}
    for x in tags:
        for y in tags:
            if x >= y or dates.get(x) != dates.get(y) or not calls.get(x) or not calls.get(y):
                continue
            dts = np.array([b["t"] - a["t"] for a in calls[x] for b in calls[y]
                            if a["n"] >= 5 and same(a, b)])
            if len(dts) < 5:
                continue
            bins = np.floor(dts / 2.0)
            vals, cnt = np.unique(bins, return_counts=True)
            centre = (vals[np.argmax(cnt)] + 0.5) * 2.0
            near = dts[np.abs(dts - centre) <= 1.0]
            if len(near) >= 5:
                offs[(x, y)] = float(np.median(near))
    return offs


def clocks(meta, offs, trips):
    """Common clocks per date. For each same-date tag pair the offset is the coda estimate of the
    duplicate screen if there is one, otherwise the holder's offsets (common = tag clock + offset,
    so t_y - t_x = offset_x - offset_y). Tags joined by offsets, directly or through other tags of
    the date, form one clock group. Tags are visited in sorted key order, never file order."""
    hold = {m["tag"]: m["offset"] for m in meta}
    has = Counter(e["tag"] for e in trips)
    bydate = defaultdict(list)
    for m in meta:
        bydate[m["date"]].append(m["tag"])
    pair, info = {}, Counter()
    for tl in bydate.values():
        tl = sorted(tl)
        for i, x in enumerate(tl):
            for y in tl[i + 1:]:
                info["same-date tag pairs"] += 1
                est = offs.get((x, y))
                hol = hold[x] - hold[y] if hold[x] is not None and hold[y] is not None else None
                if est is not None:
                    pair[(x, y)] = est
                    info["by shared codas"] += 1
                    if hol is not None and abs(hol - est) > OFFSET_TOL_S:
                        info["holder offsets disagree"] += 1
                elif hol is not None:
                    pair[(x, y)] = hol
                    info["by holder offsets only"] += 1
    shift, group = {}, {}  # common time of a tag-clock time t on tag y = t - shift[y]
    for tl in bydate.values():
        for s in sorted(tl):
            if s in shift:
                continue
            shift[s], group[s], todo = 0.0, s, [s]
            while todo:
                x = todo.pop(0)
                for y in sorted(tl):
                    if y in shift:
                        continue
                    if (x, y) in pair:
                        shift[y] = shift[x] + pair[(x, y)]
                    elif (y, x) in pair:
                        shift[y] = shift[x] - pair[(y, x)]
                    else:
                        continue
                    group[y] = s
                    todo.append(y)
    loose = set()
    for tl in bydate.values():
        tl = sorted(t for t in tl if has[t])
        for i, x in enumerate(tl):
            for y in tl[i + 1:]:
                if group[x] != group[y]:
                    info["pairs with trips and no common clock"] += 1
                    loose |= {x, y}
    info[LOOSE] = sum(has[t] for t in loose)
    return {"pair": pair, "shift": shift, "group": group, "info": info}


def shared_once(trips, clock, use=None):
    """One trip per shared descent. Trips on two tags of one clock group whose fifth clicks lie within
    120 s on the common clock are linked (offset of the pair if it has one, else through the group),
    chains are joined, and the earliest trip of each chain on the common clock is kept (on an exact
    tie, the smaller SHA-256 of the coda key). Tags in different clock groups are never linked and
    never dropped. Independent of the order of input rows. Plan amendment 3: with `use`, chains are
    still built from all trips, but only trips for which use(trip) is true can be kept, and a chain
    without one counts no trip (the score: scored trips; the inventory: trips without a gap)."""
    parent = list(range(len(trips)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    by_tag = defaultdict(list)
    for i, e in enumerate(trips):
        by_tag[e["tag"]].append(i)
    group, shift, pair = clock["group"], clock["shift"], clock["pair"]
    links = overlap = 0
    tags = sorted(by_tag)
    for a, x in enumerate(tags):
        for y in tags[a + 1:]:
            if group.get(x) is None or group.get(x) != group.get(y):
                continue
            off = pair.get((x, y), shift[y] - shift[x])  # t_y - t_x for one instant
            for i in by_tag[x]:
                for j in by_tag[y]:
                    sep = abs((trips[j]["t5"] - off) - trips[i]["t5"])
                    if sep <= SHARED_S:
                        links += 1
                        parent[find(j)] = find(i)
                    elif sep < 1200:
                        overlap += 1
    groups = defaultdict(list)
    for i in range(len(trips)):
        groups[find(i)].append(i)

    def key(i):
        e = trips[i]
        return e["t5"] - shift[e["tag"]], hashlib.sha256(e["row"].encode()).hexdigest()

    usable = ([i for i in g if use is None or use(trips[i])] for g in groups.values())
    keep = sorted(min(m, key=key) for m in usable if m)
    return [trips[i] for i in keep], {"linked trip pairs": links, "other pairs with overlapping windows": overlap}


# ------------------------------------------------------------------ run

def run(folder, allow_spent=False, outcomes=True):
    meta, calls, files = read_inputs(folder)
    spent = [m for m in meta if m["date"] in SPENT_DATES or s06_name(m["tag"])]
    if spent and not allow_spent:
        raise SystemExit(f"refused: {len(spent)} tag(s) on a spent date or named like an S06 v2 deployment "
                         "(plan, 'Which tags qualify'). Remove them; nothing was computed.")
    tags = [m["tag"] for m in meta]
    dates = {m["tag"]: m["date"] for m in meta}
    deps = {}
    for m in meta:
        raw = read_depth(m["path"], f"depth file of tags.csv line {m['line']}")
        try:
            d = load_depth(raw, m["fs"], None if m["release"] is None else m["release"] - m["t0"])
        except SystemExit as x:  # plan amendment 7: name the input file and line, never its path
            raise SystemExit(f"depth file of tags.csv line {m['line']}: {x}") from None
        d["t0"] = m["t0"]
        deps[m["tag"]] = d
    excluded = duplicates(calls, tags, dates) | conflicts(calls)
    trips, log = events(calls, deps, tags, dates, excluded, outcomes)
    clock = clocks(meta, pair_offsets(calls, tags, dates), trips)
    once, links = shared_once(trips, clock)
    clean, _ = shared_once(trips, clock, lambda e: not e["gap"])
    scored = shared_once(trips, clock, lambda e: e["away"] is not None)[0] if outcomes else None
    iso = [d for d in deps.values() if d["isolated"]]
    isolated = {"tags": len(iso), "added_min": sum((d["end"] - d["trim"]) / d["fs"] for d in iso) / 60,
                "trips": sum(e["added"] for e in trips)}
    hashes = {k: sha(p) for k, p in files.items()}
    salt = hashlib.sha256(SALT_TAG)
    for k in sorted(hashes, key=lambda k: hashes[k]):
        salt.update(Path(files[k]).read_bytes())
    # Plan amendment 4: a short tags.csv could be guessed from its plain hash, so the printed hash is salted
    # with the trip-table salt (a hash of every input file); anyone holding the inputs can recompute it.
    shown = dict(hashes, **{"tags.csv": hashlib.sha256(SALT_TAGS + salt.digest() +
                                                        Path(files["tags.csv"]).read_bytes()).hexdigest()})
    day = {t: datetime.date.fromisoformat(dates[t]) for t in tags}
    adjacent = [(x, y) for x in sorted(tags) for y in sorted(tags) if x < y and abs((day[x] - day[y]).days) == 1]
    faults = {"zero": sum(d["q01"] > ZERO_DEEPER_M or d["q01"] < -ZERO_SHALLOWER_M for d in deps.values()),
              "tags": len(deps), "jump": sum(e["jump"] for e in trips), "jump tags": sum(d["jumps"] for d in deps.values()),
              "nan rows": sum(any(math.isnan(x) for x in c["ici"]) for v in calls.values() for c in v),
              "adjacent": len(adjacent),  # not printed: it would show that some dates are consecutive
              "adjacent sharing": sum(bool(pair_offsets(calls, [x, y], {x: "", y: ""})) for x, y in adjacent),
              "flagged": sum(flagged(e) for e in trips)}  # plan amendment 5
    ev = [e for e in trips if not outcomes or e["away"] is not None]
    und = [e for e in trips if outcomes and e["away"] is None]
    return {"meta": meta, "trips": trips, "events": ev, "undetermined": und, "once": once, "links": links,
            "once_clean": clean, "once_scored": scored, "isolated": isolated, "outcomes": outcomes,
            "clock": clock, "log": log, "hashes": shown, "salt": salt.digest(), "spent": len(spent), "faults": faults,
            "calls": calls, "excluded": excluded}


def labels(meta):
    ds = sorted({m["date"] for m in meta})
    return {d: f"D{i + 1} ({d[:4]})" for i, d in enumerate(ds)}


def commit(res, rows):
    return hashlib.sha256(res["salt"] + "\n".join(sorted(rows)).encode()).hexdigest()


def request(res):
    """Plan amendment 3: the score counts scored trips only. The inventory cannot tell which trips the
    score will leave undetermined, so it counts trips without a gap in their window; undetermined trips
    all have one, so the score's count is never below the inventory's."""
    once = res["once_scored"] if res["outcomes"] else res["once_clean"]
    nd = len({e["date"] for e in once})
    ok = len(once) >= REQUEST_TRIPS and nd >= REQUEST_DATES
    what = "scored trips only" if res["outcomes"] else "trips without missing depth in their window"
    text = (f"plan request ({REQUEST_TRIPS} trips with shared descents counted once, on {REQUEST_DATES} or more "
            f"dates; {what}): {len(once)} trips on {nd} dates, {'met' if ok else 'NOT met (below the planned size)'}")
    if not res["outcomes"] and len(res["once"]) != len(once):
        text += (f"\n  with trips that have missing depth in their window: {len(res['once'])} trips; the score "
                 "counts those of them it can score")
    return ok, text


def flagged(e):
    """Plan amendment 5: a trip whose 1,205 s window holds a depth jump or a missing sample, or reaches into added time."""
    return bool(e["jump"] or e["gap"] or e["added"])


def against(ev, und):
    """Plan amendment 5: every flagged trip counted as a wrong forecast, fast as back and slower as away. Undetermined
    trips all have a missing sample in their window, so they are flagged and counted in the same way."""
    return [dict(e, away=1 - e["fast"]) if flagged(e) else e for e in ev] + [dict(e, away=1 - e["fast"]) for e in und]


def proposal(res):
    """Plan amendments 3 to 5: the conditions for proposing found -> held that the score printout can show.
    The posted inventory and the second analyst are checked outside the script."""
    ev, und = res["events"], res["undetermined"]

    def held(v):
        return verdict(v) == "HELD"

    return [("fresh dates", not res["spent"]),
            ("verdict HELD", held(ev)),
            ("HELD with undetermined trips as away and as back",
             held(ev + [dict(e, away=1) for e in und]) and held(ev + [dict(e, away=0) for e in und])),
            ("HELD without trips in time added by isolated deep readings", held([e for e in ev if not e["added"]])),
            ("HELD without trips with a depth jump", held([e for e in ev if not e["jump"]])),  # plan amendment 4
            ("HELD with flagged trips counted against the rule", held(against(ev, und))),  # plan amendment 5
            ("shared descents counted once HELD", held(res["once_scored"])),
            ("request met", request(res)[0])]


def header(res, mode):
    me = Path(__file__).resolve()
    print(f"W02 holder run · {mode} · rule {RULE}")
    print(f"runner sha256 {sha(me)} · Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__}")
    meta = res["meta"]
    print(f"inputs: {len(meta)} tags on {len({m['date'] for m in meta})} dates; "
          f"years {', '.join(sorted({m['date'][:4] for m in meta}))}")
    hs = res["hashes"]
    print(f"  tags.csv  {hs['tags.csv']} (salted with a hash of all inputs; plan amendment 4)")
    print(f"  codas.csv {hs['codas.csv']}")
    for i, h in enumerate(sorted(v for k, v in hs.items() if k.startswith("depth:"))):
        print(f"  depth file {i + 1}: {h}")
    digest = hashlib.sha256("\n".join(sorted(hs.values())).encode()).hexdigest()
    print(f"  inputs digest {digest}")
    if res["spent"]:
        print(f"SPENT DATES: {res['spent']} tag(s) are on already-scored dates. This is a replay, NOT a held test.")
    else:
        print("fresh-date check: 0 tags on the 14 spent dates or named like an S06 v2 deployment")
    nwear = sum(c["whale"] == "1" for v in res["calls"].values() for c in v)
    nother = sum(c["whale"] != "1" for v in res["calls"].values() for c in v)
    print(f"codas: {nwear} wearer rows, {nother} other or unattributed rows; "
          f"{len(res['excluded'])} rows excluded by the duplicate and click-conflict screens")
    f = res["faults"]
    print(f"coda rows with a missing interval (nan; plan amendment 4): {f['nan rows']}")
    if f["nan rows"]:
        print("  WARNING: the click-conflict screen cannot test the clicks after a missing interval, whose times are "
              "unknown, so conflicts there are missed. Give every interval you can measure.")
    print("selection: " + ("; ".join(f"{k} {v}" for k, v in sorted(res["log"].items())) or "no exclusions"))
    c = res["clock"]["info"]
    print(f"clock offsets: {c['same-date tag pairs']} same-date tag pairs; {c['by shared codas']} aligned by shared "
          f"codas, {c['by holder offsets only']} by holder offsets only; holder offsets disagree with the coda "
          f"estimate (> {OFFSET_TOL_S:g} s, coda estimate used) on {c['holder offsets disagree']}; "
          f"same-date pairs of tags with trips and no common clock {c['pairs with trips and no common clock']}")
    if c["pairs with trips and no common clock"]:
        print(f"  WARNING: {c[LOOSE]} trips are on tags lacking a common clock with another tag of their date that "
              "has trips, so shared descents there cannot be found. The plan asks for clock_offset_s on every such tag.")
    if c["holder offsets disagree"]:
        print("  WARNING: check clock_offset_s; tag-on wall-clock times can be off by an hour.")
    tr = res["trips"]
    print(f"missing depth: {sum(e['gap'] for e in tr)} of {len(tr)} trips have a missing sample in their "
          f"1,205 s window; {sum(not math.isfinite(e['speed']) for e in tr)} have no descent speed (scored not descending)")
    s = res["isolated"]
    print(f"isolated deep readings (deeper than 10 m for under 60 s, 20 min or more after the previous such reading; "
          f"plan amendment 3): they end the attachment window on {s['tags']} tag(s), adding {s['added_min']:.0f} min "
          f"in total; {s['trips']} trips have a 1,205 s window that reaches into the added time")
    if s["tags"]:
        print("  WARNING: such readings are usually pressure spikes after the tag came off. The frozen rule keeps the "
              "window they set. Check these tags' records and give release_s where the tag came off before them.")
    print(f"depth zero (plan amendment 4): {f['zero']} of {f['tags']} tags have the shallowest 1% of their depth readings "
          f"deeper than {ZERO_DEEPER_M:g} m or shallower than -{ZERO_SHALLOWER_M:g} m (depth is positive downwards)")
    if f["zero"]:
        print("  WARNING: a shifted zero moves every surfacing against the 10 m threshold. Check these tags' pressure "
              "calibration; a correction goes in before the inventory, which is then posted again. The frozen rule "
              "uses the depth as given.")
    print(f"depth jumps (plan amendment 4): {f['jump']} of {len(tr)} trips have a change of smoothed depth faster than "
          f"{JUMP_MPS:g} m/s over about 1 s in their 1,205 s window; {f['jump tags']} of {f['tags']} tags have one "
          "anywhere in their attachment window (informative)")
    if f["jump"]:
        print("  WARNING: no sperm whale changes depth that fast; such a change is usually a pressure fault, and 5 s of "
              "false shallow readings inside a dive score the trip as an early return. Do not edit or delete depth inside "
              "trip windows. The score prints the frozen rule without these trips, and a proposal needs HELD with them "
              "counted against the rule (plan amendment 5).")
    print(f"flagged trips (plan amendment 5): {f['flagged']} of {len(tr)} trips have a depth jump or a missing sample in "
          "their 1,205 s window, or a window that reaches into time added by isolated deep readings")
    if f["flagged"]:
        print("  WARNING: leaving out a faulty trip may leave out a counterexample, and a fault with missing samples at its "
              "edges can escape the depth-jump count, since a pair with a missing sample never counts (above 2 Hz the "
              "smoothing may still show the edge). A proposal needs HELD with every flagged trip counted against the rule "
              "(fast as back, slower as away). Leave a sample blank only where it is missing, and never delete a line.")
    print(f"tags on adjacent dates (plan amendment 4): {f['adjacent sharing']} pairs on dates one day apart share 5 or "
          "more codas at one clock offset (the duplicate screen's test)")
    if f["adjacent sharing"]:
        print("  WARNING: tags that share codas probably recorded at the same time, but the frozen screens compare only "
              "tags of one date, so doubled codas and shared descents between them are not looked for. Give every chain "
              "of tags with overlapping records the earliest tag-on date in the chain, and clock offsets on one clock.")


def inventory(res):
    header(res, "INVENTORY (outcome-blind)")
    lab = labels(res["meta"])
    tr, once = res["trips"], res["once"]
    print("\nper date: trips (fast, slower) · with shared descents counted once")
    for d, name in sorted(lab.items()):
        x = [e for e in tr if e["date"] == d]
        k = [e for e in once if e["date"] == d]
        print(f"  {name}: {len(x)} ({sum(e['fast'] for e in x)}, {len(x) - sum(e['fast'] for e in x)}) · "
              f"{len(k)} ({sum(e['fast'] for e in k)}, {len(k) - sum(e['fast'] for e in k)})")
    nf = sum(e["fast"] for e in tr)
    nd = len({e["date"] for e in tr})
    floor = len(tr) >= 10 and nf >= 3 and len(tr) - nf >= 3 and nd >= 3
    print(f"all trips: {len(tr)} ({nf} fast, {len(tr) - nf} slower) on {nd} dates; "
          f"frozen floor (10 trips, 3 fast, 3 slower, 3 dates) {'met' if floor else 'NOT met'}")
    print(f"shared descents: {res['links']['linked trip pairs']} linked trip pairs")
    print(request(res)[1])
    rows = [f"{e['tag']},{e['row']},{e['fast']}" for e in tr]
    print(f"trip-list commitment sha256 {commit(res, rows)}")


def line(v):
    if not v:
        return "0 trips"
    fa, fn, sa, sn, ok, p, diff = summary(v)
    mv = sum(e["descending"] == e["away"] for e in v)
    return (f"{len(v)} trips on {len({e['date'] for e in v})} dates; fast {fa}/{fn} away, slower {sa}/{sn} away; "
            f"difference {diff:+.3f}; sound {ok}/{len(v)}; movement {mv}/{len(v)}; Fisher one-sided p {p:.4g}; "
            f"{verdict(v)}")


def score(res):
    header(res, "SCORE (run once)")
    ev, und = res["events"], res["undetermined"]
    lab = labels(res["meta"])
    print("\nper date: trips · fast away/fast · slower away/slower · sound correct · movement correct")
    for d, name in sorted(lab.items()):
        x = [e for e in ev if e["date"] == d]
        if not x:
            print(f"  {name}: 0 trips")
            continue
        fa, fn, sa, sn, ok, _, _ = summary(x)
        print(f"  {name}: {len(x)} · {fa}/{fn} · {sa}/{sn} · {ok} · {sum(e['descending'] == e['away'] for e in x)}")
    print(f"\nFROZEN RULE, all trips: {line(ev)}")
    print(f"VERDICT: {verdict(ev)}")
    print(request(res)[1])
    if res["spent"]:
        print("  (spent dates: a replay, not a held test)")
    gaps = sum(e["gap"] for e in res["trips"])
    print(f"undetermined (missing depth in the window, no surfacing seen; excluded): {len(und)} "
          f"of {gaps} trips with a gap in their window")
    if und:
        print(f"  with them away: {line(ev + [dict(e, away=1) for e in und])}")
        print(f"  with them back: {line(ev + [dict(e, away=0) for e in und])}")
    if gaps:
        print(f"  without every trip with a gap (outcome-blind): {line([e for e in ev if not e['gap']])}")
    if res["isolated"]["trips"]:
        print("  without every trip whose window reaches into time added by isolated deep readings (outcome-blind): "
              f"{line([e for e in ev if not e['added']])}")
    if res["faults"]["jump"]:
        print(f"  without every trip with a depth jump in its window (outcome-blind): {line([e for e in ev if not e['jump']])}")
    if res["faults"]["flagged"]:
        print("  with every flagged trip counted against the rule, fast as back and slower as away (plan amendment 5): "
              f"{line(against(ev, und))}")
    conds = proposal(res)
    print("proposal conditions shown here (plan amendments 3 to 5): " + "; ".join(f"{k} {'yes' if v else 'no'}" for k, v in conds)
          + ("; all met (the posted inventory and a second analyst are checked outside the script)"
             if all(v for _, v in conds) else "; not all met: no proposal to move CALLER to held"))
    print("\nreported beside the verdict, not deciding it:")
    once = res["once_scored"]
    lk = res["links"]
    print(f"  shared descents counted once: {line(once)}")
    print(f"  ({lk['linked trip pairs']} linked trip pairs; {lk['other pairs with overlapping windows']} other trip "
          f"pairs on tags with a common clock whose 20-min windows overlap; "
          f"{res['clock']['info'][LOOSE]} {LOOSE})")
    if ev:
        ok = sum(e["fast"] == e["away"] for e in ev)
        lo = beta.ppf(0.025, ok, len(ev) - ok + 1) if ok else 0.0
        hi = beta.ppf(0.975, ok + 1, len(ev) - ok) if ok < len(ev) else 1.0
        big = max(Counter(e["date"] for e in ev).values())
        print(f"  sound {ok}/{len(ev)}, Clopper-Pearson 95% {lo:.1%} to {hi:.1%}; always 'away' {sum(e['away'] for e in ev)}/{len(ev)}")
        print(f"  largest date {big}/{len(ev)} trips")
        for d, name in sorted(lab.items()):
            rest = [e for e in ev if e["date"] != d]
            if len(rest) != len(ev):
                print(f"  without {name}: {verdict(rest)}")
        late = [e for e in ev if e["tail_min"] >= 30]
        print(f"  window ends 30 min or more before the attachment end: {line(late)}")
        exp, reach, total = exchange(ev)
        print(f"  within-tag exchange: expected correct {exp:.2f}; assignments reaching {ok}: {reach}/{total}")
        dis = [e for e in ev if e["fast"] != e["descending"]]
        win = sum(e["fast"] == e["away"] for e in dis)
        print(f"  movement (descending >= 0.9 m/s): correct {sum(e['descending'] == e['away'] for e in ev)}/{len(ev)}; "
              f"disagreements {len(dis)}, sound right {win}, movement right {len(dis) - win}")
        for name, sub in (("not descending", [e for e in ev if not e["descending"]]),
                          ("descending", [e for e in ev if e["descending"]])):
            fa = sum(e["away"] for e in sub if e["fast"])
            fn = sum(e["fast"] for e in sub)
            sa = sum(e["away"] for e in sub if not e["fast"])
            print(f"  {name}: fast {fa}/{fn} away, slower {sa}/{len(sub) - fn} away")
    rows = [f"{e['tag']},{e['row']},{e['fast']},{e['descending']},{'u' if e['away'] is None else e['away']}"
            for e in res["trips"]]
    print(f"\ntrip-table commitment sha256 {commit(res, rows)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--inventory", metavar="INPUT_DIR")
    g.add_argument("--score", metavar="INPUT_DIR")
    ap.add_argument("--allow-spent", action="store_true",
                    help="replay on already-scored public dates (self-test only; never a held test)")
    a = ap.parse_args()
    if a.inventory:
        inventory(run(a.inventory, a.allow_spent, outcomes=False))
    else:
        score(run(a.score, a.allow_spent))


if __name__ == "__main__":
    main()
