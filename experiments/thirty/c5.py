"""C5 · Go deep or turn back after a heard coda while lingering at 10 to 150 m.

Frozen plan: thirty/plans.md, section C5 (CD1-CD11 in C1). Shared rules: ../thirty-plan.md.
  OMP_NUM_THREADS=1 python -I c5.py D --selftest | --calibrate | --score
The C definitions (CD3-CD6) and the scoring helpers live in c4.py.

Choices made before scoring
- A coda is in an excursion when zc >= 10 at its sensor index; excursions touching the record start
  or end (after the release cut) are not used, for events or comparisons.
- The event is the first heard coda of the excursion that meets every event rule (100 <= i,
  i + 12,000 < n, 10 <= d0 <= 150, |v| <= 0.5).
- Comparisons may come from any other excursion of the tag, with or without heard codas (the plan
  sets no such rule for C5). 'Earliest c' is the earliest sample of that excursion meeting all
  matching rules.
- Shift null (CD9): every coda start (heard and wearer) moves by k on the sensor clock (index + 10k).
  Codas within 30 s of a clock skip are dropped by their real time (CD6) and stay dropped.
- Planted check (CD10): one generator seeded 4295, run through SHIFT[::3] in order and through each
  draw's units in date-tag-time order; a unit with event outcome 0 becomes 1 with probability 0.3.
- 'Already under way': per unit, the event's v(i) - v(i-300) and q0(i) - q0(i-300) minus the mean of
  its comparisons'; flag if the mean is above +0.1 m/s (faster down) or below -5 degrees.
- No-vote checks after the score, each with its own rebuilt shift null: event depth 10-100 m;
  |v| <= 0.3 for events and comparisons; no wearer coda in the 60 s before the event (wearer codas
  shift with k); 10-min horizon; comparisons inside marked excerpts only (first to last coda of an
  S19A REC; excerpts shift with k); without the first 1,800 s of each record (events and comparisons).

Calibration note (wrong shifts only, before scoring)
- At every one of the 1,202 shifts, every event and every comparison has commit 0: S is exactly .5
  and the null has no spread. A lingering moment (10-150 m, |v| <= 0.5) is not followed by a 300 m
  dive before the next return above 10 m in this null. The real score is then .5 (p = 1) unless a
  real event commits, and a single committing unit gives p = 1/1,203. The planted power reflects
  this point-mass null rather than resolution.

Deviations from the plan
- None.
"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c4  # noqa: E402
import common as c  # noqa: E402

H = 12000                                              # 20 min at 10 Hz


def prepare_tag(t, heard, own=(), marked=(), name=""):
    """Excursions, commit outcomes and the comparison candidates of one tag."""
    n, zc, d0, v, q0 = t["n"], t["zc"], t["d0"], t["v"], t["q0"]
    exc, start = np.full(n, -1), np.zeros(n, int)
    for e, (a, b) in enumerate(zip(*c4.runs(zc >= 10))):
        if a > 0 and b < n:
            exc[a:b], start[a:b] = e, a
    i = np.arange(n)
    deep, shallow = np.flatnonzero(zc >= 300), np.flatnonzero(zc < 10)
    k = np.searchsorted(deep, i, "right")
    nxt = np.where(k < len(deep), deep[np.minimum(k, len(deep) - 1)], n + H)
    k = np.searchsorted(shallow, i, "right")
    up = np.where(k < len(shallow), shallow[np.minimum(k, len(shallow) - 1)], n + H)
    t = dict(t, exc=exc, el=i - start, heard=np.sort(heard), own=np.sort(np.asarray(own, int)), marked=list(marked),
             name=name, commit=(nxt - i <= H) & (nxt < up), commit10=(nxt - i <= 6000) & (nxt < up))
    ok = (i >= 100) & (i + H < n) & (exc >= 0) & (np.abs(v) <= .5) & (d0 <= 180) & np.isfinite(q0)
    cand = np.flatnonzero(ok)
    order = cand[np.argsort(d0[cand], kind="stable")]  # sorted by depth: the depth window is a slice
    t["cand"] = {"i": order, "d0": d0[order], "exc": exc[order], "v": v[order], "q0": q0[order], "el": (i - start)[order]}
    return t


def event_ok(t, i, var):
    d0, v = t["d0"][i], t["v"][i]
    ok = (i >= 100) & (i + H < t["n"]) & (t["exc"][i] >= 0) & (d0 >= 10) & (d0 <= var.get("dmax", 150))
    ok &= np.abs(v) <= var.get("vmax", .5)
    if "first" in var:
        ok &= i >= var["first"]
    return ok


def comparisons(t, i, var, k):
    """Earliest matching sample in each other excursion."""
    d0, v, q0, el = t["d0"][i], t["v"][i], t["q0"][i], t["el"][i]
    C = t["cand"]
    tol = max(10, .2 * d0)
    w = slice(np.searchsorted(C["d0"], d0 - tol), np.searchsorted(C["d0"], d0 + tol, "right"))
    cnd, cv = C["i"][w], C["v"][w]
    ok = (C["exc"][w] != t["exc"][i]) & (np.abs(cv - v) <= .2) & (np.abs(C["q0"][w] - q0) <= 15)
    ok &= np.abs(C["el"][w] - el) <= max(600, .5 * el)
    if "vmax" in var:
        ok &= np.abs(cv) <= var["vmax"]
    if "first" in var:
        ok &= cnd >= var["first"]
    if var.get("marked"):
        inside = np.zeros(len(cnd), bool)
        for a, b in t["marked"]:
            inside |= (cnd >= a + 10 * k) & (cnd <= b + 10 * k)
        ok &= inside
    cnd = np.sort(cnd[ok])
    _, first = np.unique(t["exc"][cnd], return_index=True)
    return cnd[first]


def units(k, tags, var={}, values=True):
    """Scored and abstaining units at shift k (k = 0: the real alignment)."""
    out, abstain = [], []
    for tag, t in sorted(tags.items()):
        i = t["heard"] + 10 * k
        i = i[(i >= 0) & (i < t["n"])]
        i = i[event_ok(t, i, var)]
        if "quiet" in var:
            own = t["own"] + 10 * k
            i = i[[not np.any((own >= x - 600) & (own < x)) for x in i]]
        _, first = np.unique(t["exc"][i], return_index=True)
        for x in i[first]:
            cj = comparisons(t, x, var, k)
            u = dict(date=tag[:8], tag=tag, i=x, ncomp=len(cj))
            if len(cj) < 2:
                abstain.append(u)
                continue
            if values:
                y = t["commit10" if var.get("h10") else "commit"]
                u["ev"], u["comps"], u["cj"] = float(y[x]), y[cj].astype(float), cj
            out.append(u)
    return out, abstain


def U5(u):
    return c4.outrank(u["ev"], u["comps"], lower=False)


def load(root):
    cds = c.codas(root)
    return {g: prepare_tag(c4.track(root, g), c4.heard(g, cds[g]), c4.wearer(g, cds[g]), c4.excerpts(g, cds[g]),
                           cds[g][0]["name"]) for g in c4.CD2}


def planted(units_k, dates, rng):
    def f(u):
        return U5(dict(u, ev=1.0)) if u["ev"] == 0 and rng.random() < .3 else U5(u)
    return c4.S(c4.per_date(units_k, dates, f))[0]


def coda_counts(tags):
    """Heard codas at the real alignment by why they are or are not events (positions and state only)."""
    tally = {}
    for g, t in tags.items():
        i = t["heard"]
        inside = (i >= 0) & (i < t["n"])
        i = i[inside]
        follow = (i >= 100) & (i + H < t["n"])
        exc = follow & (t["exc"][i] >= 0)
        state = exc & event_ok(t, i, {})
        tally[g] = dict(heard=len(t["heard"]), outside_record=int((~inside).sum()), missing_follow_up=int((~follow).sum()),
                        not_in_excursion=int((follow & ~exc).sum()), wrong_depth_or_speed=int((exc & ~state).sum()),
                        eligible=int(state.sum()))
    return tally


def calibrate(root):
    tags = load(root)
    dates = sorted({g[:8] for g in tags})
    print("heard codas by fate at the real alignment:")
    for g, x in coda_counts(tags).items():
        print(f"  {g}: {x}")
    sc, ab = units(0, tags, values=False)              # positions only, no outcome read
    print(f"excursions with an eligible heard coda: {len(sc) + len(ab)}; scored {len(sc)}, abstain {len(ab)}")
    for d in dates:
        s, a = sum(u["date"] == d for u in sc), sum(u["date"] == d for u in ab)
        if s or a:
            print(f"  {d}: scored {s}, abstain {a}")
    null = [units(k, tags)[0] for k in c4.SHIFT]
    n = np.array([len(us) for us in null])
    print(f"units per shift: median {np.median(n):.0f}, 5-95% {np.quantile(n, .05):.0f}-{np.quantile(n, .95):.0f}, "
          f"fewer than 12: {np.mean(n < 12):.1%}; event commit share {np.mean([u['ev'] for us in null for u in us]):.3f}")
    T = np.array([c4.per_date(us, dates, U5) for us in null])
    c4.describe("S", c4.S(T))
    print("planted effect (event outcome 0 -> 1 with probability 0.3, seed 4295):")
    c4.power(c4.S(T), c4.S(T[c4.PSEUDO]), "unplanted, false positives")
    rng = np.random.default_rng(4295)
    got = c4.power(c4.S(T), [planted(null[j], dates, rng) for j in c4.PSEUDO], "planted")
    print(f"planted power at p <= .05: {got:.1%} (plan requires >= 50% for a 'retired' verdict)")


VARIANTS = {"event depth 10-100 m": dict(dmax=100), "|v| <= 0.3": dict(vmax=.3),
            "no wearer coda in the 60 s before": dict(quiet=True), "10-min horizon": dict(h10=True),
            "comparisons inside marked excerpts": dict(marked=True), "without the first 1,800 s": dict(first=18000)}


def score(root):
    report(load(root))


def report(tags, shifts=c4.SHIFT):
    """The score and its checks from prepared tags (real data, or synthetic in the selftest)."""
    dates = sorted({g[:8] for g in tags})
    names = {g: t["name"] for g, t in tags.items()}
    real, ab = units(0, tags)
    null = [units(k, tags)[0] for k in shifts]
    obs, T = c4.per_date(real, dates, U5), np.array([c4.per_date(us, dates, U5) for us in null])
    tally = coda_counts(tags)
    print("heard codas:", {k: sum(x[k] for x in tally.values()) for k in next(iter(tally.values()))})
    print(f"events (excursions) {len(real) + len(ab)}, scored {len(real)}, abstained {len(ab)}")
    for u in real:
        print(f"  {u['tag']} i {u['i']}: commit {u['ev']:.0f}, comparisons {u['comps'].mean():.2f} "
              f"of {len(u['comps'])}, U {U5(u):.3f}")
    enough = len(real) >= 12 and np.isfinite(obs).sum() >= 4
    c4.verdict(None, obs, T, dates, len(real), enough, "C5 S")
    c4.by_wearer(real, dates, names, null, U5)
    dv, dq = [], []
    for u in real:
        t, i, cj = tags[u["tag"]], u["i"], u["cj"]
        dv.append(t["v"][i] - t["v"][i - 300] - np.nanmean(t["v"][cj] - t["v"][cj - 300]))
        dq.append(t["q0"][i] - t["q0"][i - 300] - np.nanmean(t["q0"][cj] - t["q0"][cj - 300]))
    flag = np.nanmean(dv) > .1 or np.nanmean(dq) < -5
    print(f"already under way: events minus comparisons, v change {np.nanmean(dv):+.3f} m/s, pitch change "
          f"{np.nanmean(dq):+.1f} degrees -> {'FLAG' if flag else 'no flag'}")
    print("no-vote checks:")
    for label, var in VARIANTS.items():
        r = units(0, tags, var)[0]
        nl = np.array([c4.per_date(units(k, tags, var)[0], dates, U5) for k in shifts])
        c4.verdict(None, c4.per_date(r, dates, U5), nl, dates, len(r), True, f"  {label} ({len(r)} units)")
    c4.verdict("C5", obs, T, dates, len(real), enough)


def selftest():
    rng = np.random.default_rng(5)
    # lingering at 60 m for 5 min, then either a deep dive (400 m) or a return to the surface
    p, heard, deep = [np.zeros(3000)], [], []
    for r in range(24):
        go = rng.random() < .5
        heard.append(sum(map(len, p)) + 1600 + int(rng.integers(0, 1000)))
        p += [np.linspace(0, 60, 600), np.full(3000, 60.) + rng.normal(0, .2, 3000)]
        dive = [np.linspace(60, 400, 3000), np.full(3000, 400.), np.linspace(400, 0, 4000)]
        p += dive if go else [np.linspace(60, 0, 600)]
        p.append(np.zeros(int(rng.integers(2000, 6000))))       # irregular, so shifts do not realign
        deep.append(go)
    p = np.concatenate(p + [np.zeros(20000)])
    t = c4.motion(p, np.zeros(len(p)))
    for effect in (True, False):
        h = np.array([x for x, g in zip(heard, deep) if g or not effect])   # with effect: codas only before deep dives
        tags = {"sw99_001a": prepare_tag(t, h)}
        real = units(0, tags)[0]
        assert len(real) == len(h) and (all(u["ev"] == 1 for u in real) or not effect)
        s = c4.S(c4.per_date(real, ["sw99_001"], U5))[0]
        T = c4.S(np.array([c4.per_date(units(k, tags)[0], ["sw99_001"], U5) for k in c4.SHIFT[::5]]))  # both signs
        p_ = c4.p_of(T, s)
        print(f"selftest C5 effect={effect}: {len(real)} units, S {s:.3f}, p {p_:.4f} ({len(T)} shifts)")
        assert (s > .65 and p_ <= .01) if effect else p_ > .01
        assert len(units(0, tags, values=False)[0]) == len(real)
    out = io.StringIO()                                 # the --score path, on the last synthetic tag
    with contextlib.redirect_stdout(out):
        report(tags, c4.SHIFT[::25])                    # code path only: few draws
    line = [x for x in out.getvalue().splitlines() if x.startswith("RESULT C5 ")]
    assert len(line) == 1, out.getvalue()
    print("selftest C5 report without effect:", line[0])
    print("selftest C5 ok")


if __name__ == "__main__":
    root, mode = sys.argv[1], sys.argv[2]
    {"--selftest": lambda r: selftest(), "--calibrate": calibrate, "--score": score}[mode](root)
