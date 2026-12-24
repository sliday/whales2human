"""Does the transformer of the public notebook see the answer? See the addendum in plan.md. Needs torch.

python -I experiments/coda-delay/network.py gate
python -I experiments/coda-delay/network.py real TABLE.csv
python -I experiments/coda-delay/network.py long TABLE.csv

Both networks follow cells 246, 247 and 249 of codaspred.ipynb by Maor Assayag (repository revision aab40e2).
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import importlib.util
import sys
import warnings
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import torch
from torch import nn

PRINTED = {2: 0.128304, 5: 0.058158}


class Old(nn.Module):
    """The commented-out model: it is given A's gaps only."""
    def __init__(self, width=32, drop=.15):
        super().__init__()
        self.embedding = nn.Linear(1, width)
        self.encoder = nn.TransformerEncoder(nn.TransformerEncoderLayer(width, 2, width * 4, drop), 2, nn.LayerNorm(width))
        self.out = nn.Linear(width, 1)
        start(self.embedding, self.out)

    def forward(self, src, tgt):
        return self.out(self.encoder(self.embedding(src).permute(1, 0, 2))[-1]).unsqueeze(1)


class Code(nn.Module):
    """The notebook's position code. It is indexed by the batch and not by the place in the sequence."""
    def __init__(self, width, drop):
        super().__init__()
        self.drop = nn.Dropout(drop)
        at = torch.arange(5000.0).unsqueeze(1)
        w = torch.exp(torch.arange(0, width, 2).float() * (-np.log(10000.0) / width))
        code = torch.zeros(5000, 1, width)
        code[:, 0, 0::2], code[:, 0, 1::2] = torch.sin(at * w), torch.cos(at * w)
        self.register_buffer("code", code)

    def forward(self, x):
        return self.drop(x + self.code[:x.size(0)])


class Shown(nn.Module):
    """The displayed model: the decoder is given tgt, the value it is scored on."""
    def __init__(self, width=32, drop=.15):
        super().__init__()
        self.scale = np.sqrt(width)
        self.src, self.tgt = nn.Linear(1, width), nn.Linear(1, width)
        self.src_code, self.tgt_code = Code(width, drop), Code(width, drop)
        self.net = nn.Transformer(width, 2, 2, 2, dropout=drop, batch_first=True)
        self.out = nn.Linear(width, 1)
        start(self.src, self.tgt, self.out)

    def forward(self, src, tgt):
        return self.out(self.net(self.src_code(self.src(src) * self.scale), self.tgt_code(self.tgt(tgt) * self.scale)))


def start(*layers):
    for k in layers:
        k.weight.data.uniform_(-.1, .1)
    layers[-1].bias.data.zero_()


def train(job):
    """Return the mean test error of the last epochs, and for a trained Shown model the errors with a false answer."""
    rows, arm, seed, epochs, tail = job
    warnings.filterwarnings("ignore")
    torch.set_num_threads(1)
    v = torch.tensor(rows, dtype=torch.float32)
    x, y = v[:, :-1, None], v[:, -1:, None]
    n = len(v)
    a, b = int(.7 * n), int(.15 * n)
    order = torch.randperm(n, generator=torch.Generator().manual_seed(seed))
    tr, te = order[:a], order[a + b:]
    torch.manual_seed(1000 + seed)
    model = Old() if arm == "old" else Shown()
    opt = torch.optim.Adam(model.parameters(), lr=1e-4, weight_decay=0 if arm == "old" else 1e-4)
    loss = nn.SmoothL1Loss()
    see = {"blind": lambda s, t: (s, t * 0), "no source": lambda s, t: (s * 0, t)}.get(arm, lambda s, t: (s, t))

    def error(change=lambda t: t, on=te):
        model.eval()
        with torch.no_grad():
            false = change(y[on])
            return sum(((model(*see(x[on[i:i + 16]], false[i:i + 16])) - y[on[i:i + 16]]) ** 2).sum().item()
                       for i in range(0, len(on), 16)) / len(on)
    curve = []
    for _ in range(epochs):
        model.train()
        mix = tr[torch.randperm(a)]
        for i in range(0, a, 16):
            opt.zero_grad()
            s, t = x[mix[i:i + 16]], y[mix[i:i + 16]]
            loss(model(*see(s, t)), t).backward()
            if arm != "old":
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
        curve.append(error())
    out = {arm: float(np.mean(curve[-tail:])), arm + ", training": error(on=tr), arm + ", validation": error(on=order[a:a + b])}
    if arm == "shown":
        out["wrong"] = error(lambda t: t.roll(1, 0))
        out["mean"] = error(lambda t: torch.full_like(t, y[tr].mean()))
    if arm == "old":
        out["epoch 51"], out["epoch 101"] = curve[50], curve[100]
        X, Y, Z, T = (q.numpy().astype(float) for q in (x[tr, :, 0], y[tr, 0, 0], x[te, :, 0], y[te, 0, 0]))
        fit = lambda P, Q: np.c_[np.ones(len(Q)), Q] @ np.linalg.lstsq(np.c_[np.ones(len(P)), P], Y, rcond=None)[0]
        for name, guess in (("training mean", np.full(len(T), Y.mean())), ("CI", Z[:, -1]),
                            ("CI - constant", Z[:, -1] - (X[:, -1] - Y).mean()), ("line on CI", fit(X[:, -1:], Z[:, -1:])),
                            ("line on all gaps", fit(X, Z))):
            out[name] = float(((T - guess) ** 2).mean())
    return seed, out


def together(jobs):
    with get_context("spawn").Pool(4) as pool:
        got = {}
        for seed, out in pool.imap_unordered(train, jobs, chunksize=1):
            for k, e in out.items():
                got.setdefault(k, {})[seed] = e
    return {k: [e[s] for s in sorted(e)] for k, e in got.items()}


def show(got):
    for k, e in got.items():
        print(f"   {k:21s} median {np.median(e):.3f}   " + " ".join(f"{q:.3f}" for q in e))


def gate():
    ok = True
    for kind in ("linked", "not linked"):
        rng = np.random.default_rng(8)
        ci = rng.normal(3.7, .9, 381).clip(.5)
        cb = ci - rng.normal(.46, .31, 381) if kind == "linked" else rng.normal(3.28, .9, 381)
        r = np.c_[ci, cb]
        got = together([(r, k, 1, 1001, 200) for k in ("blind", "old")] + [(r, k, 1, 301, 100) for k in ("shown", "no source")])
        e = {k: q[0] for k, q in got.items()}
        print(kind)
        show(got)
        line = e["line on CI"] if kind == "linked" else e["training mean"]
        if kind == "linked":
            tests = [.8 <= e["old"] / line <= 1.5, .8 <= e["blind"] / line <= 1.5, e["shown"] <= .5 * line, e["wrong"] >= 2 * e["blind"]]
        else:
            tests = [e["old"] >= .8 * line, e["blind"] >= .8 * line, e["shown"] <= .2 * line, e["no source"] <= .2 * line,
                     e["wrong"] >= 1.5 * line]
        print("  ", tests)
        ok &= all(tests)
    print("gate 3", "passed" if ok else "FAILED")


def sequences(path):
    spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
    sc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sc)
    d, t, *_ = sc.load(path)
    d["_raw"] = sc.raw_index(path)
    vec = sc.gate1(d, t)[2]
    return {k: np.array([v[-k:] for v in vec if len(v) >= k]) for k in (2, 5)}


def real(path):
    seq = sequences(path)
    copies, unlike, gives, far = [], [], {"old": [], "shown": []}, {"old": [], "shown": []}
    for k in (2, 5):
        r = seq[k]
        got = together([(r, "blind", s, 1001, 200) for s in range(3)] + [(r, "old", s, 1001, 200) for s in range(5)] +
                       [(r, a, s, 301, 100) for s in range(3) for a in ("shown", "no source")])
        print(f"\nlength {k}, {len(r)} rows, printed {PRINTED[k]:.3f}")
        show(got)
        m, w, b = np.median(got["shown"]), np.array(got["wrong"]), np.array(got["blind"])
        copies.append(m <= .5 * np.median(b) and (w >= 2 * b).sum() >= 2)
        unlike.append(m >= .8 * np.median(b) and np.median(w) <= 1.25 * np.median(b))
        for a in gives:
            lo, hi = min(got[a]), max(got[a])
            gives[a].append(.67 * lo <= PRINTED[k] <= 1.5 * hi)
            far[a].append(PRINTED[k] < lo / 3 or PRINTED[k] > 3 * hi)
    print("\nQ1", "copies" if all(copies) else "does not copy" if all(unlike) else "unclear")
    word = {a: "gives them" if all(gives[a]) else "does not" if all(far[a]) else "unclear" for a in gives}
    print("Q2 printed errors:", word)


if __name__ == "__main__":
    if sys.argv[1] == "gate":
        gate()
    elif sys.argv[1] == "real":
        real(sys.argv[2])
    else:                                   # added after the score: the displayed model trained as long as in the notebook
        seq = sequences(sys.argv[2])
        for k in (2, 5):
            print(f"\nlength {k}, 1,001 epochs, printed {PRINTED[k]:.3f}")
            show(together([(seq[k], a, s, 1001, 200) for a in ("shown", "old") for s in range(3)]))
