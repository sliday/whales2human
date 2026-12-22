"""C6 · Descent pace after a heard coda during an active descent.

Frozen plan: thirty/plans.md, section C6 (CD1-CD11 in C1). Shared rules: ../thirty-plan.md.
  OMP_NUM_THREADS=1 python -I c6.py D --selftest | --calibrate | --score
The C definitions (CD3-CD6) and the scoring helpers live in c4.py.

Choices made before scoring
- The event is the first heard coda in a deep dive's descent (a <= i < m) that meets every event
  rule (20 <= d0 <= 200 m, v >= 0.5 m/s, q0 <= -30 degrees, i >= 100, i + 1,200 < n).
- Comparisons: every other deep dive of the tag, with or without heard codas (the plan sets no such
  rule for C6). c is the first index in [a_j, m_j) with d0 >= d0(i); the speed and pitch tolerances
  are then checked at that c, not searched for.
- U_pre uses the same comparisons with G_pre = d0(i) - d0(i-300), smaller (slower) better.
- Shift null (CD9): every coda start (heard and wearer) moves by k on the sensor clock (index + 10k).
  Codas within 30 s of a clock skip are dropped by their real time (CD6) and stay dropped.
- Planted check (CD10): G_event <- 0.8 x G_event at every third shift of the grid (see Deviations),
  each against all the other shifts.
- 'Already under way' (plan): S_pre > .5 with p_pre < .10, or S - S_pre inside the middle 90% of its
  shift null.
- No-vote checks after the score, each with its own rebuilt shift null: 60-s horizon; tolerance
  0.3 m/s and 10 degrees; event depth 20-100 m; no wearer coda in the 60 s before (wearer codas shift
  with k); comparisons inside marked excerpts only (first to last coda of an S19A REC, shifted with k).

Deviations from the plan
- Shift grid. With the plan's 1,202 shifts (CD9, whole seconds) every negative shift gives no unit:
  heard codas are marked near the surface and the start of descents, and moved 10 to 20 min earlier
  none lands in a descent. Only 601 draws would remain, below the 999 of thirty-plan.md. The null
  keeps the same range and both signs, |k| from 600 to 1,200 s, but in steps of 0.5 s: 2,402 shifts,
  about 1,201 with units. Neighbouring 1-s shifts already give near-identical draws, so this only
  refines the grid. Draws without any unit are dropped from the null and counted. The pseudo-real
  draws for the planted check are every third shift of this grid (801).
"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c4  # noqa: E402
import common as c  # noqa: E402

AHEAD, BEFORE = 1200, 300                               # 120 s ahead, 30 s before (samples)
SHIFT = [s * k / 2 for k in range(1200, 2401) for s in (1, -1)]   # see 'Deviations': CD9 range in 0.5-s steps
PSEUDO = list(range(0, len(SHIFT), 3))


def prepare_tag(t, heard, own=(), marked=(), name=""):
    dv = t["dives"]
    a, m = np.array([x[0] for x in dv], int), np.array([x[1] for x in dv], int)
    reach = [np.maximum.accumulate(np.nan_to_num(t["d0"][x:y], nan=-np.inf)) for x, y in zip(a, m)]
    return dict(t, a=a, m=m, reach=reach, heard=np.sort(heard), own=np.sort(np.asarray(own, int)),
                marked=list(marked), name=name)


def descent_of(t, i):
    """Index of the deep dive whose descent [a, m) holds i, else -1."""
    j = np.searchsorted(t["a"], i, "right") - 1
    return np.where((j >= 0) & (i < t["m"][np.maximum(j, 0)]), j, -1)


def event_ok(t, i, var):
    d0, v, q0 = t["d0"][i], t["v"][i], t["q0"][i]
    return (i >= 100) & (i + AHEAD < t["n"]) & (descent_of(t, i) >= 0) & (d0 >= 20) & (d0 <= var.get("dmax", 200)) \
        & (v >= .5) & (q0 <= -30)


def comparisons(t, i, k, var):
    tv, tq = var.get("tol", (.4, 15))
    out, own = [], descent_of(t, i)
    for j, (a, r) in enumerate(zip(t["a"], t["reach"])):
        x = np.searchsorted(r, t["d0"][i])
        if j == own or x >= len(r):
            continue
        cc = a + x
        if abs(t["v"][cc] - t["v"][i]) <= tv and abs(t["q0"][cc] - t["q0"][i]) <= tq and cc + AHEAD < t["n"]:
            if not var.get("marked") or any(lo + round(10 * k) <= cc <= hi + round(10 * k) for lo, hi in t["marked"]):
                out.append(cc)
    return np.array(out, int)


def units(k, tags, var={}, values=True):
    """Scored and abstaining units at shift k (k = 0: the real alignment)."""
    out, abstain = [], []
    h = var.get("ahead", AHEAD)
    for tag, t in sorted(tags.items()):
        i = t["heard"] + round(10 * k)
        i = i[(i >= 0) & (i < t["n"])]
        i = i[event_ok(t, i, var)]
        if "quiet" in var:
            own = t["own"] + round(10 * k)
            i = i[[not np.any((own >= x - 600) & (own < x)) for x in i]]
        _, first = np.unique(descent_of(t, i), return_index=True)
        for x in i[first]:
            cj = comparisons(t, x, k, var)
            u = dict(date=tag[:8], tag=tag, i=x, ncomp=len(cj))
            if len(cj) < 2:
                abstain.append(u)
                continue
            if values:
                d0 = t["d0"]
                u.update(ev=d0[x + h] - d0[x], comps=d0[cj + h] - d0[cj], cj=cj,
                         pre=d0[x] - d0[x - BEFORE], pre_comps=d0[cj] - d0[cj - BEFORE])
            out.append(u)
    return out, abstain


def U6(u, plant=1.0):
    return c4.outrank(plant * u["ev"], u["comps"])


def U6pre(u):
    return c4.outrank(u["pre"], u["pre_comps"])


def load(root):
    cds = c.codas(root)
    return {g: prepare_tag(c4.track(root, g), c4.heard(g, cds[g]), c4.wearer(g, cds[g]), c4.excerpts(g, cds[g]),
                           cds[g][0]["name"]) for g in c4.CD2}


def coda_counts(tags):
    """Heard codas at the real alignment by why they are or are not events (positions and state only)."""
    tally = {}
    for g, t in tags.items():
        i = t["heard"]
        inside = (i >= 0) & (i < t["n"])
        i = i[inside]
        follow = (i >= 100) & (i + AHEAD < t["n"])
        desc = follow & (descent_of(t, i) >= 0)
        state = desc & event_ok(t, i, {})
        tally[g] = dict(heard=len(t["heard"]), outside_record=int((~inside).sum()), missing_follow_up=int((~follow).sum()),
                        not_in_descent=int((follow & ~desc).sum()), wrong_depth_speed_or_pitch=int((desc & ~state).sum()),
                        eligible=int(state.sum()))
    return tally


def calibrate(root):
    tags = load(root)
    dates = sorted({g[:8] for g in tags})
    print("heard codas by fate at the real alignment:")
    for g, x in coda_counts(tags).items():
        print(f"  {g}: {x}")
    sc, ab = units(0, tags, values=False)              # positions only, no outcome read
    print(f"descents with an eligible heard coda: {len(sc) + len(ab)}; scored {len(sc)}, abstain {len(ab)}")
    for d in dates:
        s, a = sum(u["date"] == d for u in sc), sum(u["date"] == d for u in ab)
        if s or a:
            print(f"  {d}: scored {s}, abstain {a}")
    null = [units(k, tags)[0] for k in SHIFT]
    n = np.array([len(us) for us in null])
    m = n[n > 0]
    print(f"shifts with any unit {len(m)} of {len(n)} (positive k {sum(x > 0 for x, y in zip(SHIFT, n) if y)}); among them "
          f"units median {np.median(m):.0f}, 5-95% {np.quantile(m, .05):.0f}-{np.quantile(m, .95):.0f}, "
          f"fewer than 12: {np.mean(m < 12):.1%}")
    T = np.array([c4.per_date(us, dates, U6) for us in null])
    P = np.array([c4.per_date(us, dates, U6pre) for us in null])
    c4.describe("S", c4.S(T))
    c4.describe("S_pre", c4.S(P))
    c4.describe("S - S_pre", c4.S(T) - c4.S(P))
    print("planted effect (G_event x 0.8):")
    c4.power(c4.S(T), c4.S(T[PSEUDO]), "unplanted, false positives", PSEUDO)
    got = c4.power(c4.S(T), [c4.S(c4.per_date(null[j], dates, lambda u: U6(u, .8)))[0] for j in PSEUDO], "planted", PSEUDO)
    print(f"planted power at p <= .05: {got:.1%} (plan requires >= 50% for a 'retired' verdict)")


VARIANTS = {"60-s horizon": dict(ahead=600), "tolerance 0.3 m/s, 10 degrees": dict(tol=(.3, 10)),
            "event depth 20-100 m": dict(dmax=100), "no wearer coda in the 60 s before": dict(quiet=True),
            "comparisons inside marked excerpts": dict(marked=True)}


def score(root):
    report(load(root))


def report(tags, shifts=SHIFT):
    """The score and its checks from prepared tags (real data, or synthetic in the selftest)."""
    dates = sorted({g[:8] for g in tags})
    names = {g: t["name"] for g, t in tags.items()}
    real, ab = units(0, tags)
    null = [units(k, tags)[0] for k in shifts]
    obs, T = c4.per_date(real, dates, U6), np.array([c4.per_date(us, dates, U6) for us in null])
    tally = coda_counts(tags)
    print("heard codas:", {k: sum(x[k] for x in tally.values()) for k in next(iter(tally.values()))})
    print(f"events (descents) {len(real) + len(ab)}, scored {len(real)}, abstained {len(ab)}")
    for u in real:
        print(f"  {u['tag']} i {u['i']}: G {u['ev']:.1f} m, comparisons median {np.median(u['comps']):.1f} m "
              f"(n {len(u['comps'])}), U {U6(u):.3f}, U_pre {U6pre(u):.3f}")
    enough = len(real) >= 12 and np.isfinite(obs).sum() >= 5
    s, _ = c4.verdict(None, obs, T, dates, len(real), enough, "C6 S")
    c4.by_wearer(real, dates, names, null, U6)
    po, P = c4.per_date(real, dates, U6pre), np.array([c4.per_date(us, dates, U6pre) for us in null])
    s_pre, p_pre = c4.verdict(None, po, P, dates, len(real), True, "S_pre")
    lo, hi = np.nanquantile(c4.S(T) - c4.S(P), [.05, .95])
    flag = (s_pre > .5 and p_pre < .10) or lo <= s - s_pre <= hi
    print(f"S - S_pre {s - s_pre:.4f}, null middle 90% [{lo:.4f}, {hi:.4f}] -> {'already under way' if flag else 'no flag'}")
    print("no-vote checks:")
    for label, var in VARIANTS.items():
        r = units(0, tags, var)[0]
        nl = np.array([c4.per_date(units(k, tags, var)[0], dates, U6) for k in shifts])
        c4.verdict(None, c4.per_date(r, dates, U6), nl, dates, len(r), True, f"  {label} ({len(r)} units)")
    c4.verdict("C6", obs, T, dates, len(real), enough)


def selftest():
    rng = np.random.default_rng(6)
    p, pitch, slow, rand = [], [], [], []
    for r in range(40):
        p.append(np.zeros(int(rng.integers(1000, 4000))))   # short cycles, so 10-20 min shifts reach descents
        pitch.append(np.zeros(len(p[-1])))
        at, n0 = rng.uniform(40, 150), sum(map(len, p))
        brake = r % 2 == 0                               # half the dives slow to 0.4 m/s for 120 s at depth 'at'
        x = np.arange(0, at, .12)
        y = np.r_[x, at + .04 * np.arange(1200) if brake else [], np.arange(at + 48 * brake, 350, .12)]
        bottom = int(rng.integers(1000, 4000))
        p += [y, np.full(bottom, 350.), np.linspace(350, 0, 3000)]
        pitch += [np.full(len(y), -1.), np.zeros(bottom), np.full(3000, 1.)]
        (slow if brake else rand).append(n0 + len(x) if brake else n0 + int(rng.integers(500, 1500)))
    p = np.concatenate(p + [np.zeros(20000)])
    t = c4.motion(p, np.concatenate(pitch + [np.zeros(20000)]))
    for effect in (True, False):
        tags = {"sw99_001a": prepare_tag(t, np.array(slow if effect else rand))}
        real = units(0, tags)[0]
        s = c4.S(c4.per_date(real, ["sw99_001"], U6))[0]
        T = c4.S(np.array([c4.per_date(units(k, tags)[0], ["sw99_001"], U6) for k in SHIFT[::5]]))  # both signs
        p_ = c4.p_of(T, s)
        print(f"selftest C6 effect={effect}: {len(real)} units, S {s:.3f}, p {p_:.4f} ({np.isfinite(T).sum()} shifts)")
        assert (s > .8 and p_ <= .01) if effect else p_ > .01
        assert len(units(0, tags, values=False)[0]) == len(real)
    out = io.StringIO()                                 # the --score path, on the last synthetic tag
    with contextlib.redirect_stdout(out):
        report(tags, SHIFT[::5])
    line = [x for x in out.getvalue().splitlines() if x.startswith("RESULT C6 ")]
    assert len(line) == 1, out.getvalue()
    print("selftest C6 report without effect:", line[0])
    print("selftest C6 ok")


if __name__ == "__main__":
    root, mode = sys.argv[1], sys.argv[2]
    {"--selftest": lambda r: selftest(), "--calibrate": calibrate, "--score": score}[mode](root)
