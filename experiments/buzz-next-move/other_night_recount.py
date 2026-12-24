"""Second program for other-night-plan.md, written from the plan's text. Shares no code with other_night.py.
python -I other_night_recount.py Manuscript_mtab_etab.Rd [turns]"""
import hashlib
import os
import random
import sys
import warnings

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
import pandas as pd
import rdata

warnings.filterwarnings("ignore")
path, turns = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 999
if hashlib.sha256(open(path, "rb").read()).hexdigest() != \
        "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb":
    sys.exit("another file")
m = rdata.read_rda(path)["mtab"]
m = m[m.Tag_ID.astype(str).str.startswith("sw05_199")]
FOUR = ("Surface", "Descent", "LRS", "Ascent")

whale = {}
for tag, g in m.groupby(m.Tag_ID.astype(str)):
    g = g.sort_values("Start_UTC").reset_index(drop=True)
    d = pd.DataFrame({"at": g.Start_UTC.astype(float), "state": g.state.astype(str)})
    d["buzz"] = (g.nBUZZ > 0).astype(float).where(g.nBUZZ.notna()).rolling(5).sum()
    d["click"] = (g.RC_prop.astype(float) / 60).rolling(5).sum()
    d["age"] = np.log(1 + d.groupby((d.state != d.state.shift()).cumsum()).cumcount())
    d["next"] = d.state.shift(-1)
    d["fine"] = (g.Session.astype(str) == "Baseline") & g.nBUZZ.notna()
    whale[tag] = d
usable = {k: d[d.fine & d.buzz.notna()] for k, d in whale.items()}
begin = max(d["at"].min() for d in usable.values())
end = min(d["at"].max() for d in usable.values())
size = int((end - begin) // 60) - 1
ring = {k: d[d["at"] > begin - .5].reset_index(drop=True) for k, d in whale.items()}

pairs = []
for me, L in ring.items():
    mine = L.iloc[1:size]
    keep = mine.fine & L.fine.shift(-1).iloc[1:size].fillna(False).astype(bool) & mine.state.isin(FOUR) & mine.buzz.notna()
    mine = mine[keep]
    for you, S in ring.items():
        if you == me:
            continue
        # the last minute of the sender that began by the start of the listener's minute
        row = np.array([int((S["at"] <= t + .5).sum()) - 1 for t in mine["at"]])
        s = S.iloc[:size]
        pairs.append(dict(me=me, you=you, row=row, y=(mine.next != mine.state).to_numpy(float), state=mine.state.to_numpy(),
                          own=mine[["age", "buzz", "click"]].to_numpy(float),
                          hers=np.column_stack([(s.state == q).to_numpy(float) for q in FOUR]
                                               + [s.age, s.age * (s.state == "LRS")]),
                          fine=(s.fine & s.buzz.notna()).to_numpy(), buzz=s.buzz.to_numpy(), click=s.click.to_numpy()))


def solve(X, y):
    """Weighted least squares repeated until it settles."""
    X = np.column_stack([X, np.ones(len(X))])
    b, ridge = np.zeros(X.shape[1]), np.sqrt(1e-4) * np.eye(X.shape[1])
    for _ in range(60):
        eta = np.clip(X @ b, -30, 30)
        mu = 1 / (1 + np.exp(-eta))
        w = np.sqrt(np.maximum(mu * (1 - mu), 1e-12))
        new = np.linalg.lstsq(np.vstack([X * w[:, None], ridge]),
                              np.r_[w * eta + (y - mu) / w, np.zeros(len(b))], rcond=None)[0]
        done = np.abs(new - b).max() < 1e-7
        b = new
        if done:
            break
    cov = np.linalg.pinv((X * (w ** 2)[:, None]).T @ X + 1e-4 * np.eye(len(b)))
    return b[0], b[0] / cov[0, 0] ** .5


def night(turn, cue):
    got = []
    for q in FOUR:
        X, Y = [], []
        for p in pairs:
            r = (p["row"] + turn[p["you"]] - turn[p["me"]]) % size
            k = (p["state"] == q) & p["fine"][r]
            X.append(np.column_stack([p[cue][r], p["own"], p["hers"][r]])[k])
            Y.append(p["y"][k])
        got.append(solve(np.vstack(X), np.concatenate(Y)))
    return np.array(got)


def spin(rnd):
    while True:
        t = {k: rnd.randrange(size) for k in ring}
        v = sorted(t.values())
        if min(v[1] - v[0], v[2] - v[1], v[0] + size - v[2]) >= 20:
            return t


print(f"{size} shared minutes,", {q: (int(sum((p['state'] == q).sum() for p in pairs)),
                                      int(sum(p['y'][p['state'] == q].sum() for p in pairs))) for q in FOUR})
rnd = random.Random(1518)
for cue in ("buzz", "click"):
    seen = night(dict.fromkeys(ring, 0), cue)
    luck = np.array([night(spin(rnd), cue) for _ in range(turns)])
    all_four = (1 + ((luck[..., 1] ** 2).sum(1) >= (seen[:, 1] ** 2).sum()).sum()) / (turns + 1)
    sooner = (1 + (luck[:, 0, 0] >= seen[0, 0]).sum()) / (turns + 1)
    print(cue, "raw slopes", np.round(seen[:, 0], 4), "all four p", round(all_four, 4), "leaves the surface sooner p", round(sooner, 4))
