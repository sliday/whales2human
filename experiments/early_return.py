"""T02 #2541. Predict a mark 300-800 ms ahead, keeping earlier starts as misses."""
import csv
import importlib.util
import sys
from bisect import bisect_left
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

spec = importlib.util.spec_from_file_location("edge", Path(__file__).with_name("click-edge")/"score.py")
edge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edge)
wj, U = edge.sc.wj, edge.U
HALF = U//2
LEAD = 3*U//10
DURATION = 8*U//10
GROUP = {"2015-04-01": "2015-03-31", "2016-05-13": "2016-05-12"}


def outcome(v, elapsed):
    remaining = v["L"]-elapsed
    if remaining < 0:
        return "ended"
    if not v["event"]:
        return "short" if remaining < DURATION else "other"
    if remaining < LEAD:
        return "early"
    return "target" if remaining < DURATION else "other"


def breaks(marks, t):
    """Distinct pooled times. Never inspect a later click to recognize the first."""
    i, j = bisect_left(marks, t-U), bisect_left(marks, t)
    if i == j:
        return (0,)*6
    a, b = marks[i], marks[j-1]
    k = bisect_left(marks, a-HALF)
    recent, displaced = i == k, k == bisect_left(marks, a-U)
    return np.log1p(j-i), (t-a)/U, (t-b)/U, recent, displaced, recent and j-i >= 3


def issues(root):
    rows, dates, flags = edge.sc.load(root)
    edge.sc.add_roles(root, rows)
    waits, why, ctx, _ = wj.build(rows, dates, flags)
    print("origins", dict(why), "targets", sum(w["event"] for w in waits))
    assert (len(waits), sum(w["event"] for w in waits)) == (1002, 959)
    with wj.checked(root, "deployments.csv", {"deployments.csv": edge.WEAR}).open() as f:
        wear = {"sw"+r["tag"][-4:]: ((int(r["on_whale_s"])+90)*U,
                (int(r["off_whale_s"])-30)*U) for r in csv.DictReader(f)}
    lost = Counter()
    keys, x, labels, motion = [], [], [], []
    for tag, context in sorted(ctx.items()):
        ws = [w for w in waits if w["tag"] == tag]
        if not ws or tag in edge.SKIP:
            lost["skip waits"] += len(ws)
            continue
        group = sorted(context["group"], key=lambda r: (r["start"], r["line"]))
        by_line = {r["line"]: r for r in group}
        due, ends = {}, {}
        for _, end, cluster in context["clusters"]:
            ends.update({r["line"]: end for r in cluster})
            b = [r for r in cluster if r["focal"] == 1]
            for prev, last in zip(b, b[1:]):
                d = last["start"] - prev["start"]
                if 3*HALF <= d <= 8*U:
                    due[last["line"]] = (last["start"]+d)/U
        history = edge.history(group)
        a = sorted(q for r in group if r["focal"] == 0 for q in r["clicks"])
        triples = [(r["start"], r["clicks"][2]) for r in group
                   if r["focal"] == 0 and len(r["clicks"]) >= 3]
        any_mark = sorted({q for r in group for q in r["clicks"]})
        lo, hi = wear[tag]
        times = []
        for w in ws:
            r = by_line[w["line"]]
            for k in range(3, 21):
                label = outcome(w, k*HALF)
                if label == "ended":
                    lost["after stop"] += 21-k
                    break
                t = w["E"]+k*HALF
                if label == "short":
                    lost["short"] += 1
                    continue
                if not lo <= t <= hi-DURATION:
                    lost["wear"] += 1
                    continue
                h = history(t, due.get(r["line"]), (t-k*HALF-r["start"])/U)
                recent = bisect_left(a, t) > bisect_left(a, t-U)
                old = bisect_left(a, t-8*U) > bisect_left(a, t-9*U)
                pooled = bisect_left(any_mark, t) > bisect_left(any_mark, t-U)
                assert h[8] == 0 or recent
                assert pooled or not recent
                # Diagnostic only. These last three columns stay out of the main fits.
                limit = t+13*U//10
                future = bisect_left(a, limit) > bisect_left(a, t+LEAD)
                x.append([*h, recent, old, pooled, future, ends[r["line"]] >= limit, w["target"] or 0])
                times.append(t)
                labels.append(label)
                keys.append((w["date"], tag, w["line"], k/2))
        if times:
            sensor = edge.sensor(root, tag)
            rate, p = sensor[:2]
            m = edge.motion(times, *sensor)
            motion.append(np.stack([m[:, j*9:j*9+9] for j in (0, edge.LAGS.index(100))], axis=1))
            # Pressure after issue is used only to audit coverage on fixed predictions.
            for features, t in zip(x[-len(times):], times):
                i, j = (-(-q*rate//(2*U)) for q in (t-U, t+13*U//10))
                features.append(0 <= i < j <= len(p) and np.all((p[i:j] >= 2) & (p[i:j] <= 200)))
                features.extend(breaks(any_mark, t))
                features.append(any(t-U <= start <= third < t for start, third in triples))
    motion = np.vstack(motion)
    keep = np.isfinite(motion).all(axis=(1, 2))
    lost["missing"] = int(sum(~keep))
    assert sum(lost.values())+17*lost["skip waits"]+sum(keep) == 18*len(waits)
    print("grid", dict(lost))
    return [k for k, ok in zip(keys, keep) if ok], np.array(labels)[keep], np.array(x)[keep], motion[keep]


def predict(x, y, train):
    z = x[train]
    sd = z.std(axis=0)
    sd[sd <= 1e-10] = 1
    z = (x-z.mean(axis=0))/sd
    a, b = z[train], y[train]

    def objective(coef):
        w = coef[1:]
        u = coef[0]+a@w
        r = expit(u)-b
        loss = np.mean(np.logaddexp(0, u)-b*u) + .005*(w@w)
        return loss, np.r_[r.mean(), a.T@r/len(b)+.01*w]

    fit = minimize(objective, np.zeros(1+z.shape[1]), jac=True, method="L-BFGS-B",
                   options={"gtol": 1e-10, "ftol": 1e-14})
    assert fit.success and abs(fit.jac).max() < 1e-6
    return fit.x[0]+z[~train]@fit.x[1:], fit.x[-1]


def folds(keys, labels, x, motion, fast=False, proxy=False):
    y = (labels == ("early" if fast else "target")).astype(float)
    groups = np.array([GROUP.get(d, d) for d, *_ in keys])
    age = np.array([t for *_, t in keys])
    own = np.column_stack((age[:, None] == np.arange(3, 21)/2, x[:, [0, 1, 2, 5, 6, 7]], motion))
    context = np.column_stack((own, x[:, [3, 4]]))
    if proxy:
        assert fast
        pool = np.column_stack((context, x[:, 11], x[:, 16:19]))
        models = [own, context, np.column_stack((pool, x[:, 19])),
                  np.column_stack((context, x[:, 11])), pool]
        models += [np.column_stack((pool, z)) for z in (x[:, 20], x[:, 21], x[:, 8] > 0)]
    else:
        models = [own, context]+[np.column_stack((context, col))
                                  for col in (x[:, 9], x[:, 10], x[:, 11], x[:, 8] > 0)]
        if fast:
            models.append(np.column_stack((context, x[:, 12])))
    out = np.empty((len(y), len(models)))
    signs = {}
    for d in np.unique(groups):
        test = groups == d
        for j, design in enumerate(models):
            out[test, j], slope = predict(design, y, ~test)
            if j == 2:
                signs[str(d)] = float(slope)
    return groups, np.logaddexp(0, out)-y[:, None]*out, (expit(out)-y[:, None])**2, signs


def average(groups, values):
    return np.mean([values[groups == g].mean(0) for g in np.unique(groups)], 0)


def coverage(x, groups, loss, early, target, cue, fast):
    wet = x[:, 15] > 0
    for label, mask in (("2-200m", wet), ("remainder", ~wet)):
        if mask.any():
            print(label, mask.sum(), early[mask].sum(), target[mask].sum(),
                  "log", average(groups[mask], loss[mask]))
    if not fast:
        return
    before = {r[14]: int(r[9]) for r in x[target]}
    changes = Counter((before[r[14]], int(r[9])) for r in x[early] if r[14] in before)
    print("same starts", dict(changes))
    gains = []
    active = 0
    for g in np.unique(groups[wet]):
        use = wet & (groups == g)
        active += int(early[use].any() and cue[use].any())
        gains.append((loss[use, 1]-loss[use, 2]).mean())
        print("depth", g, use.sum(), "early", early[use].sum(), "gain", round(gains[-1], 8))
    if len(gains) > 1:
        d = (sum(gains)-np.array(gains))/(len(gains)-1)
        print("depth deletion range", min(d), max(d))
    if active < 8:
        print("depth inconclusive", active)
    else:
        v = average(groups[wet], loss[wet])
        print("depth", active, "pass", v[1]-v[2] >= .002298/2 and v[2] < min(v[0], v[-1]))


def compare(keys, labels, x, motion, fast=False):
    dates = np.array([k[0] for k in keys])
    early, target, cue = labels == "early", labels == "target", x[:, 9] > 0
    groups, loss, brier, signs = folds(keys, labels, x, motion[:, 0], fast)
    print("early diagnostic" if fast else "primary")
    print("loss order B, context, recent, displaced, pooled, opening"+(", future" if fast else ""))
    for d in np.unique(dates):
        k = dates == d
        print(d, int(k.sum()), int(early[k].sum()), int(target[k].sum()), int(cue[k].sum()),
              "log", loss[k].mean(0), "Brier", brier[k].mean(0))
    print("slopes", signs)
    for q in (False, True):
        print("recent", q, dict(Counter(labels[cue == q].tolist())))
    main, bs = average(groups, loss), average(groups, brier)
    print("all", len(keys), "log", main, "Brier", bs)
    delta = loss[:, 1]-loss[:, 2]
    worst = min(range(len(keys)), key=lambda j: (delta[j], keys[j][1:]))
    print("worst", keys[worst], labels[worst], loss[worst, 1:3])
    gains = [delta[groups == g].mean() for g in signs]
    deleted = [np.mean(gains[:j]+gains[j+1:]) for j in range(len(gains))]
    print("gains", np.array(gains), "fixed deletions", np.array(deleted))
    if fast:
        both = set(x[early, 14]) & set(x[target, 14])
        print("distinct returns in both bands", len(both))
        keep = x[:, 13] > 0
        restricted = average(groups[keep], loss[keep])
        print("cluster to 1.3", keep.sum(), "log", restricted)
    else:
        keep = ~early
        print("discard early", keep.sum(), "log", average(groups[keep], loss[keep]))
    parts = average(groups, delta[:, None]*np.column_stack((early, target, ~(early | target))))
    assert abs(parts.sum()-(main[1]-main[2])) < 1e-10
    print("gain from early, target, other", parts)
    robust = True
    for name, k, lag in (("no March 2", dates != "2015-03-02", 0),
                         ("earlier sensors", np.ones(len(keys), bool), 1)):
        g, l, b, _ = folds([t for t, ok in zip(keys, k) if ok], labels[k], x[k], motion[k, lag], fast)
        v = average(g, l)
        print(name, k.sum(), "log", v, "Brier", average(g, b))
        robust &= v[2] < v[1]
    endpoint = early if fast else target
    eligible = sum(cue[groups == g].any() and endpoint[groups == g].any() for g in signs)
    enough = target.sum() >= 100 and early.sum() >= 50 and eligible >= 8
    passed = (2*sum(s > 0 for s in signs.values()) > len(signs)
              and min(main[:2])-main[2] >= .001 and bs[2] < min(bs[:2])
              and main[2] < main[3] and 2*sum(g > 0 for g in gains) > len(gains)
              and min(deleted) > 0 and robust)
    print("target early groups", target.sum(), early.sum(), eligible)
    if fast:
        passed &= main[2] < main[-1] and restricted[2] < restricted[-1]
    print("inconclusive" if not enough else "held here" if passed else "failed")
    coverage(x, groups, loss, early, target, cue, fast)


def opening_check(keys, labels, x, motion):
    early, any_mark, opening = labels == "early", x[:, 11] > 0, x[:, 8] > 0
    recent, displaced, corroborated = (x[:, 19:22] > 0).T
    assert np.array_equal(any_mark, x[:, 9] > 0) and np.all(~opening | any_mark)
    groups, loss, brier, signs = folds(keys, labels, x, motion[:, 0], fast=True, proxy=True)
    print("early proxy, B context P+R any P P+D P+V P+O")
    for name, flag in (("R", recent), ("D", displaced), ("V", corroborated)):
        print(name, "hits misses false alarms true negatives",
              *(np.sum(any_mark & (opening == y) & (flag == z))
                for y, z in ((1, 1), (1, 0), (0, 1), (0, 0))))
    for r in (0, 1):
        for d in (0, 1):
            use = any_mark & (recent == r) & (displaced == d)
            print("R D", r, d, "early", early[use].sum(), "of", use.sum())
    diff = recent != displaced
    active = len(set(groups[diff]))
    print("disagreements", diff.sum(), "groups", active, "early", early[diff].sum())
    enough = diff.sum() >= 100 and active >= 5 and early[diff].sum() >= 20
    main, bs = average(groups, loss), average(groups, brier)
    print("log", main, "Brier", bs)
    delta = loss[:, 4]-loss[:, 2]
    worst = min(range(len(keys)), key=lambda j: (delta[j], keys[j][1:]))
    print("worst P P+R", keys[worst], labels[worst], loss[worst, [4, 2]])
    gains = []
    for g, slope in signs.items():
        k = groups == g
        gains.append(delta[k].mean())
        print(g, k.sum(), "R D differ", diff[k].sum(), "slope", round(slope, 6), "log", loss[k].mean(0))
    deletion = (sum(gains)-np.array(gains))/(len(gains)-1)
    print("fixed deletions", deletion)
    robust = True
    for name, k, lag in (("no March 2", groups != "2015-03-02", 0),
                         ("earlier sensors", np.ones(len(keys), bool), 1)):
        g, l, _, _ = folds([t for t, ok in zip(keys, k) if ok], labels[k], x[k],
                            motion[k, lag], fast=True, proxy=True)
        v = average(g, l)
        print(name, k.sum(), "log", v)
        robust &= v[2] < v[4]
    passed = (min(main[:2])-main[2] >= .001 and main[2] < min(main[3:6]) and bs[2] < bs[4]
              and 2*sum(s > 0 for s in signs.values()) > len(signs)
              and 2*sum(z > 0 for z in gains) > len(gains) and min(deletion) > 0
              and robust and main[4]-main[6] >= (main[4]-main[2])/2)
    print("proxy", "inconclusive" if not enough else "held here" if passed else "failed")
    # Same predictions, group denominators intact, including on agreements.
    three = x[:, 22] > 0
    assert np.all(~three | opening)
    miss = opening & ~recent
    gap = loss[:, 2]-loss[:, 7]
    masks = (opening == recent, recent & ~opening, miss & three, miss & ~three)
    parts = gap[:, None]*np.column_stack(masks)
    assert np.array_equal(parts.sum(1), gap)
    gain = average(groups, parts)
    for j, name in enumerate(("agreement", "false alarm", "miss 3+", "miss <3")):
        k = masks[j]
        print(name, k.sum(), "early", early[k].sum(), "groups", len(set(groups[k])),
              "contribution", round(gain[j], 9))
    top = min(np.flatnonzero(opening != recent), key=lambda j: (-gap[j], keys[j][1:]))
    print("largest R cost vs O", keys[top], labels[top], loss[top, [2, 7]])
    omit = np.array([average(groups[groups != g], parts[groups != g]) for g in signs])
    print("omit contributions in group order", omit)
    all_runs = np.vstack((gain, omit))
    total = all_runs.sum(1)
    print("miss <3 supplies half", np.all((total > 0) & (2*all_runs[:, 3] >= total)))


if __name__ == "__main__":
    np.set_printoptions(precision=8, linewidth=150)
    data = issues(Path(sys.argv[1]))
    compare(*data)
    compare(*data, fast=True)
    opening_check(*data)
