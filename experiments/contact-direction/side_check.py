"""Outcome-blind role screen and retrospective sign bounds for T-2480."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import signal_side as acoustic
import motion
import run


def calibration(centres, excluded):
    rows = [xy for rec, xy in centres.items() if rec != excluded]
    if len(rows) < 3:
        return None
    x, y = np.array(rows).T
    if np.ptp(x) == 0:
        return None
    b, d0 = np.polyfit(x, y, 1)
    return (b, d0) if b > 0 else None


def label(d, h, k, model):
    if model is None:
        return "calibration", 0
    scale, offset = model
    q = d - offset
    if abs(q) > scale + 1.5:
        return "physical", 0
    if not k or abs(q) <= scale*np.sqrt(max(0., 1-k*k)) + 1.5:
        return "cone", 0
    if abs(q-scale*h[0]) <= 4:
        return "near_wearer", 0
    return "ok", int(np.sign(q*k))


def roles(rows, data, read):
    measurements = {}
    refs = defaultdict(list)
    for a in rows:
        reason, d, _ = read(a, a.tick+10)
        if d is not None:
            h, k = acoustic.orientation(data, a.tick)
            if a.wearer:
                refs[a.rec].append((h[0], d))
            measurements[a.line] = (d, h, k)
        else:
            measurements[a.line] = reason
    centres = {key:np.median(v,axis=0) for key,v in refs.items() if len(v)>=5}
    out, signs = {}, {}
    for mode in ("fixed", "omit_chunk"):
        total = dict(wearer=Counter(), other=Counter())
        by_rec = defaultdict(lambda: dict(wearer=Counter(),other=Counter()))
        signs[mode] = {}
        for a in rows:
            role = "wearer" if a.wearer else "other"
            stats = total[role]
            stats["starts"] += 1
            if motion.history(data,a.tick) is None:
                stats["motion"] += 1
                continue
            v = measurements[a.line]
            if isinstance(v,str):
                stats[v] += 1
                continue
            group = by_rec[a.rec.split("_")[-1]][role]
            group["measured"] += 1
            stats["measured"] += 1
            if mode == "fixed":
                why, side = acoustic.classify(*v)
            else:
                why, side = label(*v,calibration(centres,a.rec))
            signs[mode][a.line] = side
            group["pass"] += int(side!=0)
            stats[why] += 1
        for stats in total.values():
            assert sum(stats.values()) == 2*stats["starts"]+stats["measured"]
        directions = Counter()
        for group in by_rec.values():
            w, o = group["wearer"], group["other"]
            if min(w["measured"],o["measured"]):
                v = o["pass"]*w["measured"]-w["pass"]*o["measured"]
                directions["other" if v>0 else "wearer" if v<0 else "tie"] += 1
        out[mode] = dict(total=total, chunks=by_rec, higher_pass_rate=directions)
    return out, signs


def sign_bounds(p, s, residual, group):
    """Enumerate label changes. The activation gate must change too."""
    base = motion.loss(residual,0).mean()
    auto = motion.loss(residual,motion.reversal(p)).mean()
    unique, idx = np.unique(group,return_inverse=True)
    summary = {}
    for level, n, ids in [("row",len(p),np.arange(len(p))),("chunk",len(unique),idx)]:
        best, win = {}, []
        for flips in product((1,-1),repeat=n):
            count = flips.count(-1)
            signs = s*np.asarray(flips)[ids]
            err = motion.loss(residual,motion.correction(p,signs)).mean()
            best[count] = max(best.get(count,-np.inf),base-err)
            if err < min(base,auto)-1e-10:
                win.append(count)
        summary[level] = dict(vectors=2**n, better_than_both=len(win),
                              fewest=min(win,default=None),
                              best_gain_by_number_changed=[best[k] for k in range(n+1)])
    a = s*(s*p<=-3)
    ok = np.max(np.abs(np.r_[residual,residual-45*a])) < 180
    linear, curvature = 2*np.mean(a*residual),np.mean(a*a)
    if ok:
        assert abs(5*linear-25*curvature-summary["row"]["best_gain_by_number_changed"][0])<1e-8
    summary["step"] = dict(no_wrap=bool(ok),linear=linear,active_fraction=curvature,
                           all_positive_lose=bool(ok and linear<=0 and curvature>0))
    return summary


def analyse(root):
    run.verify(root)
    tags = ["sw"+stem[5:] for stem in motion.DATES]
    marked = acoustic.marks(root,tags+[motion.TARGET])
    rows = marked[motion.TARGET]
    data = motion.load(root,"sw15_061b")
    read = acoustic.prefix_reader(root,rows)
    out, signs = roles(rows,data,read)
    trials, _ = motion.collect(rows,data,read)
    assert len(trials)==8
    same = Counter(same=0,uncertain=0,reversed=0)
    for v in trials:
        assert signs["fixed"][v.row.line] == v.side
        new = signs["omit_chunk"][v.row.line]
        same["same" if new==v.side else "uncertain" if not new else "reversed"] += 1
    out["retained"] = same
    train = [v for stem,tag in zip(motion.DATES,tags,strict=True)
             for v in motion.collect(marked[tag],motion.load(root,stem))[0]]
    p = np.array([v.x[1] for v in trials])
    s = np.array([v.side for v in trials])
    e = motion.wrap(np.array([v.y for v in trials])-motion.fit(train)(trials))
    out["bounds"] = sign_bounds(p,s,e,[v.row.rec for v in trials])
    return out


if __name__=="__main__":
    root,out = map(Path,sys.argv[1:])
    result = analyse(root)
    out.mkdir(parents=True,exist_ok=True)
    run.write(out,"side-check.json",result)
    print(result["retained"],result["bounds"])
