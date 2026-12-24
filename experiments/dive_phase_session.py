"""T-373 within-baseline-episode robustness scorer.

python -I experiments/dive_phase_session.py mtab.Rd Supplementary_data.Rdata
"""
from __future__ import annotations
import hashlib
import importlib.util
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rdata

_spec = importlib.util.spec_from_file_location("dive_phase", Path(__file__).with_name("dive_phase.py"))
dp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dp)

PINS = ["966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"]


def load_episodes(paths):
    out = {}
    for si, path in enumerate(paths):
        if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[si]:
            raise ValueError(f"{path.name}: SHA-256 mismatch")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            d = rdata.conversion.convert(rdata.parser.parse_file(path))
        m = d["mtab"]
        if si == 0:
            who = m["Tag_ID"].astype(str).to_numpy()
            t = m["Start_UTC"].to_numpy(float)
            labels = m["Session"].astype(str).to_numpy()
            eligible = labels == "Baseline"
        else:
            who = m["ind"].astype(str).to_numpy()
            t = m["datetime"].to_numpy(float)
            eligible = np.asarray(d["fitBool_baseline"]).astype(bool)
            labels = np.where(eligible, "Baseline", "Outside")
        for tag in sorted(set(who)):
            ix = np.flatnonzero(who == tag)
            ix = ix[np.argsort(t[ix], kind="stable")]
            ids = np.full(len(ix), -1, int)
            episode = -1
            prev_label = None
            prev_t = None
            for j, raw_i in enumerate(ix):
                label = labels[raw_i]
                if eligible[raw_i]:
                    if prev_t is None or abs((t[raw_i] - prev_t) - 60.0) > 0.5 or label != prev_label:
                        episode += 1
                    ids[j] = episode
                prev_t, prev_label = t[raw_i], label
            out[tag] = {float(t[raw_i]): int(ids[j]) for j, raw_i in enumerate(ix)}
    return out


def summarize_cases(paths):
    # Reuse only the published T-373 case constructor; episode assignment and scoring are new.
    tags = {}
    episodes = load_episodes(paths)
    names_by_date = [x[2] for x in dp.DATES]
    all_rows = []
    by_date_n = Counter()
    reason_totals = Counter()
    for di, (_, _, names) in enumerate(dp.DATES):
        for b in names:
            rec = dp.Recipient(tags[b])
            for a in names:
                if a == b:
                    continue
                caller = dp.Caller(tags[a])
                y, phase, reasons, (u, _, _) = dp.build(caller, rec)
                reason_totals.update(dp.REASONS[int(r)] for r in reasons)
                for k, (yy, ph, when) in enumerate(zip(y, phase, u)):
                    i = int(np.searchsorted(rec.d[:-1], when))
                    ra = int(caller.reference(np.array([when]))[2][0])
                    b_ep = episodes[b]
                    a_ep = episodes[a]
                    bi = int(rec.rows[i])
                    bj = int(rec.rows[i + 1])
                    b_hist = list(rec.rows[max(0, i - 3):i + 2])
                    b_ids = [b_ep.get(float(rec.t[q]), -1) for q in b_hist]
                    m = int(np.searchsorted(caller.ls, when - 600.0 + dp.EPS, side="right"))
                    lo = max(0, m - 4)
                    a_hist = list(caller.lrow[lo:m])
                    a_hist.append(ra)
                    a_ids = [a_ep.get(float(caller.t[q]), -1) for q in a_hist]
                    why = []
                    if not b_ids or b_ids[0] < 0 or len(set(b_ids)) != 1:
                        why.append("B outcome/own-clock crosses episode")
                    if not a_ids or a_ids[0] < 0 or len(set(a_ids)) != 1:
                        why.append("A reference/period crosses episode")
                    ep_key = (a, a_ids[0] if a_ids else -1)
                    all_rows.append(dict(date=di, a=a, b=b, y=float(yy), phase=float(ph),
                                         u=float(when), key=(di, b, float(when)),
                                         core=not why, reason="; ".join(why), ep=ep_key))
                    by_date_n[di] += 1
    return all_rows, reason_totals


def weights(rows):
    count = Counter(r["key"] for r in rows)
    # Repeated caller comparisons split one cycle's weight. Each date
    # then contributes equally, regardless of how many callers it has.
    perdate = Counter(date for date, _, _ in count)
    ndates = len(perdate)
    return np.array([1.0 / count[r["key"]] / perdate[r["date"]] / ndates for r in rows])


def score(rows, phases=None, drop=None, date_floor=8):
    groups = sorted(set(r["date"] for r in rows))
    y = np.array([r["y"] for r in rows])
    p = np.array([r["phase"] for r in rows]) if phases is None else phases
    g = np.array([r["date"] for r in rows])
    w = weights(rows)
    out = {}
    for d in groups:
        if drop == d:
            continue
        tr, te = g != d, g == d
        if drop is not None:
            tr &= g != drop
        if not te.any() or tr.sum() < 10:
            continue
        xtr = np.column_stack([np.ones(tr.sum()), np.sin(p[tr]), np.cos(p[tr])])
        xte = np.column_stack([np.ones(te.sum()), np.sin(p[te]), np.cos(p[te])])
        sw = np.sqrt(w[tr])
        coef, *_ = np.linalg.lstsq(xtr * sw[:, None], y[tr] * sw, rcond=None)
        mean = float(np.sum(w[tr] * y[tr]) / np.sum(w[tr]))
        e0 = float(np.sum(w[te] * (y[te] - mean) ** 2))
        e1 = float(np.sum(w[te] * (y[te] - xte @ coef) ** 2))
        out[d] = (e0, e1, 1 - e1 / e0 if e0 else float("nan"), int(len(set(r["key"] for r in rows if r["date"] == d))))
    support = [d for d, v in out.items() if v[3] >= date_floor and np.isfinite(v[2])]
    mean_skill = float(np.mean([out[d][2] for d in support])) if support else float("nan")
    return out, support, mean_skill


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: dive_phase_session.py mtab.Rd Supplementary_data.Rdata")
    paths = [Path(x) for x in sys.argv[1:]]
    # Compatible local staging uses mtab.Rd and Supplementary_data.Rdata beside one another.
    # Load T-373 source rows with its checked parser, independent of current working directory.
    tags = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        old = rdata.conversion.convert(rdata.parser.parse_file(paths[0]))
        new = rdata.conversion.convert(rdata.parser.parse_file(paths[1]))
    m = old["mtab"]
    for tag in sorted(set(m["Tag_ID"].astype(str))):
        pick = m["Tag_ID"].astype(str).to_numpy() == tag
        tags[tag] = dp.Tag(tag, m["Start_UTC"].to_numpy(float)[pick],
                           m["depth_first"].to_numpy(float)[pick],
                           (m["Session"].astype(str).to_numpy()[pick] == "Baseline"),
                           m["RC_prop"].to_numpy(float)[pick])
    m = new["mtab"]
    base = np.asarray(new["fitBool_baseline"]).astype(bool)
    for tag in sorted(set(m["ind"].astype(str))):
        pick = m["ind"].astype(str).to_numpy() == tag
        tags[tag] = dp.Tag(tag, m["datetime"].to_numpy(float)[pick], m["depth_first"].to_numpy(float)[pick], base[pick])
    episodes = load_episodes(paths)
    rows = []
    original_reasons = Counter()
    for di, (_, _, names) in enumerate(dp.DATES):
        for b in names:
            rec = dp.Recipient(tags[b])
            for a in names:
                if a == b:
                    continue
                caller = dp.Caller(tags[a])
                y, ph, rs, (u, _, _) = dp.build(caller, rec)
                original_reasons.update(dp.REASONS[int(r)] for r in rs)
                for yy, pp, when in zip(y, ph, u):
                    i = int(np.searchsorted(rec.d[:-1], when))
                    ra = int(caller.reference(np.array([when]))[2][0])
                    b_ids = [episodes[b].get(float(tags[b].t[q]), -1) for q in rec.rows[max(0, i-3):i+2]]
                    mconf = int(np.searchsorted(caller.ls, when - 600.0 + dp.EPS, side="right"))
                    a_ids = [episodes[a].get(float(tags[a].t[q]), -1) for q in caller.lrow[max(0,mconf-4):mconf]]
                    a_ids.append(episodes[a].get(float(tags[a].t[ra]), -1))
                    why = []
                    if not b_ids or b_ids[0] < 0 or len(set(b_ids)) != 1: why.append("B")
                    if not a_ids or a_ids[0] < 0 or len(set(a_ids)) != 1: why.append("A")
                    rows.append(dict(date=di,a=a,b=b,y=float(yy),phase=float(pp),u=float(when),key=(di,b,float(when)),core=not why,reason="/".join(why),ep=(a,a_ids[0] if a_ids else -1)))
    print("T373 first-failure inventory", dict(original_reasons))
    print("T373 original eligible ordered-pair cases:", len(rows), "distinct B cycles:", len(set(r['key'] for r in rows)))
    core = [r for r in rows if r['core']]
    boundary = [r for r in rows if not r['core']]
    print("episode core",len(core),"distinct B cycles",len(set(r['key'] for r in core)))
    print("boundary dependent",len(boundary),"reasons",dict(Counter(r['reason'] for r in boundary)))
    for label, sub in (("all eligible",rows),("episode core",core),("boundary dependent",boundary)):
        if not sub: continue
        result,supported,mean=score(sub)
        print(label,"date n/cycles/skill/e0/e1")
        for d,(e0,e1,s,n) in sorted(result.items()):
            print(dp.DATES[d][0],len([r for r in sub if r['date']==d]),n,f"{s:+.9f}",f"{e0:.9f}",f"{e1:.9f}")
        print("supported",[dp.DATES[d][0] for d in supported],"equal-date skill",f"{mean:+.9f}")
        # e0 and e1 already carry equal date weights. Recover a pooled
        # per-cycle diagnostic by weighting each date by its cycle count.
        pooled_e0 = sum(v[0] * v[3] for v in result.values())
        pooled_e1 = sum(v[1] * v[3] for v in result.values())
        if pooled_e0:
            print(label, "pooled cycle skill", f"{1 - pooled_e1 / pooled_e0:+.9f}")
        if label == "episode core":
            for omitted in supported:
                deleted = score(sub, drop=omitted)[2]
                print("omitting", dp.DATES[omitted][0], "skill", f"{deleted:+.9f}")
            rng=np.random.default_rng(20261223)
            keys=defaultdict(list)
            for j,r in enumerate(sub): keys[(r['date'],r['a'],r['b'],r['ep'])].append(j)
            null=[]
            base=np.array([r['phase'] for r in sub])
            groups=[idx for _,idx in sorted(keys.items())]
            for _ in range(199):
                q=base.copy()
                for idx in groups:
                    if len(idx)>1:
                        q[idx]=np.roll(q[idx],int(rng.integers(1,len(idx))))
                null.append(score(sub,q)[2])
            for draw, skill in enumerate(null, 1):
                print("rotation", draw, f"{skill:+.9f}")
            exceed=sum(x>=mean-1e-12 for x in null)
            tail=(1+exceed)/200
            print("rotation draws",len(null),"at least observed",exceed,"add-one",f"{tail:.6f}","95th",f"{np.nanpercentile(null,95):+.9f}")

if __name__ == '__main__':
    main()
