"""Do one tagged whale's feeding buzzes tell when another leaves the state it is in?

python -I next_move.py Supplementary_data.Rdata [--plan]
--plan prints counts and power only, never the observed cue beside the observed outcome.
"""
import hashlib
import sys
import warnings

import numpy as np
import rdata

warnings.filterwarnings("ignore")
SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
GROUPS = {"29 Aug": ["241a", "241b"], "1-2 Sep": ["244a", "245a"],
          "12 Sep": ["255b", "255c", "255d"], "16 Sep": ["259a", "259b"]}
STATES = ["Surface", "Descent", "LRS", "Ascent"]
WORDS = {"Surface": "leaves the surface", "Descent": "ends the way down",
         "LRS": "ends the search at depth", "Ascent": "ends the way up"}
WINDOW, NEAR, DEALS = 5, 20, 4999


def load(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "another release of the table"
    d = rdata.read_rda(path)
    m = d["mtab"].copy()
    m["ok"] = np.asarray(d["fitBool_baseline"], bool)
    m["minute"] = (m["datetime"] // 60).astype(int)
    tags = {}
    for name in {n for g in GROUPS.values() for n in g}:
        r = m[m["ind"].astype(str) == "sw19_" + name].drop_duplicates("minute").sort_values("minute")
        first = int(r["minute"].iloc[0])
        n = int(r["minute"].iloc[-1]) - first + 1
        at = r["minute"].to_numpy() - first
        state = np.full(n, "", object)
        state[at] = r["state"].astype(str).to_numpy()
        ok = np.zeros(n, bool)
        ok[at] = r["ok"].to_numpy()
        buzz = np.full(n, np.nan)
        buzz[at] = r["BUZZ_pres"].to_numpy(float)
        stay = np.zeros(n)                       # minutes already spent in this state
        for i in range(1, n):
            stay[i] = stay[i - 1] + 1 if state[i] == state[i - 1] else 0
        past = np.full(n, np.nan)                # minutes with a buzz among the last five
        for i in range(WINDOW - 1, n):
            past[i] = buzz[i - WINDOW + 1:i + 1].sum()
        tags[name] = dict(first=first, n=n, state=state, ok=ok, stay=stay, past=past)
    return tags


def pairs(tags):
    """One entry for two whales: the shared minutes and what each does in them."""
    out = []
    for date, names in GROUPS.items():
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                A, B = tags[a], tags[b]
                lo = max(A["first"], B["first"])
                hi = min(A["first"] + A["n"], B["first"] + B["n"])
                cut = {}
                for k, T in ((a, A), (b, B)):
                    s = slice(lo - T["first"], hi - T["first"])
                    cut[k] = {f: T[f][s] for f in ("state", "ok", "stay", "past")}
                out.append((date, a, b, hi - lo, cut))
    return out


def rows(L):
    """Minutes of a listener with a known next minute, and whether it moves on."""
    s, n = L["state"], len(L["state"])
    t = np.arange(n - 1)
    good = L["ok"][t] & L["ok"][t + 1] & np.isfinite(L["past"][t]) & np.isin(s[t], STATES) & (s[t + 1] != "")
    t = t[good]
    return t, (s[t + 1] != s[t]).astype(float)


def logistic(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(40):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        H = (X * (p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(len(b))
        step = np.linalg.solve(H, X.T @ (y - p))
        b += step
        if abs(step).max() < 1e-8:
            break
    return p


class Table:
    """All directed pairs. The sender's record can be slid against the listener's."""

    def __init__(self, tags, lead=0):
        self.parts, self.lead = [], lead
        for q, (date, a, b, n, cut) in enumerate(pairs(tags)):
            for who, other in ((a, b), (b, a)):
                t, y = rows(cut[who])
                L, S = cut[who], cut[other]
                self.parts.append(dict(q=q, n=n, t=t, y=y, state=L["state"][t], date=date, who=who,
                                       own=np.c_[np.ones(len(t)), np.log1p(L["stay"][t]), L["past"][t]],
                                       past=S["past"], sok=S["ok"], deep=(S["state"] == "LRS").astype(float)))
        self.n = [p[3] for p in pairs(tags)]
        self.y = np.concatenate([p["y"] for p in self.parts])
        self.state = np.concatenate([p["state"] for p in self.parts])
        self.own = np.concatenate([p["own"] for p in self.parts])
        self.date = np.concatenate([[p["date"]] * len(p["t"]) for p in self.parts])
        self.fit()

    def fit(self, y=None):
        y = self.y if y is None else y
        self.p = np.zeros(len(y))
        for s in STATES:
            k = self.state == s
            self.p[k] = logistic(self.own[k], y[k])

    def sender(self, shift):
        """Buzz minutes and search state of the sender, slid by one amount per pair of whales."""
        x, d, ok = [], [], []
        for p in self.parts:
            i = (p["t"] + self.lead + shift[p["q"]]) % p["n"]
            x.append(p["past"][i]); d.append(p["deep"][i]); ok.append(p["sok"][i])
        x, d, ok = np.concatenate(x), np.concatenate(d), np.concatenate(ok)
        return x, d, ok & np.isfinite(x)

    def slopes(self, shift, y=None, keep=None):
        """One-step slope and z of the sender's buzz minutes in each state of the listener,
        beyond the listener's own past and the sender's own state."""
        y = self.y if y is None else y
        x, d, ok = self.sender(shift)
        if keep is not None:
            ok = ok & keep
        out = []
        for s in STATES:
            k = ok & (self.state == s)
            X = np.c_[self.own[k], d[k], x[k]]
            w = self.p[k] * (1 - self.p[k])
            V = np.linalg.pinv((X * w[:, None]).T @ X)
            b = V @ (X.T @ (y[k] - self.p[k]))
            out.append((b[-1], b[-1] / np.sqrt(V[-1, -1])))
        return np.array(out)

    def deal(self, rng):
        return [int(rng.integers(NEAR, n - NEAR)) for n in self.n]


def whole(sl):
    return float((sl[:, 1] ** 2).sum())


def power(T, rng, sims=300, null=200):
    """Outcomes drawn from the listener's own past, with a planted slope on a slid (false) sender."""
    base = T.p.copy()
    logit = np.log(base / (1 - base))
    deals = [T.deal(rng) for _ in range(null)]
    for ratio in (1.0, 1.1, 1.2, 1.3, 1.5):
        hit = 0
        for _ in range(sims):
            true = T.deal(rng)
            x, _, ok = T.sender(true)
            x = np.where(ok, x, 0)
            sign = np.zeros(len(x))
            for s in STATES:
                sign[T.state == s] = rng.choice([-1, 1])
            y = (rng.random(len(x)) < 1 / (1 + np.exp(-(logit + sign * np.log(ratio) * (x - x.mean()))))).astype(float)
            T.fit(y)
            seen = whole(T.slopes(true, y))
            by_luck = [whole(T.slopes([(a + b) % n for a, b, n in zip(true, d, T.n)], y)) for d in deals]
            hit += (1 + sum(v >= seen for v in by_luck)) / (null + 1) <= .05
        print(f"   odds x{ratio} or /{ratio} for each buzz minute in all four states -> found {hit / sims:.0%}", flush=True)
    T.fit()


def main():
    tags = load(sys.argv[1])
    T = Table(tags)
    rng = np.random.default_rng(1655)
    if "--plan" in sys.argv:
        for q, (date, a, b, n, _) in enumerate(pairs(tags)):
            print(f"{date}: {a} and {b}, {n} shared minutes")
        for s in STATES:
            k = T.state == s
            print(f"{s}: {k.sum()} minutes at risk, {int(T.y[k].sum())} times it {WORDS[s]}")
        print("power")
        power(T, rng)
        return
    zero = [0] * len(T.n)
    seen = T.slopes(zero)
    deals = [T.deal(rng) for _ in range(DEALS)]
    luck = np.array([T.slopes(d) for d in deals])
    total = (luck[:, :, 1] ** 2).sum(1)
    print(f"all four states: statistic {whole(seen):.2f}, by chance {np.median(total):.2f} "
          f"(95% below {np.quantile(total, .95):.2f}), p {(1 + (total >= whole(seen)).sum()) / (DEALS + 1):.4f}")
    for i, s in enumerate(STATES):
        b, c = seen[i, 0], luck[:, i, 0]
        p = (1 + (abs(c - c.mean()) >= abs(b - c.mean())).sum()) / (DEALS + 1)
        lo, hi = np.exp(b - np.quantile(c - c.mean(), [.975, .025]) - c.mean())
        print(f"   {WORDS[s]}: odds x{np.exp(b - c.mean()):.2f} for each buzz minute (95% {lo:.2f} to {hi:.2f}), p {p:.3f}")


if __name__ == "__main__":
    main()
