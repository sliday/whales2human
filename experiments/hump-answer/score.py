"""Does a humpback whale answer the call of a companion? See plan.md.

Usage: python3 -I experiments/hump-answer/score.py DIR --clocks | --count | --planted | --real      (NumPy, pandas)
DIR holds the files *_focal_classification_final.csv of the archive.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

QUIET, ANSWER = 8., 4.  # s: silence of a whale that ends its run of calls, and the time in which a start counts as an answer
rng = np.random.default_rng(1)


def table(folder):
    d = pd.concat([pd.read_csv(f) for f in sorted(pathlib.Path(folder).glob("*_focal_classification_final.csv"))])
    d.columns = ["tag", "t", "dur", "label", "who", "acc", "period"]
    for c in ("who", "period"):
        d[c] = d[c].astype(str).str.strip()
    d["group"] = d.tag.str[:8]
    return d.sort_values(["tag", "t"]).reset_index(drop=True)


def offset(a, b):
    """Seconds to add to the clock of a to get that of b, from calls that both tags hold."""
    h, e = np.histogram((b[None, :] - a[:, None]).ravel(), np.arange(-20000, 20000, .5))
    o = e[h.argmax()] + .25
    for _ in range(3):
        d = (b[None, :] - a[:, None]).ravel() - o
        o += np.median(d[np.abs(d) < .8])
    return o, h.max(), np.sort(h)[-6]


def calls(x, period="All"):
    """Calls of a group on one clock, each once: time, end, caller (tag, "?" if not told, "-" if no tagged whale)."""
    tags = sorted(x.tag.unique())
    first = x[x.tag == tags[0]].t.to_numpy()
    parts = []
    for k in tags:
        y = x[(x.tag == k) & ((x.period == period) | ((period == "All") & (x.period != "Separate")))].copy()
        y["t"] -= 0 if k == tags[0] else offset(first, x[x.tag == k].t.to_numpy())[0]
        parts.append(y)
    y = pd.concat(parts).sort_values("t")
    out, i, t = [], 0, y.t.to_numpy()
    while i < len(y):
        j = i
        while j + 1 < len(y) and t[j + 1] - t[i] < .4:
            j += 1
        c = y.iloc[i:j + 1]
        own = c[c.who.isin(["focal", "pfocal"])].tag.unique()
        who = own[0] if len(own) == 1 else "?" if len(own) > 1 or (c.who == "unknown").any() else "-"
        out.append((t[i], (c.t + c.dur).max(), who))
        i = j + 1
    return pd.DataFrame(out, columns=["t", "end", "who"]), tags


def trains(c, tags, strict):
    """For each whale: starts of its runs, and all its calls. Strict: a run of one single call between calls of one other whale is dropped."""
    out = {}
    for k in tags:
        i = np.flatnonzero(c.who == k)
        t, e = c.t.to_numpy()[i], c.end.to_numpy()[i]
        if not len(i):
            continue
        new = np.r_[True, t[1:] - e[:-1] >= QUIET]
        size = np.diff(np.r_[np.flatnonzero(new), len(t)])
        s, w = t[new], i[new]
        if strict:
            keep = []
            for n, q in zip(size, w):
                before, after = c.iloc[q - 1] if q else None, c.iloc[q + 1] if q + 1 < len(c) else None
                wedge = n == 1 and before is not None and after is not None and before.who == after.who != k and c.t[q] - before.end < ANSWER and after.t - c.end[q] < ANSWER
                keep.append(not wedge)
            s = s[np.array(keep)]
        out[k] = s, t, e
    return out


def answers(starts, ends):
    """How many starts come 0 to 4 s after the end of the last call of another whale."""
    i = np.searchsorted(ends, starts, side="right") - 1
    return int(np.sum((i >= 0) & (starts - ends[np.maximum(i, 0)] <= ANSWER)))


def score(groups, n=4000):
    """Answers in all groups against the same after each whale's starts are moved by 20 to 120 s against the others."""
    real, null, each = 0, np.zeros(n), {}
    for g, tr in groups.items():
        r, q, m = 0, np.zeros(n), 0
        for k, (s, _, _) in tr.items():
            ends = np.sort(np.concatenate([v[2] for u, v in tr.items() if u != k]))
            if not len(ends):
                continue
            r += answers(s, ends)
            m += len(s)
            q += [answers(s + h, ends) for h in rng.choice([-1, 1], n) * rng.uniform(20, 120, n)]
        real, null, each[g] = real + r, null + q, (r, q.mean(), m)
    d = np.abs(null - null.mean())
    return real, null.mean(), np.quantile(null, [.025, .975]), (1 + np.sum(d >= abs(real - null.mean()))) / (n + 1), each


if __name__ == "__main__":
    d = table(sys.argv[1])
    if "--clocks" in sys.argv:
        for g, x in d.groupby("group"):
            tags = sorted(x.tag.unique())
            for k in tags[1:]:
                o, top, sixth = offset(x[x.tag == tags[0]].t.to_numpy(), x[x.tag == k].t.to_numpy())
                print(f"{tags[0]} to {k}: {o:+.1f} s, {top} calls in the best half second, {sixth} in the sixth")
    strict = "--loose" not in sys.argv
    period = "Concurrent" if "--concurrent" in sys.argv else "Validation" if "--validation" in sys.argv else "All"
    data = {g: trains(*calls(x, period), strict) for g, x in d.groupby("group")}
    if "--count" in sys.argv:
        for g, x in d.groupby("group"):
            c, _ = calls(x, period)
            print(f"{g}: {len(c)} calls, " + ", ".join(f"{k} {n}" for k, n in c.who.value_counts().items()) + " | runs of calls: " + ", ".join(f"{k} {len(v[0])}" for k, v in data[g].items()))
    if "--planted" in sys.argv:
        for share in (0, .05, .1, .15, .2, .3):
            hit = 0
            for _ in range(100):
                made = {}
                for g, tr in data.items():
                    new = {}
                    for k, (s, t, e) in tr.items():
                        h = rng.choice([-1, 1]) * rng.uniform(130, 300)
                        new[k] = [s + h, t + h, e + h]
                    for k in new:
                        ends = np.sort(np.concatenate([v[2] for u, v in new.items() if u != k] or [np.array([])]))
                        m = rng.random(len(new[k][0])) < share
                        if len(ends):
                            new[k][0][m] = rng.choice(ends, m.sum()) + rng.uniform(.3, 3, m.sum())
                    made[g] = new
                r, mean, _, p, each = score(made, 200)
                hit += p < .05 and sum(np.sign(a - b) == np.sign(r - mean) for a, b, _ in each.values()) >= 4
            print(f"{100 * share:.0f}% of the runs begun as answers: vote passes in {hit}% of 100 sets", flush=True)
    if "--real" in sys.argv:
        r, mean, ci, p, each = score(data)
        same = sum(np.sign(a - b) == np.sign(r - mean) for a, b, _ in each.values())
        print(f"{period}, {'without wedged single calls' if strict else 'all runs'}: {r} of {sum(v[2] for v in each.values())} runs begin within 4 s of the end of a companion's call, by chance {mean:.1f} ({ci[0]:.0f} to {ci[1]:.0f}), x{r / mean:.2f}, two-sided p {p:.4f}, same direction in {same} of {len(each)} groups")
        print("  by group: " + ", ".join(f"{g} {a} against {b:.1f} of {m}" for g, (a, b, m) in each.items()))
