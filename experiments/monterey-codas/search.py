"""Second Monterey Bay coda search (T-1568), with multi-shuffle null ranges and shuffled-planted controls.

A 60 s window is flagged by:
  - share rule:  >= 2 isolated groups (4-20 clicks, <= 0.6 s internal gaps, > 0.6 s margins, median ICI 0.03-0.4 s)
                 holding >= 60% of the window's clicks;
  - rhythm rule: >= 2 such groups matching a held-out S01 Dominica coda rhythm (same click count,
                 total duration 0.15-3.0 s, every normalized ICI within 15%).

Usage:
  python3 experiments/monterey-codas/search.py <monterey_clicks.parquet> <sperm-whale-dialogues.csv>
  python3 experiments/monterey-codas/search.py experiments/monterey-codas/click_times_4_49.csv <sperm-whale-dialogues.csv>

The second form needs no download: the committed click times give the same 4-49 numbers. Every band has its own
random seed, so a band does not depend on the others.

Five trial windows from `mars_scan.py --trial` are in the published table. They are not the first file of their
slot at 60 s, so they are left out here. Every regular window starts at 60 s and no trial window in the table does.
"""
import sys
import numpy as np
import pandas as pd

N_REAL_SHUF = 50
N_PLANT_SHUF = 20

if sys.argv[1].endswith(".csv"):
    d = pd.read_csv(sys.argv[1])
    d["click_times_s"] = [np.array(x.split(), float) / 1000 for x in d.click_times_ms]
else:
    d = pd.read_parquet(sys.argv[1])
    print("trial windows left out:", int((d.start_s != 60).sum()))
    d["click_times_s"] = [np.round(np.asarray(x, float), 3) for x in d.click_times_s]
d = d[d.start_s == 60].reset_index(drop=True)
c = pd.read_csv(sys.argv[2])
g = np.random.default_rng(0)

I = c[[x for x in c.columns if x.startswith("ICI")]].to_numpy(float)
C = [r[r > 0] for r in I]
C = [x for x in C if 3 <= len(x) <= 19]

half = g.permutation(len(C))
PL = [C[i] for i in half[: len(C) // 2]]
LB = {}
for i in half[len(C) // 2 :]:
    LB.setdefault(len(C[i]), []).append(C[i] / C[i].sum())
LB = {k: np.array(v) for k, v in LB.items()}


def groups(t):
    if len(t) < 4:
        return []
    return [
        x
        for x in np.split(t, np.flatnonzero(np.diff(t) > 0.6) + 1)
        if 4 <= len(x) <= 20 and x[0] > 0.6 and x[-1] < 59.4 and 0.03 <= np.median(np.diff(x)) <= 0.4
    ]


def fit(x):
    q = np.diff(x)
    b = LB.get(len(q))
    return b is not None and 0.15 < q.sum() < 3.0 and bool((np.abs(b * q.sum() / q - 1).max(1) < 0.15).any())


def score(t):
    G = groups(t)
    return len(G), sum(map(len, G)) / max(len(t), 1), sum(fit(x) for x in G)


def cand(s):
    return (s[0] >= 2 and s[1] >= 0.6, s[2] >= 2)


def shuffle_gaps(t):
    if len(t) < 2:
        return t
    return np.r_[t[0], t[0] + np.cumsum(g.permutation(np.diff(t)))]


def plant(t, k):
    for _ in range(300):
        s = np.sort(g.uniform(1, 55, k))
        if np.diff(s).min() > 3:
            break
    return np.sort(np.r_[t, np.concatenate([a + np.r_[0, np.cumsum(PL[g.integers(len(PL))])] for a in s])])


for band, (name, q) in enumerate((
    ("0-3 clicks", d[d.clicks < 4]),
    ("4-49 clicks", d[d.clicks.between(4, 49)]),
    ("50-399 clicks", d[d.clicks.between(50, 399)]),
)):
    if q.empty:
        continue
    g = np.random.default_rng([0, band])
    print(f"=== {name} (n={len(q)}) ===")
    if len(q) < 5000:
        T_all = [np.asarray(t, float) for t in q.click_times_s]
        A = np.array([cand(score(t)) for t in T_all])
        sh_sh, sh_rh, sh_ei = [], [], []
        for _ in range(N_REAL_SHUF):
            sh = np.array([cand(score(shuffle_gaps(t))) for t in T_all])
            sh_sh.append(int(sh[:, 0].sum()))
            sh_rh.append(int(sh[:, 1].sum()))
            sh_ei.append(int(sh.any(1).sum()))
        print(
            f"  REAL ({len(q)}): share={int(A[:,0].sum())} ({A[:,0].mean():.1%}), "
            f"rhythm={int(A[:,1].sum())} ({A[:,1].mean():.1%}), either={int(A.any(1).sum())} ({A.any(1).mean():.1%})"
        )
        print(
            f"  SHUFFLED x{N_REAL_SHUF}: "
            f"share={np.mean(sh_sh):.1f} [{min(sh_sh)}-{max(sh_sh)}], "
            f"rhythm={np.mean(sh_rh):.1f} [{min(sh_rh)}-{max(sh_rh)}], "
            f"either={np.mean(sh_ei):.1f} [{min(sh_ei)}-{max(sh_ei)}]"
        )

    p = q.sample(min(300, len(q)), random_state=1)
    T_p = [np.asarray(t, float) for t in p.click_times_s]
    B = np.array([cand(score(t)) for t in T_p])
    print(
        f"  SAMPLE ({len(p)}) BEFORE planting: "
        f"share={B[:,0].mean():.1%}, rhythm={B[:,1].mean():.1%}, either={B.any(1).mean():.1%}"
    )
    for k in (3, 6):
        P_t = [plant(t, k) for t in T_p]
        P_a = np.array([cand(score(t)) for t in P_t])
        ps_sh, ps_rh, ps_ei = [], [], []
        for _ in range(N_PLANT_SHUF):
            ps = np.array([cand(score(shuffle_gaps(t))) for t in P_t])
            ps_sh.append(float(ps[:, 0].mean()))
            ps_rh.append(float(ps[:, 1].mean()))
            ps_ei.append(float(ps.any(1).mean()))
        print(
            f"  +{k} codas PLANTED: "
            f"share={P_a[:,0].mean():.1%}, rhythm={P_a[:,1].mean():.1%}, either={P_a.any(1).mean():.1%}"
        )
        print(
            f"  +{k} codas SHUFFLED x{N_PLANT_SHUF}: "
            f"share={np.mean(ps_sh):.1%} [{min(ps_sh):.1%}-{max(ps_sh):.1%}], "
            f"rhythm={np.mean(ps_rh):.1%} [{min(ps_rh):.1%}-{max(ps_rh):.1%}], "
            f"either={np.mean(ps_ei):.1%} [{min(ps_ei):.1%}-{max(ps_ei):.1%}]"
        )
