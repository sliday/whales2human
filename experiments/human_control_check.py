"""Second program for human_control.py: one draw, counted and fitted again.

From the first program it takes only the choice of people and stretches.
Words, runs, acts, features and fits are done here with plain loops and
scipy's L-BFGS instead of Newton steps.

    python -I experiments/human_control_check.py RETAG AMI_DIR OUT.jsonl DRAW
"""
import json
import math
import os
import re
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_control as first  # noqa: E402  (sampling only)

retag, ami, scores, draw = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
GROUP = {"bck": 0, "stl": 1, "fra": 1, "inf": 2, "ass": 3, "und": 3, "be.pos": 3, "be.neg": 3, "oth": 3,
         "sug": 4, "off": 4, "el.inf": 5, "el.sug": 5, "el.ass": 5, "el.und": 5}
names = dict(re.findall(r'nite:id="ami_da_(\d+)" name="([^"]+)"', open(ami + "/ontologies/da-types.xml").read()))


def runs_of(meeting, letter):
    acts = {}
    txt = open("%s/dialogueActs/%s.%s.dialog-act.xml" % (ami, meeting, letter), encoding="latin-1").read()
    for block in txt.split("<dact ")[1:]:
        t = re.search(r"ami_da_(\d+)", block)
        span = [int(x) for x in re.findall(r"words(\d+)\)", re.search(r'child href="([^"]+)"', block).group(1))]
        for i in range(span[0], span[-1] + 1):
            acts[i] = GROUP[names[t.group(1)]] if t else 1
    ws = []
    for line in open("%s/words/%s.%s.words.xml" % (ami, meeting, letter), encoding="latin-1"):
        m = re.search(r'<w nite:id="[^"]*words(\d+)"([^>]*)>(.*)</w>', line)
        if not m or 'punc="true"' in m.group(2) or not re.search(r"\w", re.sub(r"&#\d+;", "", m.group(3))):
            continue
        s, e = (re.search(k + r'="([\d.]+)"', m.group(2)) for k in ("starttime", "endtime"))
        if s and e and float(e.group(1)) >= float(s.group(1)):
            ws.append((float(s.group(1)), float(e.group(1)), acts.get(int(m.group(1)), 1)))
    out = []
    for s, e, k in sorted(ws):
        if out and s - out[-1]["e"] < 0.5:
            out[-1].update(e=max(e, out[-1]["e"]), n=out[-1]["n"] + 1, last=k)
        else:
            out.append(dict(s=s, e=e, n=1, first=k, last=k))
    return out


letters = {}
for block in open(ami + "/corpusResources/meetings.xml").read().split("<meeting ")[1:]:
    ob = re.search(r'observation="(\w+)"', block).group(1)
    for sp in re.findall(r"<speaker [^>]+>", block):
        letters[(ob, re.search(r'global_name="(\w+)"', sp).group(1))] = re.search(r'nxt_agent="(\w)"', sp).group(1)

shape, big = first.whale_shape(first.whale_recordings(retag))
rng = np.random.default_rng([2026, 12, 22, 1, draw])
picked = first.human_sample(first.meetings(ami, first.SCORED, 0.5), shape, rng, 1, False)
cache, recs = {}, []
for r in picked:
    g, who = r["who"]
    for m in [x + y for x in [g] for y in "abcd"]:
        if (m, who) not in letters or not os.path.exists("%s/words/%s.A.words.xml" % (ami, m)):
            continue
        if m not in cache:
            cache[m] = {p: runs_of(m, l) for (o, p), l in letters.items() if o == m}
        own = [x for x in cache[m][who] if r["own"][0][0] <= x["s"] <= r["own"][-1][0]]
        if [x["s"] for x in own] == [x[0] for x in r["own"]]:
            oth = [x for p, l in cache[m].items() if p != who for x in l if r["lo"] <= x["s"] < r["hi"]]
            recs.append((r["day"], own, sorted(oth, key=lambda x: x["s"])))
            break
    else:
        sys.exit("a stretch could not be found again")


def hist(own, k):
    p, g = own[k - 1], None
    if k >= 2 and 0 < p["s"] - own[k - 2]["e"] <= 30:
        g = p["s"] - own[k - 2]["e"]
    return [math.log(p["n"]), math.log(max(p["e"] - p["s"], 1e-3)), math.log(g) if g else 0, 0 if g else 1]


SIX = [(0, .5), (.5, 1), (1, 2), (2, 4), (4, 8), (8, 1e9)]
B, Y, Q, D = [], [], [], []          # when
W, C, E = {"size": [], "act": []}, {"size": [], "act": []}, []
size = lambda x: sum(x["n"] >= c for c in (2, 3, 4, 8, 18))
gap_no = 0
for day, own, oth in recs:
    for k in range(1, len(own)):
        p, q = own[k - 1], own[k]
        gap = q["s"] - p["e"]
        if not 0 < gap <= 30:
            continue
        h = hist(own, k)
        for b in range(int(gap / .25) + 1):
            t = p["e"] + .25 * b
            row = [float(lo <= .25 * b < hi) for lo, hi in SIX] + h
            row.append(math.log1p(sum(t - 60 <= x["s"] < t for x in own)))
            n30 = sum(t - 30 <= x["s"] < t for x in oth)
            row += [math.log1p(n30), n30 == 0, any(x["s"] < t < x["e"] for x in oth)]
            done = [x for x in oth if x["e"] <= t]
            last = max(done, key=lambda x: x["e"]) if done else None
            ago = t - last["e"] if last else 1e9
            row += [0 <= ago < 1, 1 <= ago < 2, 2 <= ago < 4, 4 <= ago < 8]
            row += [math.log(last["n"]), math.log(max(last["e"] - last["s"], 1e-3))] if ago < 30 else [0, 0]
            B.append([float(x) for x in row])
            Y.append(float(b == int(gap / .25)))
            Q.append(gap_no)
            D.append(day)
        gap_no += 1
        E.append(day)
        c = [x for x in oth if p["e"] < x["e"] < q["s"]]
        c = max(c, key=lambda x: x["e"]) if c else None
        n60 = sum(q["s"] - 60 <= x["s"] < q["s"] for x in oth)
        for kind in ("size", "act"):
            mine = size if kind == "size" else (lambda x: x["first"])
            theirs = size if kind == "size" else (lambda x: x["last"])
            one = lambda v: [float(v == i) for i in range(6)]
            row = one(mine(p)) + (one(mine(own[k - 2])) + [0.] if k >= 2 else [0.] * 6 + [1.])
            row += [math.log(gap), math.log(max(p["e"] - p["s"], 1e-3)), math.log1p(n60), float(c is None)]
            row += one(theirs(c)) + [math.log(max(c["e"] - c["s"], 1e-3)), float(theirs(c) == mine(p)),
                                     math.log(max(q["s"] - c["e"], 1e-3))] if c else [0.] * 9
            W[kind].append(row)
            C[kind].append(mine(q))


def fit_logit(A, y, free):
    pen = np.array([0.] * free + [1.] * (A.shape[1] - free))

    def f(w):
        z = A @ w
        return np.logaddexp(0, z).sum() - y @ z + .5 * pen @ w ** 2, A.T @ (1 / (1 + np.exp(-z)) - y) + pen * w
    return minimize(f, np.zeros(A.shape[1]), jac=True, method="L-BFGS-B", options=dict(maxiter=9000, maxfun=20000, ftol=1e-13, gtol=1e-6)).x


def norm(A, tr):
    m, s = A[tr].mean(0), A[tr].std(0)
    s[s == 0] = 1
    return (A - m) / s


B, Y, Q, D, E = np.array(B), np.array(Y), np.array(Q), np.array(D), np.array(E)
print("recordings %d, gaps %d, steps %d" % (len(recs), gap_no, len(Y)))
bits = {}
for name, upto in (("M0", 11), ("M1", 13), ("M2", 18), ("M3", 20)):
    v = np.zeros(gap_no)
    for d in sorted(set(D)):
        te = D == d
        A = np.hstack([B[:, :6], norm(B[:, 6:upto], ~te)])
        z = A[te] @ fit_logit(A[~te], Y[~te], 6)
        np.add.at(v, Q[te], (Y[te] * z - np.logaddexp(0, z)) / math.log(2))
    bits[name] = v
mean = lambda v: np.array([v[E == d].mean() for d in sorted(set(E))])
got = {"when omnibus": mean(bits["M3"] - bits["M0"]), "when timing": mean(bits["M2"] - bits["M1"]),
       "when form": mean(bits["M3"] - bits["M2"])}
for kind in ("size", "act"):
    X, y, lb = np.array(W[kind]), np.array(C[kind]), {}
    for name, upto in (("M1", 17), ("M2", 26)):
        v = np.zeros(gap_no)
        for d in sorted(set(E)):
            te = E == d
            A = np.hstack([np.ones((len(X), 1)), norm(X[:, :upto], ~te)])
            k = A.shape[1]
            pen = np.r_[1e-3, np.ones(k - 1)]

            def f(w):
                w = w.reshape(5, k)
                z = np.hstack([np.zeros((int((~te).sum()), 1)), A[~te] @ w.T])
                top = np.logaddexp.reduce(z, 1)
                p = np.exp(z - top[:, None])
                p[np.arange(len(p)), y[~te]] -= 1
                return (top - z[np.arange(len(z)), y[~te]]).sum() + .5 * (pen * w ** 2).sum(), \
                    (p[:, 1:].T @ A[~te] + pen * w).ravel()
            w = minimize(f, np.zeros(5 * k), jac=True, method="L-BFGS-B",
                         options=dict(maxiter=9000, maxfun=20000, ftol=1e-13, gtol=1e-6)).x.reshape(5, k)
            z = np.hstack([np.zeros((int(te.sum()), 1)), A[te] @ w.T])
            v[te] = (z[np.arange(len(z)), y[te]] - np.logaddexp.reduce(z, 1)) / math.log(2)
        lb[name] = v
    got["what " + kind] = mean(lb["M2"] - lb["M1"])
for path in scores.split(","):
    for line in open(path):
        o = json.loads(line)
        if o["draw"] == draw:
            for k, v in got.items():
                if k in o:
                    print("%-13s first %+.4f  again %+.4f  largest date difference %.5f" % (
                        k, o[k][0], v.mean(), np.abs(v - np.array(o[k][2])).max()))
