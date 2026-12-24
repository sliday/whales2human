"""The 2019 question asked again on whales tagged together in 2005: do one whale's buzzes or usual
clicks tell another's next move? Rules in other-night-plan.md.

python -B other_night.py Manuscript_mtab_etab.Rd [--plan | --checks]
--plan prints counts and power on false (slid) senders only, never the true cue beside the true outcome.
"""
import hashlib
import os
import sys
import warnings
from multiprocessing import Pool

os.environ["OPENBLAS_NUM_THREADS"] = "1"         # one thread for each of the pool's processes
import numpy as np
import rdata

warnings.filterwarnings("ignore")
SHA = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
NIGHT = ["sw05_199a", "sw05_199b", "sw05_199c"]
FAR = {"1 Jul 2017, 5 to 23 km": ["sw17_182a", "sw17_182b"],
       "5 Jul 2017, 40 to 54 km": ["sw17_186a", "sw17_186b"]}
STATES = ["Surface", "Descent", "LRS", "Ascent"]
WORDS = {"Surface": "leaves the surface", "Descent": "ends the way down",
         "LRS": "ends the search at depth", "Ascent": "ends the way up"}
NEAR, DEALS, PENALTY = 20, 4999, 1e-4


def read(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "another release of the table"
    m = rdata.read_rda(path)["mtab"]
    return {t: m[m["Tag_ID"].astype(str) == t].sort_values("Start_UTC")
            for t in NIGHT + [t for p in FAR.values() for t in p]}


def window(table, names, span=5):
    """Every whale on the minutes of the first one, in the stretch where all have baseline marks."""
    W = {}
    for name in names:
        r = table[name]
        start = r["Start_UTC"].to_numpy(float)
        assert np.allclose(np.diff(start), 60, atol=.5)
        state = r["state"].astype(str).to_numpy()
        stay = np.zeros(len(r))                              # minutes already spent in this state
        for i in range(1, len(r)):
            stay[i] = stay[i - 1] + 1 if state[i] == state[i - 1] else 0
        buzz = np.where(r["nBUZZ"].isna(), np.nan, (r["nBUZZ"] > 0).astype(float))
        click = r["RC_prop"].to_numpy(float) / 60            # share of the minute in usual clicks
        run = lambda v: np.r_[np.full(span - 1, np.nan), np.convolve(v, np.ones(span), "valid")]
        ok = ((r["Session"].astype(str) == "Baseline") & r["nBUZZ"].notna() & r["RC_prop"].notna()).to_numpy()
        W[name] = dict(start=start, state=state, stay=stay, buzz=run(buzz), click=run(click), ok=ok,
                       sonar=r["UPAS_tsince"].to_numpy(float))
    good = {k: v["start"][v["ok"] & np.isfinite(v["buzz"])] for k, v in W.items()}
    lo, hi = max(g.min() for g in good.values()), min(g.max() for g in good.values())
    n = int((hi - lo) // 60) - 1
    for v in W.values():
        v["first"] = int(np.searchsorted(v["start"], lo - .5))   # first minute starting at lo or later
    return W, n


def pack(W, names, n, cue, later=0, mask=None, use=None):
    """One part for each directed pair. The sender's minute is the last one over by the end of the listener's."""
    parts = []
    for a in names:
        L = W[a]
        i = L["first"] + np.arange(1, n)
        go = L["ok"][i] & L["ok"][i + 1] & np.isfinite(L["buzz"][i]) & np.isin(L["state"][i], STATES)
        if mask is not None:
            go &= mask(L, i)
        t, i = np.arange(1, n)[go], i[go]
        own = np.c_[np.ones(len(i)), np.log1p(L["stay"][i]), L["buzz"][i], L["click"][i]]
        for b in names:
            if a == b or (use and not use(a, b)):
                continue
            S = W[b]
            lag = 0 if S["start"][S["first"]] <= L["start"][L["first"]] + .5 else 1
            j = S["first"] + np.arange(n)
            ls = np.log1p(S["stay"][j])
            phase = np.c_[[S["state"][j] == s for s in STATES]].T.astype(float)
            phase = np.c_[phase, ls, ls * (S["state"][j] == "LRS")]
            k = np.minimum(j + later, len(S["start"]) - 1)
            parts.append(dict(a=a, b=b, t=t - lag, y=(L["state"][i + 1] != L["state"][i]).astype(float),
                              own=own, state=L["state"][i], phase=phase, cue=S[cue][k],
                              ok=S["ok"][j] & np.isfinite(S[cue][k])))
    return parts


def fit(X, y):
    """Logistic regression run to the end. Slope and z of the last column."""
    w = np.zeros(X.shape[1])
    for _ in range(40):
        p = 1 / (1 + np.exp(-np.clip(X @ w, -30, 30)))
        H = (X * (p * (1 - p))[:, None]).T @ X + PENALTY * np.eye(len(w))
        step = np.linalg.solve(H, X.T @ (y - p) - PENALTY * w)
        w += step
        if abs(step).max() < 1e-6:
            break
    return w, w[-1] / np.sqrt(np.linalg.inv(H)[-1, -1])


def slopes(parts, n, shift, held=True, states=STATES, ys=None):
    """shift: minutes by which each whale's whole record is turned."""
    out, rows = [], []
    for q, p in enumerate(parts):
        j = (p["t"] + shift[p["b"]] - shift[p["a"]]) % n
        rows.append((j, p["ok"][j]))
    for s in states:
        X, Y = [], []
        for q, (p, (j, ok)) in enumerate(zip(parts, rows)):
            k = ok & (p["state"] == s)
            X.append(np.c_[p["own"][k], p["phase"][j[k]], p["cue"][j[k]]] if held
                     else np.c_[p["own"][k], p["cue"][j[k]]])
            Y.append((p["y"] if ys is None else ys[q])[k])
        w, z = fit(np.concatenate(X), np.concatenate(Y))
        out.append((w[-1], z))
    return np.array(out)


def deal(rng, names, n):
    """A turn for each whale, every two at least NEAR minutes apart on the circle."""
    while True:
        s = {k: int(rng.integers(n)) for k in names}
        v = list(s.values())
        if all(NEAR <= (x - y) % n <= n - NEAR for i, x in enumerate(v) for y in v[i + 1:]):
            return s


def job(a):
    parts, n, d, held, ys = a
    return slopes(parts, n, d, held, ys=ys)


def score(pool, parts, n, names, held=True, deals=DEALS, seed=2005):
    rng = np.random.default_rng(seed)
    seen = slopes(parts, n, dict.fromkeys(names, 0), held)
    luck = np.array(pool.map(job, [(parts, n, deal(rng, names, n), held, None) for _ in range(deals)], chunksize=50))
    return seen, luck


def p_four(seen, luck):
    total = (luck[:, :, 1] ** 2).sum(1)
    return (1 + (total >= (seen[:, 1] ** 2).sum()).sum()) / (len(luck) + 1)


def p_more(seen, luck, i=0):
    return (1 + (luck[:, i, 0] >= seen[i, 0]).sum()) / (len(luck) + 1)


def each(seen, luck, parts):
    for i, s in enumerate(STATES):
        b, c = seen[i, 0], luck[:, i, 0]
        m = np.median(c)
        p = (1 + (abs(c - m) >= abs(b - m)).sum()) / (len(c) + 1)
        lo, hi = np.exp(b - m - np.quantile(c - m, [.975, .025]))
        at = sum((q["state"] == s).sum() for q in parts)
        go = sum(q["y"][q["state"] == s].sum() for q in parts)
        print(f"   {WORDS[s]:26s} {at:5d} minutes {int(go):4d} moves  odds x{np.exp(b - m):.2f} "
              f"(95% {lo:.2f} to {hi:.2f}), p {p:.3f}", flush=True)


def world(a):
    """One made-up night: the listener's own habits plus a planted link to a false (slid) sender."""
    parts, n, names, ratio, only, seed, null = a
    rng = np.random.default_rng(seed)
    true = deal(rng, names, n)
    sign = {s: (1 if only else rng.choice([-1, 1])) for s in STATES}
    # one draw for each listener minute, so that two pairs with one listener share its moves
    ys = [None] * len(parts)
    for a_ in names:
        mine = [q for q, p in enumerate(parts) if p["a"] == a_]
        p = parts[mine[0]]
        logit = np.zeros(len(p["y"]))
        for s in STATES:
            k = p["state"] == s
            if k.sum() == 0:
                continue
            w, _ = fit(np.c_[p["own"][k], np.zeros(k.sum())], p["y"][k])
            logit[k] = p["own"][k] @ w[:-1]
            if only and s != only:
                continue
            for q in mine:
                j = (parts[q]["t"] + true[parts[q]["b"]] - true[a_]) % n
                x = np.nan_to_num(parts[q]["cue"][j])
                logit[k] += sign[s] * np.log(ratio) * (x[k] - x[k].mean())
        y = (rng.random(len(logit)) < 1 / (1 + np.exp(-logit))).astype(float)
        for q in mine:
            ys[q] = y
    states = [only] if only else STATES
    seen = slopes(parts, n, true, states=states, ys=ys)
    luck = []
    while len(luck) < null:
        d = deal(rng, names, n)
        luck.append(slopes(parts, n, {k: (d[k] + true[k]) % n for k in names}, states=states, ys=ys))
    luck = np.array(luck)
    return p_more(seen, luck) if only else p_four(seen, luck)


def main():
    table = read(sys.argv[1])
    W, n = window(table, NIGHT)
    with Pool() as pool:
        if "--plan" in sys.argv:
            print(f"18-19 July 2005, {n} minutes shared by three whales")
            for k in NIGHT:
                f = W[k]["first"]
                print(f"   {k}: starts {W[k]['start'][f] - W[NIGHT[0]]['start'][W[NIGHT[0]]['first']]:+.1f} s from the first")
            parts = pack(W, NIGHT, n, "buzz")
            for s in STATES:
                print(f"   {s}: {sum((p['state'] == s).sum() for p in parts)} minutes at risk (each listener minute "
                      f"counts for two senders), {int(sum(p['y'][p['state'] == s].sum() for p in parts))} times it {WORDS[s]}")
            for name, names in FAR.items():
                print(f"   {name}: {window(table, names)[1]} shared baseline minutes")
            print("power at p .05 and at the strictest step, .0167. 200 made-up nights a row", flush=True)
            for label, cue, only, ratios in (("buzzes, leaves the surface", "buzz", "Surface", (1, 1.17, 1.3, 1.59)),
                                             ("buzzes, all four moves", "buzz", None, (1, 1.2, 1.4)),
                                             ("usual clicks, all four moves", "click", None, (1, 1.2, 1.4))):
                parts = pack(W, NIGHT, n, cue)
                for r in ratios:
                    ps = np.array(pool.map(world, [(parts, n, NIGHT, r, only, 100 + i, 179) for i in range(200)], chunksize=2))
                    print(f"   {label}: x{r} for each minute -> {(ps <= .05).mean():.0%}, {(ps <= .05 / 3).mean():.0%}", flush=True)
            return
        if "--checks" in sys.argv:
            return checks(pool, table)
        res = {}
        for cue, label in (("buzz", "BUZZES"), ("click", "USUAL CLICKS")):
            now, late = pack(W, NIGHT, n, cue), pack(W, NIGHT, n, cue, later=6)
            seen, luck = score(pool, now, n, NIGHT)
            fseen, fluck = score(pool, late, n, NIGHT)
            print(f"{label} of the last five minutes")
            each(seen, luck, now)
            res[label + ", all four moves"] = p_four(seen, luck)
            if cue == "buzz":
                res["BUZZES, leaves the surface sooner"] = p_more(seen, luck)
            print(f"   not yet heard (minutes 2 to 6 ahead): all four p {p_four(fseen, fluck):.4f}, "
                  f"leaves the surface sooner p {p_more(fseen, fluck):.4f}")
            d = (seen[:, 1] ** 2).sum() - (fseen[:, 1] ** 2).sum()
            c = (luck[:, :, 1] ** 2).sum(1) - (fluck[:, :, 1] ** 2).sum(1)
            print(f"   heard beyond not yet heard: all four p {(1 + (c >= d).sum()) / (len(c) + 1):.4f}, "
                  f"leaves the surface p {(1 + (luck[:, 0, 0] - fluck[:, 0, 0] >= seen[0, 0] - fseen[0, 0]).sum()) / (len(c) + 1):.4f}")
        print("THE THREE TESTS, Holm")
        worst = 0
        for i, (k, p) in enumerate(sorted(res.items(), key=lambda v: v[1])):
            worst = max(worst, min(1, p * (3 - i)))
            print(f"   {k}: p {p:.4f}, corrected {worst:.4f}")


def checks(pool, table):
    def line(name, W, names, n, cue, held=True, **k):
        parts = pack(W, names, n, cue, **k)
        seen, luck = score(pool, parts, n, names, held, 1999)
        m = np.exp(seen[0, 0] - np.median(luck[:, 0, 0]))
        print(f"   {name:46s} all four p {p_four(seen, luck):.3f}, leaves the surface x{m:.2f}, sooner p {p_more(seen, luck):.3f}", flush=True)
    for cue in ("buzz", "click"):
        print("BUZZES" if cue == "buzz" else "USUAL CLICKS")
        for span in (2, 10):
            W, n = window(table, NIGHT, span)
            line(f"last {span} minutes", W, NIGHT, n, cue)
        W, n = window(table, NIGHT)
        line("without the sender's dive phase", W, NIGHT, n, cue, held=False)
        line("2 h after the unknown sonar left out", W, NIGHT, n, cue, mask=lambda L, i: ~(L["sonar"][i] < 7200))
        for k in NIGHT:
            line(f"without {k}", W, NIGHT, n, cue, use=lambda a, b, k=k: k not in (a, b))
        for name, names in FAR.items():
            V, m = window(table, names)
            line(name, V, names, m, cue)


if __name__ == "__main__":
    main()
