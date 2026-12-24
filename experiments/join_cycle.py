"""Do other voices start into the tag wearer's codas beyond their own calling cycle?

Implements experiments/join-cycle-plan.md. Standard library only:

    python3 -I experiments/join_cycle.py "$D" [--rotations 499] [--cases FILE] [--jobs 4]
    python3 -I experiments/join_cycle.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/join-cycle.sha256.

Times are exact integers in units of 1e-22 s (stored decimals have at most 16
places; rotation offsets are k/1e6 of a cluster length), so every window edge is
compared exactly.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
U = 10 ** 22
SEED = 20261221
ROTATIONS = 499
TOL = 2 * U // 1000                # duplicate rule: every gap within 2 ms
JOIN = 30 * U                      # cluster gap
HORIZON = 60 * U                   # follow-up cap and history window
BLOCK = 3 * U                      # unknown-end wearer row: last known click + 3 s
CUE = 1 * U                        # cue window (t - 1, t]
END_WIN = 2 * U                    # wearer end window (t - 2, t]
SHARE = U // 1000                  # shared-click screen (sensitivity): 1 ms
LAM = 1.0
REASONS = ("focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained")
NAMES = ("z", "c", "w", "o", "q")
FULL, BASE = (0, 1, 2, 3, 4), (1, 2, 3, 4)
# post hoc (code review of #548): r = log(1 + the recipient voice's own unflagged onsets
# in (t - 60, t)), a history-derived measure of its own calling rate
FULL_R, BASE_R = (0, 1, 2, 3, 4, 5), (1, 2, 3, 4, 5)


def ticks(s):
    f = Fraction(s.strip()) * U
    if f.denominator != 1:
        raise ValueError(f"time {s!r} not representable")
    return int(f)


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("join-cycle.sha256").read_text().splitlines():
        if line.strip():
            h, name = line.split()
            out[name] = h
    return out


def checked(root, name, hashes):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def iso(s):
    d, m, y = s.strip().replace("/", "-").split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def make_row(line, tag, n, gap_strings, start, focal, date=None, rec="R", whale="2",
             ipi=None):
    gaps = [ticks(g) for g in gap_strings[:min(n - 1, 40)]]
    start = ticks(start) if isinstance(start, str) else start
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    complete = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                last=clicks[-1], complete=complete,
                end=clicks[-1] if complete else None, focal=focal, date=date,
                voice=(tag, rec, whale), ipi=ipi)


def load(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            rows.append(make_row(line, r["Tag"], int(r["nClicks"]),
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"],
                                 focal, dates.get(r["codaNUM2018"]),
                                 r["REC"].strip(), r["Whale"].strip(),
                                 coda_ipi([r[f"IPI{j}"] for j in range(1, 41)])))
    return rows


def coda_ipi(strings):
    """Post hoc (pre-publication review): the coda's median click IPI in ms, exact,
    over stored click IPIs > 0 and != 65535 (missing code), as in #71's ipi_roles.py.
    None if no click has an IPI. Not used by the frozen analysis."""
    v = []
    for x in strings:
        x = (x or "").strip()
        if not x:
            continue
        f = Fraction(x)
        if f > 0 and f != 65535:
            v.append(f)
    if not v:
        return None
    v.sort()
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def tag_dates(rows):
    out = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        out[t] = c.most_common(1)[0][0] if c else None
    return out


# ---------------------------------------------------------------- flags

def same_gaps(a, b):
    k = a["n"] - 1
    if a["n"] != b["n"] or len(a["gaps"]) < min(k, 40) or len(b["gaps"]) < min(k, 40):
        return False
    return all(abs(x - y) <= TOL for x, y in zip(a["gaps"][:k], b["gaps"][:k]))


def flag_duplicates(rows, tdate):
    by_date = defaultdict(list)
    for r in rows:
        if tdate.get(r["tag"]):
            by_date[tdate[r["tag"]]].append(r)
    flagged = set()
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if b["tag"] != a["tag"] and same_gaps(a, b):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


# ---------------------------------------------------------------- intervals

def reach(r):
    return r["end"] if r["complete"] else r["last"]


def clusters(group):
    """List of (start, end, rows) per tag; join if start <= reach so far + 30 s."""
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] <= out[-1][1] + JOIN:
            out[-1][1] = max(out[-1][1], reach(r))
            out[-1][2].append(r)
        else:
            out.append([r["start"], reach(r), [r]])
    return [(c[0], c[1], c[2]) for c in out]


def build(rows, tdate, flagged, censor_target=False):
    """Return (intervals, reasons Counter, per-tag context, duplicate-rule stats).

    censor_target (post hoc, after self-review; not the frozen rule): a flagged
    target B is not used to exclude the interval, which would select on a mark
    after the prediction time; follow-up is censored at B's start instead."""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    ivs, why, ctx = [], Counter(), {}
    dup = Counter()
    for tag in sorted(by_tag):
        group = by_tag[tag]
        cls = clusters(group)
        cl_of = {}
        for ci, (a, b, members) in enumerate(cls):
            for r in members:
                cl_of[r["line"]] = ci
        ctx[tag] = dict(group=group, clusters=cls)
        others = [r for r in group if r["focal"] == 0]
        if not any(r["focal"] == 1 for r in group):
            why["focal unknown"] += sum(1 for r in group if r["focal"] != 1)
            continue
        blocks = sorted((r["last"], r["last"] + BLOCK) for r in group
                        if r["focal"] == 1 and not r["complete"])
        flag_rows = sorted((r["start"], reach(r)) for r in group if r["line"] in flagged)
        by_voice = defaultdict(list)
        for r in others:
            by_voice[r["voice"]].append(r)
        for voice in sorted(by_voice):
            vr = sorted(by_voice[voice], key=lambda r: (r["start"], r["line"]))
            for k, A in enumerate(vr):
                B = vr[k + 1] if k + 1 < len(vr) else None
                if not A["complete"]:
                    why["unknown end"] += 1
                    continue
                E = A["end"]
                a, b, _ = cls[cl_of[A["line"]]]
                stop, event = min(E + HORIZON, b), False
                if (B is not None and B["start"] > E and cl_of[B["line"]] == cl_of[A["line"]]
                        and B["start"] - E <= HORIZON and B["start"] <= stop):
                    stop, event = B["start"], True
                flag_cut = False
                for s, e in blocks:
                    if E < s < stop:
                        stop, event = s, False
                for fs, fe in flag_rows:
                    if E < fs < stop:
                        stop, event, flag_cut = fs, False, True
                origin_blocked = any(s <= E < e for s, e in blocks)
                hist_flag = any(fs <= E and fe >= E - HORIZON for fs, fe in flag_rows)
                target_flag = B is not None and B["line"] in flagged and B["start"] <= stop
                if censor_target and target_flag:
                    target_flag, event, flag_cut = False, False, True
                if A["line"] in flagged or target_flag or hist_flag:
                    why["duplicate flag"] += 1
                elif B is not None and B["start"] <= E:
                    why["own overlap"] += 1
                elif origin_blocked:
                    why["origin blocked"] += 1
                elif stop <= E:
                    why["no follow-up"] += 1
                else:
                    why["retained"] += 1
                    if flag_cut:
                        dup["censored"] += 1
                    ivs.append(dict(tag=tag, date=tdate[tag], voice=voice, line=A["line"],
                                    cl=(tag, cl_of[A["line"]]),
                                    E=E, L=stop - E, event=event,
                                    target=B["line"] if event else None,
                                    own_start=A["start"]))
    return ivs, why, ctx, dup


# ---------------------------------------------------------------- covariates

def count_in(sorted_list, lo, hi):
    """Number of x with lo < x <= hi."""
    return bisect.bisect_right(sorted_list, hi) - bisect.bisect_right(sorted_list, lo)


def wearer_index(group, flagged, shift=None):
    """Sorted onsets of unflagged wearer rows and sorted ends of complete ones."""
    on, en = [], []
    for r in group:
        if r["focal"] == 1 and r["line"] not in flagged:
            u = 0 if shift is None else shift[r["line"]]
            on.append(r["start"] + u)
            if r["complete"]:
                en.append(r["end"] + u)
    return sorted(on), sorted(en)


def other_index(group, flagged):
    """All unflagged other-voice onsets, and onsets per voice."""
    allon, per = [], defaultdict(list)
    for r in group:
        if r["focal"] == 0 and r["line"] not in flagged:
            allon.append(r["start"])
            per[r["voice"]].append(r["start"])
    return sorted(allon), {k: sorted(v) for k, v in per.items()}


def covariates(t, voice, won, wen, oon, oper, cue=CUE):
    z = 1 if count_in(won, t - cue, t) > 0 else 0
    c = 1 if count_in(wen, t - END_WIN, t) > 0 else 0
    w = math.log1p(count_in(won, t - HORIZON, t - CUE))
    mine = oper.get(voice, [])
    o = math.log1p(count_in(oon, t - HORIZON, t) - count_in(mine, t - HORIZON, t))
    q = 1 if count_in(oon, t - CUE, t) - count_in(mine, t - CUE, t) > 0 else 0
    return (z, c, w, o, q)


def risk_sets(ivs, stratum="tag"):
    """For each event: (event index, [indices at risk], elapsed).

    stratum "tag" is the frozen rule; "cl" (post hoc, pre-publication review) uses
    one stratum per tag x activity cluster of the origin; "voice" (post hoc, code
    review) uses one stratum per recipient voice (Tag, REC, Whale), so each voice's
    silences are compared only with its own silences at the same elapsed time."""
    by_tag = defaultdict(list)
    for i, v in enumerate(ivs):
        by_tag[v[stratum]].append(i)
    out = []
    for tag in sorted(by_tag):
        idx = by_tag[tag]
        for i in idx:
            if ivs[i]["event"]:
                e = ivs[i]["L"]
                out.append((i, [j for j in idx if ivs[j]["L"] >= e], e))
    return out


def design(ivs, rs, W, O, cue=CUE, clock=None, own=False):
    """Per event: (date, Counter{covariate tuple: count}, event tuple).

    W[tag] = (wearer onsets, wearer ends); O[tag] = (other onsets, per voice).
    clock(j) gives the absolute time origin of interval j (default its E).
    own (post hoc, code review): append r = log(1 + the voice's own onsets in
    (t - 60, t)). Until 23 December 2026 this included t, and so counted the start
    that the model predicts."""
    out = []
    for i, R, e in rs:
        tag = ivs[i]["tag"]
        won, wen = W[tag]
        oon, oper = O[tag]
        cnt = Counter()
        ev = None
        for j in R:
            t = ivs[j]["E"] + e
            x = covariates(t, ivs[j]["voice"], won, wen, oon, oper, cue)
            if own:
                x += (math.log1p(count_in(oper.get(ivs[j]["voice"], []), t - HORIZON, t - 1)),)
            cnt[x] += 1
            if j == i:
                ev = x
        out.append((ivs[i]["date"], cnt, ev))
    return out


# ---------------------------------------------------------------- Cox fit

def sub(x, which):
    return tuple(x[k] for k in which)


def term(beta, which, cnt, ev):
    eta = {x: sum(b * v for b, v in zip(beta, sub(x, which))) for x in cnt}
    m = max(eta.values())
    lse = m + math.log(sum(n * math.exp(eta[x] - m) for x, n in cnt.items()))
    return eta[ev] - lse


def loglik(D, which, beta):
    return sum(term(beta, which, cnt, ev) for _, cnt, ev in D)


def fit(D, which, lam=LAM):
    p = len(which)
    beta = [0.0] * p
    for _ in range(100):
        g = [-lam * b for b in beta]
        H = [[(lam if r == c else 0.0) for c in range(p)] for r in range(p)]
        for _, cnt, ev in D:
            xs = [(sub(x, which), n) for x, n in cnt.items()]
            eta = [sum(b * v for b, v in zip(beta, x)) for x, _ in xs]
            m = max(eta)
            wts = [n * math.exp(h - m) for (x, n), h in zip(xs, eta)]
            S = sum(wts)
            mu = [sum(wt * x[k] for wt, (x, _) in zip(wts, xs)) / S for k in range(p)]
            xe = sub(ev, which)
            for k in range(p):
                g[k] += xe[k] - mu[k]
            for r in range(p):
                for c in range(r, p):
                    v = sum(wt * x[r] * x[c] for wt, (x, _) in zip(wts, xs)) / S - mu[r] * mu[c]
                    H[r][c] += v
                    if c != r:
                        H[c][r] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def heldout(D, full=FULL, base=BASE):
    dates = sorted({d for d, _, _ in D})
    per, allg = {}, []
    for d in dates:
        tr = [x for x in D if x[0] != d]
        te = [x for x in D if x[0] == d]
        bf, bb = fit(tr, full), fit(tr, base)
        g = [term(bf, full, cnt, ev) - term(bb, base, cnt, ev) for _, cnt, ev in te]
        per[d] = (len(te), sum(g) / len(g))
        allg += g
    return sum(allg) / len(allg), per


def jackknife(D, full=FULL):
    dates = sorted({d for d, _, _ in D})
    bs = [fit([x for x in D if x[0] != d], full)[0] for d in dates]
    mb = sum(bs) / len(bs)
    k = len(bs)
    se = math.sqrt((k - 1) / k * sum((b - mb) ** 2 for b in bs))
    return se, dict(zip(dates, bs))


def e_own(D):
    return sum(sum(n * x[0] for x, n in cnt.items()) / sum(cnt.values()) for _, cnt, _ in D)


def observed(D):
    return sum(ev[0] for _, _, ev in D)


# ---------------------------------------------------------------- rotation

def rotation_shifts(ctx, R, seed=SEED):
    """For each rotation, {tag: {wearer row line: shift in ticks}}."""
    rng = random.Random(seed)
    out = []
    for _ in range(R):
        rot = {}
        for tag in sorted(ctx):
            sh = {}
            for a, b, members in ctx[tag]["clusters"]:
                L = b - a
                if L <= 0:
                    for r in members:
                        sh[r["line"]] = 0
                    continue
                k = rng.randrange(1000000)
                if (k * L) % 1000000:
                    raise ValueError("offset not integral; rescale units")
                u = k * L // 1000000
                for r in members:
                    sh[r["line"]] = u - L if r["start"] + u >= b else u
            rot[tag] = sh
        out.append(rot)
    return out


_POOL = {}


def _rot_job(rot):
    g = _POOL
    W = {t: wearer_index(c["group"], g["flagged"], rot[t]) for t, c in g["ctx"].items()}
    Dr = design(g["ivs"], g["rs"], W, g["O"], own=g["own"])
    return fit(Dr, FULL_R if g["own"] else FULL)[0], observed(Dr)


def run_rotations(ctx, ivs, rs, O, flagged, R, jobs, own=False):
    shifts = rotation_shifts(ctx, R)
    _POOL.update(ctx=ctx, ivs=ivs, rs=rs, O=O, flagged=flagged, own=own)
    if jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            res = pool.map(_rot_job, shifts, chunksize=4)
    else:
        res = [_rot_job(s) for s in shifts]
    return [r[0] for r in res], [r[1] for r in res]


# ---------------------------------------------------------------- verdict

def verdict(n_ev, O, oe_rot, beta, p_lower, p_upper, gain, per, beta_dom, ci_hi_hr):
    if n_ev < 100 or O < 30 or oe_rot is None or oe_rot <= 1:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    half = bool(scored) and sum(1 for g in scored if g > 0) * 2 >= len(scored)
    if (beta > 0 and p_upper is not None and p_upper <= 0.05 and gain > 0 and half
            and beta_dom > 0):
        return "supported"
    if (beta <= 0 and ci_hi_hr < 1.4) or (beta < 0 and p_lower is not None and p_lower <= 0.05):
        return "refuted"
    return "inconclusive"


# ---------------------------------------------------------------- main analysis

def shared_click_lines(group, flagged):
    """Other-voice rows sharing any click within 1 ms with an unflagged wearer click."""
    wc = sorted(c for r in group if r["focal"] == 1 and r["line"] not in flagged
                for c in r["clicks"])
    out = set()
    for r in group:
        if r["focal"] != 0:
            continue
        for c in r["clicks"]:
            k = bisect.bisect_left(wc, c - SHARE)
            if k < len(wc) and wc[k] <= c + SHARE:
                out.add(r["line"])
                break
    return out


def posthoc_report(D, rs, ivs, out):
    """Post hoc (after scoring, not in the frozen plan): the dominant tag alone."""
    Dd = [x for x, (i, _, _) in zip(D, rs) if ivs[i]["tag"] == "sw061b"]
    b = fit(Dd, FULL)
    out(f"POST HOC sw061b alone: events {len(Dd)}, beta cue {b[0]:.6f}, "
        f"HR {math.exp(b[0]):.4f}, O {observed(Dd)}, E_own {e_own(Dd):.4f}")
    Dr = [x for x, (i, _, _) in zip(D, rs) if ivs[i]["tag"] != "sw061b"]
    out(f"POST HOC other tags: O {observed(Dr)}, E_own {e_own(Dr):.4f}")

# ---------------------------------------------------------------- post hoc: IPI-near other voices
# Added after scoring, at pre-publication review (mirror of a reviewer finding on #465).
# Not in the frozen plan and not used for the verdict.

NEAR = Fraction(1, 10)             # 0.10 ms, #71's same-whale tolerance
MIN_SIG = 10                       # #71: signature needs >= 10 singly credited focal codas
DRAWS = 200
DRAW_SEED = 20261222


def signatures(rows, flagged):
    """Per tag: (median coda IPI of unflagged focal codas with an IPI, n) or (None, n)."""
    out = {}
    for t in sorted({r["tag"] for r in rows}):
        v = sorted(r["ipi"] for r in rows if r["tag"] == t and r["focal"] == 1
                   and r["line"] not in flagged and r["ipi"] is not None)
        if len(v) >= MIN_SIG:
            m = len(v) // 2
            out[t] = (v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2, len(v))
        else:
            out[t] = (None, len(v))
    return out


def ipi_classes(rows, sig):
    """Other-voice rows by class: near (|IPI - signature| <= 0.10 ms), far, no IPI,
    no signature (tag without a usable wearer signature)."""
    cls = {}
    for r in rows:
        if r["focal"] != 0:
            continue
        s_ = sig.get(r["tag"], (None, 0))[0]
        if s_ is None:
            cls[r["line"]] = "no signature"
        elif r["ipi"] is None:
            cls[r["line"]] = "no IPI"
        else:
            cls[r["line"]] = "near" if abs(r["ipi"] - s_) <= NEAR else "far"
    return cls


def without(rows, lines):
    """Rows with the given other-voice rows removed as voices (focal -1: they still
    count for activity clusters and duplicate flags, but are neither wearer nor voice)."""
    return [dict(r, focal=-1) if r["line"] in lines else r for r in rows]


def quick(rows, tdate, flagged, stratum="tag", jack=False, own=False):
    ivs, why, ctx, _ = build(rows, tdate, flagged)
    rs = risk_sets(ivs, stratum)
    W = {t: wearer_index(c["group"], flagged) for t, c in ctx.items()}
    O = {t: other_index(c["group"], flagged) for t, c in ctx.items()}
    D = design(ivs, rs, W, O, own=own)
    b = fit(D, FULL_R if own else FULL)
    res = dict(n_iv=len(ivs), n_ev=len(D), O=observed(D), E_own=e_own(D), beta=b, D=D,
               ivs=ivs, rs=rs, ctx=ctx, O_idx=O)
    if jack:
        se, _ = jackknife(D, FULL_R if own else FULL)
        res.update(se=se, lo=math.exp(b[0] - 1.96 * se), hi=math.exp(b[0] + 1.96 * se))
    return res


def fmt(r):
    s_ = (f"intervals {r['n_iv']}, events {r['n_ev']}, O {r['O']}, E_own {r['E_own']:.4f}, "
          f"O/E_own {r['O'] / r['E_own']:.4f}, beta {r['beta'][0]:.6f}, "
          f"HR {math.exp(r['beta'][0]):.4f}")
    if "se" in r:
        s_ += f", jackknife SE {r['se']:.6f}, HR 95% CI {r['lo']:.4f} to {r['hi']:.4f}"
    return s_


def matched_draws(cls, mode, draws, seed=DRAW_SEED):
    """Per-tag-matched random sets of other-voice rows to remove.

    mode "remove": remove as many rows with an IPI as are near on that tag.
    mode "alone": keep as many rows with an IPI as are near on that tag and remove the
    rest; rows without an IPI or on tags without a signature are removed in every draw,
    as in the IPI-near-alone fit. Draw order: tags sorted, pool rows by line,
    random.Random(seed).sample per tag."""
    rng = random.Random(seed)
    pools, k = defaultdict(list), Counter()
    for line in sorted(cls):
        if cls[line] in ("near", "far"):
            pools[_TAG_OF[line]].append(line)
        if cls[line] == "near":
            k[_TAG_OF[line]] += 1
    fixed = {l for l, c in cls.items() if c in ("no IPI", "no signature")}
    out = []
    for _ in range(draws):
        rem = set(fixed) if mode == "alone" else set()
        for t in sorted(pools):
            pick = rng.sample(pools[t], k[t])
            if mode == "remove":
                rem |= set(pick)
            else:
                rem |= set(pools[t]) - set(pick)
        out.append(rem)
    return out


_TAG_OF = {}
_DRAW = {}


def _draw_job(rem):
    g = _DRAW
    r = quick(without(g["rows"], rem), g["tdate"], g["flagged"])
    return r["beta"][0], r["O"], r["E_own"], r["n_ev"]


def run_draws(rows, tdate, flagged, sets, jobs):
    _DRAW.update(rows=rows, tdate=tdate, flagged=flagged)
    if jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            return pool.map(_draw_job, sets, chunksize=2)
    return [_draw_job(x) for x in sets]


def summarize(res, obs_beta, out, label):
    bs = sorted(x[0] for x in res)
    n = len(bs)
    q = lambda p: bs[min(n - 1, int(p * n))]
    below = sum(1 for b in bs if b <= obs_beta)
    out(f"{label}: {n} draws, HR median {math.exp(q(0.5)):.4f}, 2.5% {math.exp(q(0.025)):.4f}, "
        f"97.5% {math.exp(q(0.975)):.4f}, min {math.exp(bs[0]):.4f}, max {math.exp(bs[-1]):.4f}; "
        f"draws with beta <= IPI split {below} (p_lower {(1 + below) / (1 + n):.4f}), "
        f">= {sum(1 for b in bs if b >= obs_beta)} "
        f"(p_upper {(1 + sum(1 for b in bs if b >= obs_beta)) / (1 + n):.4f}); "
        f"mean O {sum(x[1] for x in res) / n:.2f}, mean E_own {sum(x[2] for x in res) / n:.4f}, "
        f"mean events {sum(x[3] for x in res) / n:.1f}")


def posthoc_ipi(rows, out=print, jobs=1, draws=DRAWS):
    tdate = tag_dates(rows)
    flagged = flag_duplicates(rows, tdate)
    sig = signatures(rows, flagged)
    cls = ipi_classes(rows, sig)
    _TAG_OF.clear()
    _TAG_OF.update({r["line"]: r["tag"] for r in rows})
    out("POST HOC IPI (pre-publication review): coda IPI = median click IPI (> 0, != 65535); "
        "signature = median coda IPI of unflagged wearer codas, >= 10 codas; near = within 0.10 ms")
    for t in sorted(sig):
        s_, n = sig[t]
        c = Counter(cls[r["line"]] for r in rows if r["tag"] == t and r["focal"] == 0)
        out(f"   {t}: signature {'none' if s_ is None else f'{float(s_):.4f} ms'} "
            f"(n {n}); other rows near {c['near']}, far {c['far']}, no IPI {c['no IPI']}, "
            f"no signature {c['no signature']}")
    tot = Counter(cls.values())
    out("other-voice rows: " + ", ".join(f"{k} {tot[k]}" for k in
                                         ("near", "far", "no IPI", "no signature")))
    # split of the frozen events by the class of the target row
    ivs, _, ctx, _ = build(rows, tdate, flagged)
    rs = risk_sets(ivs)
    W = {t: wearer_index(c["group"], flagged) for t, c in ctx.items()}
    O = {t: other_index(c["group"], flagged) for t, c in ctx.items()}
    D = design(ivs, rs, W, O)
    out("frozen events by target class: events, O, E_own, O/E_own")
    for k in ("near", "far", "no IPI", "no signature"):
        sb = [x for x, (i, _, _) in zip(D, rs) if cls[ivs[i]["target"]] == k]
        if sb:
            out(f"   {k}: {len(sb)}, {observed(sb)}, {e_own(sb):.4f}, "
                f"{observed(sb) / e_own(sb):.4f}")
        else:
            out(f"   {k}: 0")
    near = {l for l, c in cls.items() if c == "near"}
    keep_only = {l for l, c in cls.items() if c != "near"}
    r_rm = quick(without(rows, near), tdate, flagged, jack=True)
    out(f"IPI-near rows removed as voices ({len(near)} rows): " + fmt(r_rm))
    r_al = quick(without(rows, keep_only), tdate, flagged, jack=True)
    out(f"IPI-near rows alone ({len(keep_only)} other rows removed): " + fmt(r_al))
    if draws > 0:
        res = run_draws(rows, tdate, flagged, matched_draws(cls, "remove", draws), jobs)
        summarize(res, r_rm["beta"][0], out, "matched random removal")
        res = run_draws(rows, tdate, flagged, matched_draws(cls, "alone", draws), jobs)
        summarize(res, r_al["beta"][0], out, "matched random keep (alone)")
    return dict(sig=sig, cls=cls, removed=r_rm, alone=r_al)



# ---------------------------------------------------------------- post hoc: finer baseline
# Added at pre-publication review; not in the frozen plan, not used for the verdict.

def posthoc_strata(rows, out=print):
    """One free baseline per tag x activity cluster (cluster of the origin row) instead of
    per tag, on the frozen cohort and, for comparison, with IPI-near rows removed."""
    tdate = tag_dates(rows)
    flagged = flag_duplicates(rows, tdate)
    out("POST HOC strata (pre-publication review): one baseline per tag x activity cluster")
    ivs, _, _, _ = build(rows, tdate, flagged)
    rs = risk_sets(ivs, "cl")
    single = sum(1 for _, R, _ in rs if len(R) == 1)
    out(f"   strata with events {len({ivs[i]['cl'] for i, _, _ in rs})}; events whose risk set "
        f"holds only themselves (no information) {single} of {len(rs)}")
    r = quick(rows, tdate, flagged, stratum="cl", jack=True)
    gain, per = heldout(r["D"])
    out("tag x cluster strata, frozen cohort: " + fmt(r))
    out(f"   held-out gain {gain:.6f} nats/event; positive on "
        f"{sum(1 for n, g in per.values() if n >= 10 and g > 0)} of "
        f"{sum(1 for n, g in per.values() if n >= 10)} scored dates")
    cls = ipi_classes(rows, signatures(rows, flagged))
    near = {l for l, c in cls.items() if c == "near"}
    r = quick(without(rows, near), tdate, flagged, stratum="cl", jack=True)
    out("tag x cluster strata, IPI-near rows removed: " + fmt(r))


# ---------------------------------------------------------------- post hoc: recipient's own clock
# Added after the automated code review of #548; not in the frozen plan, not used for the
# frozen verdict. Pooling all voices of a tag in one risk set does not control each
# voice's own pause distribution: two voices with different fixed clocks at different
# phases give a large cue "effect" with no response at all (self-test synth_clock).

SPECS = (("voice", False, "voice strata (one baseline per recipient voice)"),
         ("tag", True, "tag strata + own-rate covariate r"),
         ("voice", True, "voice strata + own-rate covariate r"))


def posthoc_voice(rows, R=ROTATIONS, out=print, jobs=1):
    tdate = tag_dates(rows)
    flagged = flag_duplicates(rows, tdate)
    near = {l for l, c in ipi_classes(rows, signatures(rows, flagged)).items() if c == "near"}
    out("POST HOC recipient baseline (code review): r = log(1 + own onsets in (t-60, t))")
    res = {}
    for label, rr in (("frozen cohort", rows), ("IPI-near rows removed", without(rows, near))):
        for stratum, own, name in SPECS:
            full = FULL_R if own else FULL
            r = quick(rr, tdate, flagged, stratum=stratum, jack=True, own=own)
            D, rs, ivs = r["D"], r["rs"], r["ivs"]
            single = sum(1 for _, Rk, _ in rs if len(Rk) == 1)
            gain, per = heldout(D, full, BASE_R if own else BASE)
            npos = sum(1 for n, g in per.values() if n >= 10 and g > 0)
            nsc = sum(1 for n, g in per.values() if n >= 10)
            dom = Counter(d for d, _, _ in D).most_common(1)[0][0]
            bdom = fit([x for x in D if x[0] != dom], full)[0]
            out(f"{name}, {label}: " + fmt(r))
            out(f"   events alone in their risk set {single} of {len(rs)}; held-out gain "
                f"{gain:.6f} nats/event, positive on {npos} of {nsc} scored dates; "
                f"without {dom} (refit) beta cue {bdom:.6f}, HR {math.exp(bdom):.4f}"
                + (f"; beta r {r['beta'][5]:.6f}" if own else ""))
            # rotations only where the recipient's own clock is controlled (voice strata);
            # the own-rate covariate alone fails the synth_clock self-test
            if R > 0 and label == "frozen cohort" and stratum == "voice":
                rb, rc = run_rotations(r["ctx"], ivs, rs, r["O_idx"], flagged, R, jobs, own)
                b0 = r["beta"][0]
                pu = (1 + sum(1 for b in rb if b >= b0)) / (1 + R)
                pl = (1 + sum(1 for b in rb if b <= b0)) / (1 + R)
                Er = sum(rc) / R
                oer = r["O"] / Er if Er > 0 else None
                v = verdict(r["n_ev"], r["O"], oer, b0, pl, pu, gain, per, bdom, r["hi"])
                out(f"   rotations {R}: E_rot {Er:.4f}, median rotated beta "
                    f"{sorted(rb)[len(rb) // 2]:.6f}, p_upper {pu:.4f}, p_lower {pl:.4f}; "
                    f"frozen gates applied post hoc: {v}")
                r["verdict"] = v
            res[(label, stratum, own)] = r
    return res


# ---------------------------------------------------------------- post hoc: early vs late cue
# Added after the maintainer review of #548 (29f9ce2). Not in the frozen plan and not used
# for the verdict. Splits the 1 s cue by the time since the latest wearer onset:
# (t - 0.5, t] ("early") and (t - 1, t - 0.5] with none later ("late"). The other
# covariates are the frozen ones (1 s cue window). T-124 (#124) found no other-voice coda
# within 0.5 s of a wearer coda that copies its complete click sequence.

HALF = U // 2


def design_split(ivs, rs, W, O):
    """Like design(), but x = (early, c, w, o, q, late)."""
    out = []
    for i, R, e in rs:
        tag = ivs[i]["tag"]
        won, wen = W[tag]
        oon, oper = O[tag]
        cnt = Counter()
        ev = None
        for j in R:
            t = ivs[j]["E"] + e
            z, c, w, o, q = covariates(t, ivs[j]["voice"], won, wen, oon, oper)
            early = 1 if count_in(won, t - HALF, t) > 0 else 0
            x = (early, c, w, o, q, z * (1 - early))
            cnt[x] += 1
            if j == i:
                ev = x
        out.append((ivs[i]["date"], cnt, ev))
    return out


def split_counts(D, k):
    O_ = sum(ev[k] for _, _, ev in D)
    E_ = sum(sum(n * x[k] for x, n in cnt.items()) / sum(cnt.values()) for _, cnt, _ in D)
    return O_, E_


def posthoc_split(rows, out=print):
    tdate = tag_dates(rows)
    flagged = flag_duplicates(rows, tdate)
    near = {l for l, c in ipi_classes(rows, signatures(rows, flagged)).items() if c == "near"}
    out("POST HOC early vs late cue (maintainer review): early = wearer onset in (t-0.5, t]; "
        "late = wearer onset in (t-1, t-0.5] and none later")
    res = {}
    which = (0, 1, 2, 3, 4, 5)
    for label, rr in (("frozen cohort", rows), ("IPI-near rows removed", without(rows, near))):
        ivs, _, ctx, _ = build(rr, tdate, flagged)
        W = {t: wearer_index(c["group"], flagged) for t, c in ctx.items()}
        O = {t: other_index(c["group"], flagged) for t, c in ctx.items()}
        for stratum in ("tag", "voice"):
            rs = risk_sets(ivs, stratum)
            D = design_split(ivs, rs, W, O)
            b = fit(D, which)
            dates = sorted({d for d, _, _ in D})
            bs = [fit([x for x in D if x[0] != d], which) for d in dates]
            k = len(bs)
            line = f"{stratum} strata, {label}: events {len(D)}"
            for name, idx in (("early", 0), ("late", 5)):
                O_, E_ = split_counts(D, idx)
                mb = sum(x[idx] for x in bs) / k
                se = math.sqrt((k - 1) / k * sum((x[idx] - mb) ** 2 for x in bs))
                line += (f"; {name} O {O_}, E_own {E_:.4f}, O/E_own {O_ / E_:.4f}, "
                         f"beta {b[idx]:.6f}, HR {math.exp(b[idx]):.4f}, jackknife SE "
                         f"{se:.6f}, HR 95% CI {math.exp(b[idx] - 1.96 * se):.4f} to "
                         f"{math.exp(b[idx] + 1.96 * se):.4f}")
                res[(label, stratum, name)] = dict(O=O_, E=E_, beta=b[idx], se=se)
            out(line)
    return res


def analyse(rows, R=ROTATIONS, out=print, cases=None, jobs=1, sens=True, posthoc=False,
            censor_target=False):
    tdate = tag_dates(rows)
    for t in ("sw115b", "sw133b", "sw134a"):
        if t in tdate and tdate[t] and not tdate[t].startswith("2016"):
            raise ValueError(f"{t} date {tdate[t]} not in 2016")
    flagged = flag_duplicates(rows, tdate)
    ivs0, why0, _, _ = build(rows, tdate, set())
    ivs, why, ctx, dup = build(rows, tdate, flagged, censor_target)
    if censor_target:
        out("POST HOC: a flagged target censors follow-up at its start instead of excluding")
    n_cand = sum(1 for r in rows if r["focal"] != 1)
    out(f"tag dates: {tdate}")
    out(f"duplicate-flagged rows: {len(flagged)}")
    out(f"candidate other-voice rows (incl. unlabelled rows on tags without wearer labels): "
        f"{n_cand}; " + ", ".join(f"{k} {why[k]}" for k in REASONS)
        + f"; sum {sum(why.values())}")
    assert sum(why.values()) == n_cand
    out(f"duplicate rule: {why['duplicate flag']} intervals excluded, {dup['censored']} "
        f"retained intervals censored at a flagged row (retained without the rule: "
        f"{why0['retained']}, events {sum(v['event'] for v in ivs0)})")
    rs = risk_sets(ivs)
    W = {t: wearer_index(c["group"], flagged) for t, c in ctx.items()}
    O = {t: other_index(c["group"], flagged) for t, c in ctx.items()}
    D = design(ivs, rs, W, O)
    n_ev = len(D)
    Ob, Eo = observed(D), e_own(D)
    out(f"retained intervals {len(ivs)}, voices {len({v['voice'] for v in ivs})}, "
        f"events {n_ev}, censored {len(ivs) - n_ev}")
    for key in ("date", "tag"):
        out(f"-- by {key}: intervals, events, O (cue at event), E_own")
        for g in sorted({v[key] for v in ivs}):
            nint = sum(1 for v in ivs if v[key] == g)
            sb = [x for x, (i, _, _) in zip(D, rs) if ivs[i][key] == g]
            out(f"   {g}: {nint}, {len(sb)}, {observed(sb)}, {e_own(sb):.4f}")
    dom_tag, dom_n = Counter(ivs[i]["tag"] for i, _, _ in rs).most_common(1)[0]
    dom_cue = sum(x[2][0] for x, (i, _, _) in zip(D, rs) if ivs[i]["tag"] == dom_tag)
    out(f"dominant tag {dom_tag}: {dom_n} of {n_ev} events, {dom_cue} of {Ob} cue events")
    beta = fit(D, FULL)
    out("full fit beta (" + ", ".join(NAMES) + ") = "
        + ", ".join(f"{b:.6f}" for b in beta) + f"; HR cue {math.exp(beta[0]):.4f}")
    out("base fit beta (" + ", ".join(NAMES[1:]) + ") = "
        + ", ".join(f"{b:.6f}" for b in fit(D, BASE)))
    gain, per = heldout(D)
    out(f"held-out gain {gain:.6f} nats/event")
    for d, (n, g) in per.items():
        out(f"   {d}: events {n}, gain {g:.6f}{'' if n >= 10 else ' (not scored)'}")
    se, bj = jackknife(D)
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    out(f"jackknife SE {se:.6f}; HR 95% CI {lo:.4f} to {hi:.4f}")
    dom_date = Counter(d for d, _, _ in D).most_common(1)[0][0]
    beta_dom = fit([x for x in D if x[0] != dom_date], FULL)
    out(f"without dominant date {dom_date} (refit): beta cue {beta_dom[0]:.6f}, "
        f"HR {math.exp(beta_dom[0]):.4f}")
    p_lower = p_upper = oe_rot = None
    if R > 0:
        rb, rc = run_rotations(ctx, ivs, rs, O, flagged, R, jobs)
        p_lower = (1 + sum(1 for b in rb if b <= beta[0])) / (1 + R)
        p_upper = (1 + sum(1 for b in rb if b >= beta[0])) / (1 + R)
        Er = sum(rc) / R
        oe_rot = Ob / Er if Er > 0 else None
        out(f"rotations {R}: E_rot {Er:.4f}, median rotated beta "
            f"{sorted(rb)[len(rb) // 2]:.6f}, p_upper {p_upper:.4f}, p_lower {p_lower:.4f}")
    else:
        out("rotations 0: p unknown, E_rot unknown")
    out(f"O {Ob}; E_own {Eo:.4f}; O/E_own {Ob / Eo:.4f}; "
        f"O/E_rot {'unknown' if oe_rot is None else f'{oe_rot:.4f}'}")
    v = verdict(n_ev, Ob, oe_rot, beta[0], p_lower, p_upper, gain, per, beta_dom[0], hi)
    out(f"VERDICT: {v}")
    res = dict(verdict=v, beta=beta, gain=gain, O=Ob, E_own=Eo, oe_rot=oe_rot,
               p_lower=p_lower, p_upper=p_upper, n_ev=n_ev, why=why, hi=hi)
    if sens:
        out("-- sensitivity (not used for the verdict)")
        for cw in (U // 2, 2 * U):
            Ds = design(ivs, rs, W, O, cue=cw)
            b = fit(Ds, FULL)
            out(f"cue window {Fraction(cw, U)} s: beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, "
                f"O {observed(Ds)}, E_own {e_own(Ds):.4f}")
        Dn = [x for x, (i, _, _) in zip(D, rs) if ivs[i]["tag"] != "sw061b"]
        b = fit(Dn, FULL)
        out(f"without sw061b (refit): events {len(Dn)}, beta {b[0]:.6f}, "
            f"HR {math.exp(b[0]):.4f}, O {observed(Dn)}, E_own {e_own(Dn):.4f}")
        # own clock from the voice's own last start
        iv2 = [dict(v_, E=v_["own_start"], L=v_["L"] + v_["E"] - v_["own_start"],
                    entry=v_["E"] - v_["own_start"]) for v_ in ivs]
        rs2 = []
        by_tag = defaultdict(list)
        for i, v_ in enumerate(iv2):
            by_tag[v_["tag"]].append(i)
        for tag in sorted(by_tag):
            idx = by_tag[tag]
            for i in idx:
                if iv2[i]["event"]:
                    e = iv2[i]["L"]
                    rs2.append((i, [j for j in idx if iv2[j]["entry"] < e <= iv2[j]["L"]], e))
        D2 = design(iv2, rs2, W, O)
        b = fit(D2, FULL)
        out(f"clock since own last start (delayed entry): beta {b[0]:.6f}, "
            f"HR {math.exp(b[0]):.4f}, O {observed(D2)}, E_own {e_own(D2):.4f}")
        # shared-click screen: censor at the start of an event row sharing a wearer click
        shared = set()
        for t, c in ctx.items():
            shared |= shared_click_lines(c["group"], flagged)
        iv3 = []
        for v_ in ivs:
            if v_["event"] and v_["target"] in shared:
                iv3.append(dict(v_, event=False, target=None))
            else:
                iv3.append(v_)
        rs3 = risk_sets(iv3)
        D3 = design(iv3, rs3, W, O)
        b = fit(D3, FULL)
        out(f"shared-click screen: {sum(1 for a, b_ in zip(ivs, iv3) if a['event'] != b_['event'])}"
            f" events censored; beta {b[0]:.6f}, HR {math.exp(b[0]):.4f}, O {observed(D3)}, "
            f"E_own {e_own(D3):.4f}")
    if posthoc:
        posthoc_report(D, rs, ivs, out)
    if cases:
        with open(cases, "w") as f:
            f.write("tag\tvoice\torigin_line\tE_s\tfollowup_s\tevent\ttarget_line\tz_at_event\n")
            evz = {i: x[2][0] for (i, _, _), x in zip(rs, D)}
            for i, v_ in enumerate(ivs):
                f.write(f"{v_['tag']}\t{'|'.join(v_['voice'])}\t{v_['line']}\t"
                        f"{Fraction(v_['E'], U)}\t{Fraction(v_['L'], U)}\t{int(v_['event'])}\t"
                        f"{v_['target'] if v_['target'] else ''}\t{evz.get(i, '')}\n")
    return res


# ---------------------------------------------------------------- self-tests

def synth_row(line, tag, start_s, gaps_s, focal, date="2015-01-01", whale="2"):
    return make_row(line, tag, len(gaps_s) + 1, [str(g) for g in gaps_s], str(start_s),
                    focal, date, "R", whale)


def synth_tag(tag, mode, seed, date, n=150):
    """Wearer codas every ~2-8 s; one other voice with its own cycle. 'join': after
    about half of the wearer onsets the other voice starts 0.1-0.8 s later (if free);
    'avoid': other starts falling within 1 s after a wearer onset are pushed later."""
    rng = random.Random(seed)
    rows, line = [], seed * 10000
    won, t = [], 10.0
    for _ in range(n):
        t += rng.uniform(2.0, 8.0)
        won.append(round(t, 4))
    for s in won:
        rows.append(synth_row(line, tag, s, [0.2, 0.2, 0.2], 1, date, "1"))
        line += 1
    t, oth = 12.0, []
    while t < won[-1]:
        s = t + 0.5 + rng.expovariate(1 / 4.0)
        if mode == "join":
            k = bisect.bisect_right(won, t + 0.5)
            if k < len(won) and won[k] < s and rng.random() < 0.6:
                s = won[k] + rng.uniform(0.1, 0.8)
        if mode == "avoid":
            k = bisect.bisect_right(won, s) - 1
            while k >= 0 and s - won[k] <= 1.0:
                s = won[k] + 1.0 + rng.uniform(0.05, 0.5)
                k = bisect.bisect_right(won, s) - 1
        s = round(s, 4)
        oth.append(s)
        t = s + 0.4
    for s in oth:
        rows.append(synth_row(line, tag, s, [0.1, 0.1, 0.1], 0, date, "2"))
        line += 1
    return rows


def synth_clock(tag, date, k, n=150):
    """Post hoc (code review): no response to the wearer. Wearer codas every 2 s; voice 2
    starts 0.3 s (+0.05 k) after each wearer onset with a fixed 1.8 s pause; voice 3
    starts 1.5 s after every tenth wearer onset with a fixed 19.8 s pause."""
    rows, line = [], (k + 1) * 10000
    for i in range(n):
        rows.append(synth_row(line, tag, round(10 + 2 * i, 4), [0.2, 0.2], 1, date, "1"))
        line += 1
    for i in range(n - 1):
        rows.append(synth_row(line, tag, round(10.3 + 0.05 * k + 2 * i, 4), [0.1, 0.1], 0,
                              date, "2"))
        line += 1
    for i in range((2 * n - 20) // 20):
        rows.append(synth_row(line, tag, round(11.5 + 20 * i, 4), [0.1, 0.1], 0, date, "3"))
        line += 1
    return rows


def self_test():
    D = "2015-01-01"
    # no look-ahead: an onset after t never enters z; an end after t never enters c
    won, wen = [ticks("10.0")], [ticks("10.6")]
    assert covariates(ticks("9.9999999"), ("A", "R", "2"), won, wen, [], {})[0] == 0
    assert covariates(ticks("10.0"), ("A", "R", "2"), won, wen, [], {})[0] == 1
    assert covariates(ticks("11.0"), ("A", "R", "2"), won, wen, [], {})[0] == 0  # (t-1, t]
    assert covariates(ticks("10.5999"), ("A", "R", "2"), won, wen, [], {})[1] == 0
    assert covariates(ticks("10.6"), ("A", "R", "2"), won, wen, [], {})[1] == 1
    # own onsets never count in o or q
    me = ("A", "R", "2")
    oon = [ticks("5.0"), ticks("9.5")]
    x = covariates(ticks("10.0"), me, [], [], oon, {me: [ticks("9.5")]})
    assert x[4] == 0 and abs(x[3] - math.log(2)) < 1e-12, x
    x = covariates(ticks("10.0"), ("A", "R", "3"), [], [], oon, {me: [ticks("9.5")]})
    assert x[4] == 1 and abs(x[3] - math.log(3)) < 1e-12, x
    # selection path
    rows = [synth_row(2, "A", 0, [0.2, 0.2], 1, D, "1"),            # wearer, copy on B
            synth_row(3, "A", 1, [0.1], 0, D),                      # history touches flag
            synth_row(4, "A", 5, [0.1], 0, D),
            synth_row(5, "A", 100, [0.1] * 41, 0, D),               # unknown end A
            synth_row(6, "A", 104, [0.3, 0.3], 0, D),               # own overlap with next
            synth_row(7, "A", 104.5, [0.1], 0, D),
            synth_row(8, "A", 199, [0.1] * 45, 1, D, "1"),          # unknown-end wearer
            synth_row(9, "A", 203, [0.1], 0, D),                    # origin inside block
            synth_row(10, "A", 209, [0.1], 0, D),
            synth_row(11, "B", 0, [0.2, 0.2], 0, D),                # copy of W on tag B
            synth_row(12, "C", 0, [0.2], 0, D),                     # tag without wearer
            ]
    rows[-1]["focal"] = None
    tdate = tag_dates(rows)
    fl = flag_duplicates(rows, tdate)
    assert fl == {2, 11}, fl
    ivs, why, _, _ = build(rows, tdate, fl)
    assert why["focal unknown"] == 2 and why["unknown end"] == 1, why
    assert why["duplicate flag"] >= 1 and why["own overlap"] == 1, why
    assert why["origin blocked"] == 1, why
    assert sum(why.values()) == sum(1 for r in rows if r["focal"] != 1), why
    assert not any(v["line"] == 3 for v in ivs)
    # a flagged row starting after the origin censors follow-up, not excludes
    rows4 = [synth_row(2, "A", 100, [0.1], 0, D), synth_row(3, "A", 106, [0.1], 0, D),
             synth_row(4, "A", 103, [0.2, 0.2], 1, D, "1"),
             synth_row(5, "B", 103, [0.2, 0.2], 0, D)]
    t4 = tag_dates(rows4)
    f4 = flag_duplicates(rows4, t4)
    assert f4 == {4, 5}
    iv4, w4, _, d4 = build(rows4, t4, f4)
    v = [x for x in iv4 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows4[2]["start"] and d4["censored"] == 1, v
    # flagged target is excluded (plan: duplicate flag); unflagged target is an event
    rows5 = [synth_row(2, "A", 100, [0.1], 0, D), synth_row(3, "A", 103, [0.2, 0.2], 0, D),
             synth_row(4, "B", 103, [0.2, 0.2], 1, D, "1"), synth_row(5, "A", 90, [0.2], 1, D, "1")]
    t5 = tag_dates(rows5)
    f5 = flag_duplicates(rows5, t5)
    iv5, w5, _, _ = build(rows5, t5, f5)
    assert not any(v["line"] == 2 for v in iv5) and w5["duplicate flag"] == 2, w5
    iv5, w5, _, _ = build(rows5, t5, set())
    v = [x for x in iv5 if x["line"] == 2][0]
    assert v["event"] and v["target"] == 3
    iv5, w5, _, _ = build(rows5, t5, f5, censor_target=True)
    v = [x for x in iv5 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows5[1]["start"] and w5["duplicate flag"] == 1
    # unknown-end wearer row censors follow-up at its last known click
    rows3 = [synth_row(2, "A", 0, [0.1], 0, D), synth_row(3, "A", 9, [0.1], 0, D),
             synth_row(4, "A", 3, [0.1] * 41, 1, D, "1")]
    iv3, _, _, _ = build(rows3, tag_dates(rows3), set())
    v = [x for x in iv3 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows3[2]["last"], v
    # cluster end censors (no annotation after the cluster is not silence)
    rows6 = [synth_row(2, "A", 0, [0.1], 0, D), synth_row(3, "A", 0.5, [0.1], 1, D, "1"),
             synth_row(4, "A", 50, [0.1], 0, D)]
    iv6, _, _, _ = build(rows6, tag_dates(rows6), set())
    v = [x for x in iv6 if x["line"] == 2][0]
    assert not v["event"] and v["E"] + v["L"] == rows6[1]["end"], v
    # Newton fit vs grid optimum (one covariate)
    Dx = [("d", Counter({(1, 0, 0, 0, 0): 1, (0, 0, 0, 0, 0): 2}), (1, 0, 0, 0, 0)),
          ("d", Counter({(1, 0, 0, 0, 0): 1, (0, 0, 0, 0, 0): 1}), (0, 0, 0, 0, 0)),
          ("d", Counter({(1, 0, 0, 0, 0): 2, (0, 0, 0, 0, 0): 1}), (1, 0, 0, 0, 0))]
    b = fit(Dx, (0,))
    grid = max((loglik(Dx, (0,), [x / 1000]) - 0.5 * (x / 1000) ** 2, x / 1000)
               for x in range(-5000, 5001))
    assert abs(grid[1] - b[0]) < 2e-3, (grid, b)
    # planted joining and planted reverse (avoidance)
    for mode, sign in (("join", 1), ("avoid", -1)):
        rows = []
        for k in range(6):
            rows += synth_tag(f"T{k}", mode, 100 + k, f"2015-0{k + 1}-01")
        res = analyse(rows, R=19, out=lambda s: None, sens=False)
        assert (res["beta"][0] > 0) == (sign > 0), (mode, res["beta"])
        if mode == "avoid":
            assert res["verdict"] != "supported", res["verdict"]
    # zero rotations: p unknown, never supported
    rows = []
    for k in range(6):
        rows += synth_tag(f"T{k}", "join", 200 + k, f"2015-0{k + 1}-01")
    res = analyse(rows, R=0, out=lambda s: None, sens=False)
    assert res["p_upper"] is None and res["verdict"] != "supported", res["verdict"]
    assert verdict(500, 100, 1.5, 1.0, 0.99, None, 0.1, {"d": (50, 0.1)}, 1.0, 3.0) != "supported"
    assert verdict(500, 100, 1.5, -0.5, 0.01, 0.99, -0.1, {"d": (50, -0.1)}, -0.5, 0.9) == "refuted"
    assert verdict(500, 100, 0.9, 1.0, 0.99, 0.001, 0.1, {"d": (50, 0.1)}, 1.0, 3.0) == "evidence gap"
    # post hoc (code review): voice-specific clocks, no response. The frozen tag-pooled
    # model calls this "supported"; voice strata must not find a cue effect.
    rows = []
    for k in range(6):
        rows += synth_clock(f"T{k}", f"2015-0{k + 1}-01", k)
    res = analyse(rows, R=19, out=lambda s: None, sens=False)
    assert res["verdict"] == "supported" and res["beta"][0] > 1, res["verdict"]
    td = tag_dates(rows)
    rv = quick(rows, td, set(), stratum="voice")
    assert abs(rv["beta"][0]) < 1e-6 and rv["O"] == round(rv["E_own"], 9), rv["beta"]
    # the own-rate covariate alone does not remove this artefact (HR about 7.8)
    assert quick(rows, td, set(), stratum="tag", own=True)["beta"][0] > 1
    # planted joining still survives voice strata and the own-rate covariate
    rows = []
    for k in range(6):
        rows += synth_tag(f"T{k}", "join", 100 + k, f"2015-0{k + 1}-01")
    td = tag_dates(rows)
    for st, own in (("voice", False), ("tag", True), ("voice", True)):
        assert quick(rows, td, set(), stratum=st, own=own)["beta"][0] > 0.3, (st, own)
    # post hoc (maintainer review): early + late cue counts add up to the 1 s cue counts
    fl = flag_duplicates(rows, td)
    sp = posthoc_split(rows, out=lambda s: None)
    for st in ("tag", "voice"):
        r1 = quick(rows, td, fl, stratum=st)
        e, l_ = sp[("frozen cohort", st, "early")], sp[("frozen cohort", st, "late")]
        assert e["O"] + l_["O"] == r1["O"], st
        assert abs(e["E"] + l_["E"] - r1["E_own"]) < 1e-9, st
    # post hoc helpers (review): coda IPI skips 0, 65535 and blanks; removal keeps clusters
    assert coda_ipi(["3.1", "0.0", "65535", "3.3", " ", ""]) == Fraction(16, 5)
    assert coda_ipi(["0", "65535"]) is None
    r0 = synth_row(2, "A", 0, [0.1], 0, D)
    assert without([r0], {2})[0]["focal"] == -1 and r0["focal"] == 0
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=ROTATIONS)
    ap.add_argument("--cases")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--posthoc-target", action="store_true",
                    help="post hoc: a flagged target censors instead of excluding")
    ap.add_argument("--posthoc", action="store_true",
                    help="post hoc: also fit the dominant tag sw061b alone")
    ap.add_argument("--posthoc-ipi", action="store_true",
                    help="post hoc (review): IPI-near other voices removed / alone, "
                         "with per-tag-matched random draws; skips the frozen run")
    ap.add_argument("--draws", type=int, default=DRAWS)
    ap.add_argument("--posthoc-strata", action="store_true",
                    help="post hoc (review): tag x activity-cluster baseline; skips the frozen run")
    ap.add_argument("--posthoc-voice", action="store_true",
                    help="post hoc (code review): recipient-specific baselines (voice strata, "
                         "own-rate covariate), with --rotations; skips the frozen run")
    ap.add_argument("--posthoc-split", action="store_true",
                    help="post hoc (maintainer review): cue split at 0.5 s since the latest "
                         "wearer onset; skips the frozen run")
    a = ap.parse_args()
    if a.test:
        self_test()
        return
    if not a.root:
        sys.exit("give the input directory D")
    rows = load(Path(a.root), manifest())
    if a.posthoc_strata:
        posthoc_strata(rows)
        return
    if a.posthoc_split:
        posthoc_split(rows)
        return
    if a.posthoc_voice:
        posthoc_voice(rows, a.rotations, jobs=a.jobs)
        return
    if a.posthoc_ipi:
        posthoc_ipi(rows, jobs=a.jobs, draws=a.draws)
        return
    analyse(rows, a.rotations, cases=a.cases, jobs=a.jobs, posthoc=a.posthoc,
            censor_target=a.posthoc_target)


if __name__ == "__main__":
    main()
