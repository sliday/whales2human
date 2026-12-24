"""Method B, a second opinion that shares only the pressure with method A. Dive phases come from depth alone, strokes and
turning from the magnetometer, behaviour from a hidden Markov model whose nine states are named by the rules in name()."""
import numpy as np
from scipy.ndimage import gaussian_filter1d as gauss
from scipy.signal import filtfilt, find_peaks, firwin
from labels import persec

STATES = 9


def viterbi(E, logT):
    n, k = E.shape
    s, back = E[0], np.zeros((n, k), np.int8)
    for i in range(1, n):
        c = s[:, None] + logT
        back[i] = c.argmax(0)
        s = c[back[i], range(k)] + E[i]
    o = np.empty(n, int)
    o[-1] = s.argmax()
    for i in range(n - 1, 0, -1):
        o[i - 1] = back[i, o[i]]
    return o


def phases(P):
    """Surface, shallow, down, level, up from depth and vertical speed in 5 s steps."""
    m = len(P) // 5
    D = P[:m * 5].reshape(m, 5).mean(1)
    v = np.gradient(gauss(D, 1)) / 5
    below, deep, i = D > 6, np.zeros(m, bool), 0
    while i < m:
        j = i + 1
        if below[i]:
            while j < m and below[j]:
                j += 1
            deep[i:j] = D[i:j].max() >= 200
        i = j
    like = lambda mu, s: np.where(deep, -.5 * ((v - mu) / s) ** 2 - np.log(s), -1e3)
    E = np.c_[np.where(below, -8, 0), np.where(below & ~deep, 0, -8), like(1.2, .35), like(0, .55), like(-1.3, .35)].astype(float)
    T = np.full((5, 5), -1e3)
    np.fill_diagonal(T, 0)
    for a, b, c in ((0, 1, -2), (1, 0, -2), (0, 2, -2), (2, 3, -12), (3, 4, -12), (4, 0, -2), (4, 1, -4), (1, 2, -4), (2, 4, -14), (4, 2, -14)):
        T[a, b] = c
    o = viterbi(E, T)
    return np.r_[np.repeat(o, 5), np.full(len(P) - m * 5, o[-1])]


def strokes(d):
    """Peaks of the small rotation about the lateral axis, as the magnetic field shows it."""
    fs, M = d["fs"], d["M"] / np.median(np.linalg.norm(d["M"], axis=1))
    low = np.c_[tuple(gauss(M[:, i], 2 * fs) for i in range(3))]
    D, q = M - low, low[:, 0] ** 2 + low[:, 2] ** 2
    x = np.degrees((D[:, 0] * low[:, 2] - D[:, 2] * low[:, 0]) / np.maximum(q, .05))
    x = filtfilt(firwin(int(10 * fs) | 1, (.1, .6), pass_zero=False, fs=fs), 1, x)
    if d["tag"] == "sw14_114b":
        x = -x              # its magnetometer rocks against gravity in every phase
    k, r = find_peaks(x, prominence=2.5, distance=int(1.7 * fs))
    w, p = int(5 * fs), r["prominences"]
    ok = [min(x[max(0, i - w):i + 1].min(), x[i:i + w].min()) < -.25 * h for i, h in zip(k, p)]
    return k[ok] / fs, np.sqrt(q / (M ** 2).sum(1))


def method_b(d):
    P = persec(d["p"], d)
    n, i = len(P), np.arange(len(P))
    m = persec(d["M"] / np.linalg.norm(d["M"], axis=1)[:, None], d)
    st, see = strokes(d)
    k = np.r_[np.zeros((1, 3)), np.cumsum(m, 0)]
    a, b = k[i] - k[np.maximum(i - 5, 0)], k[np.minimum(i + 5, n)] - k[i]
    turn = np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=1), (a * b).sum(1)))
    v = d["A"] - np.c_[tuple(gauss(d["A"][:, c], d["fs"]) for c in range(3))]
    mm = np.c_[tuple(gauss(d["M"][:, c], .1 * d["fs"]) for c in range(3))]
    mm /= np.linalg.norm(mm, axis=1)[:, None]
    rate = np.r_[np.degrees(np.linalg.norm(np.diff(mm, axis=0), axis=1)) * d["fs"], 0]
    return dict(depth=P, phase=phases(P), stroke=np.bincount(st.astype(int), minlength=n)[:n], see=persec(see, d), turn=turn,
                dyn=persec(np.linalg.norm(v, axis=1), d), spin=persec(rate, d, np.maximum), grav=persec(d["A"], d), stroke_s=st)


def steps(f):
    """Seven numbers for every 10 s."""
    n = len(f["depth"]) // 10
    c = lambda x: x[:n * 10].reshape(n, 10).mean(1)
    g = f["grav"][:n * 10].reshape(n, 10, 3).mean(1)
    g /= np.linalg.norm(g, axis=1)[:, None]
    rot = np.degrees(np.arccos(np.clip((g * np.r_[g[:1], g[:-1]]).sum(1), -1, 1)))
    D = c(f["depth"])
    return np.c_[np.log(D.clip(.5)), np.log(np.abs(np.gradient(D)) / 10 + .05), np.log(rot + 1), np.log(c(f["turn"]) + 1),
                 np.log(c(f["dyn"]) + 1e-3), np.abs(g[:, 0]), c(f["stroke"].astype(float)) * 10]


def fit(X, seed, K=STATES):
    Z = np.concatenate(X)
    mu0, sd = Z.mean(0), Z.std(0)
    S = [(x - mu0) / sd for x in X]
    Z, r = np.concatenate(S), np.random.default_rng(seed)
    mu = Z[r.choice(len(Z), 1)]
    while len(mu) < K:
        q = ((Z[:, None] - mu) ** 2).sum(2).min(1)
        mu = np.r_[mu, Z[r.choice(len(Z), 1, p=q / q.sum())]]
    va, T, old = np.ones((K, Z.shape[1])), np.full((K, K), .03 / (K - 1)), -np.inf
    np.fill_diagonal(T, .97)
    for _ in range(40):
        N, A, B, C, L = np.zeros(K), np.zeros_like(mu), np.zeros_like(mu), np.zeros((K, K)), 0
        for x in S:
            e = -.5 * (((x[:, None] - mu) ** 2 / va).sum(2) + np.log(va).sum(1))
            mx = e.max(1, keepdims=True)
            e = np.exp(e - mx) + 1e-12
            n, f, s, p = len(x), np.empty((len(x), K)), np.empty(len(x)), np.full(K, 1 / K) * e[0]
            for i in range(n):
                if i:
                    p = (f[i - 1] @ T) * e[i]
                s[i] = p.sum()
                f[i] = p / s[i]
            b, G = np.ones(K), np.empty((n, K))
            G[-1] = f[-1]
            for i in range(n - 2, -1, -1):
                h = e[i + 1] * b
                C += np.outer(f[i], h) * T / s[i + 1]
                b = T @ h / s[i + 1]
                G[i] = f[i] * b
            N += G.sum(0)
            A += G.T @ x
            B += G.T @ x ** 2
            L += np.log(s).sum() + mx.sum()
        mu = A / N[:, None]
        va, T = (B / N[:, None] - mu ** 2).clip(.02), C / C.sum(1, keepdims=True)
        if L - old < 1e-5 * abs(L):
            break
        old = L
    return dict(mu=mu, va=va, T=T, mu0=mu0, sd=sd, L=L)


def name(h):
    """Behaviour number of each state (labels.BEHAVIOUR) from its typical depth, posture, rotation and strokes."""
    out = []
    for r in h["mu"] * h["sd"] + h["mu0"]:
        depth, speed, rot, nose, stroke = np.exp(r[0]), np.exp(r[1]), np.exp(r[2]) - 1, r[5], r[6]
        in_dive = depth > 150 or (depth > 35 and speed > .8)
        out.append(0 if in_dive else 2 if nose > .85 and stroke < .5 else 1 if rot <= 10 and depth < 4 else 0)
    return np.array(out)


def behaviours(features):
    """One label per second and tag, from the best of three fits to all tags."""
    X = [steps(f) for f in features]
    h = max((fit(X, seed) for seed in range(3)), key=lambda h: h["L"])
    for f, x in zip(features, X):
        z = (x - h["mu0"]) / h["sd"]
        e = -.5 * (((z[:, None] - h["mu"]) ** 2 / h["va"]).sum(2) + np.log(h["va"]).sum(1))
        o = name(h)[viterbi(e, np.log(h["T"] + 1e-12))]
        yield np.r_[np.repeat(o, 10), np.full(len(f["depth"]) - 10 * len(o), o[-1])]
