"""Check A1 of T-429 on three dates it did not use: a companion's buzz start and the listener's own buzz start 3 to 30 s later.

python -I more_dates.py D --calibrate   wrong clocks only: eligible counts and planted effect
python -I more_dates.py D --score       the score at the true clock
python -I more_dates.py D --checks      planned checks
D holds clall.txt (S429C) and Supplementary_data.Rdata (S160W). Rules: plan.md. All scoring code is ../thirty/a1.py, unchanged.
"""
import hashlib
import sys
import types
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "thirty"))
import a1  # noqa: E402

PLAIN = a1.bad_times

SHA = {"clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
       "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"}
# (first, second, seconds): second tag's time + seconds = first tag's time.
PAIRS = [("sw03_253a", "sw03_253b", 582.55), ("sw03_253a", "sw03_253c", 2363.91), ("sw03_253b", "sw03_253c", 1781.36),
         ("sw19_255b", "sw19_255c", 3092.0), ("sw19_259a", "sw19_259b", 3804.0)]
ZERO = {"sw19_255b": 1568272302.4, "sw19_255c": 1568275394.4, "sw19_259a": 1568625922.4, "sw19_259b": 1568629726.4}


def load(folder):
    for name, digest in SHA.items():
        with open(folder / name, "rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digest, "a different " + name
    rows = {k: [] for p in PAIRS for k in p[:2]}
    with open(folder / "clall.txt") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag[1:-1] in rows and z != "NA":
                rows[tag[1:-1]].append(float(t))
    R = {k: np.unique(v) for k, v in rows.items()}
    import rdata
    new = rdata.read_rda(folder / "Supplementary_data.Rdata")
    good, new = np.asarray(new["fitBool_baseline"], bool), new["mtab"]
    loud = {}                                                # every 10 s of the listing outside baseline minutes
    for k, zero in ZERO.items():
        i = (new["ind"].astype(str) == k).to_numpy()
        m, ok = new["datetime"].to_numpy(float)[i] - zero, good[i]
        g = np.arange(R[k][0], R[k][-1], 10.)
        j = np.searchsorted(m, g, "right") - 1
        loud[k] = g[~((j >= 0) & ok[np.maximum(j, 0)] & (g - m[np.maximum(j, 0)] < 60))]
    return R, loud


def main():
    R, loud = load(Path(sys.argv[1]))
    a1.bad_times = lambda R, pairs: {k: np.unique(np.r_[v, loud.get(k, [])]) for k, v in PLAIN(R, pairs).items()}
    if "--calibrate" in sys.argv:
        a1.calibrate(a1, R, PAIRS)
    elif "--score" in sys.argv:
        a1.score(a1, R, PAIRS)
    elif "--checks" in sys.argv:
        ws = np.r_[0., a1.c.WRONG]

        def show(name, test, pairs=PAIRS):
            rows, _, dates, S, D = a1.evaluate(R, pairs, test, ws)
            q = S["N"][:, 0] >= 20
            if not q.any():
                return print(f"   {name:46s} no date with 20 events")
            (t, p), (c, pc) = a1.p_at(D["near"], q, 0), a1.p_at(D["contrast"], q, 0)
            print(f"   {name:46s} {S['N'][q, 0].sum():5.0f} events on {q.sum()} dates  {t:+.4f} p {p:.4f}   less the later window {c:+.4f} p {pc:.4f}", flush=True)

        def window(low, high):
            def state(ear, t, J0, J1, *rest):
                s, bs, ss = a1.state(ear, t, J0, J1), ear["bs"], a1.ss
                s["y"] = ss(bs, t + high, "right") > ss(bs, t + low, "right")
                s["yf"] = ss(bs, t + 60 + high, "right") > ss(bs, t + 60 + low, "right")
                return a1.finish(ear, s)
            test = types.SimpleNamespace(**{k: getattr(a1, k) for k in dir(a1) if not k.startswith("__")})
            test.state = state
            test.listener = lambda r, bad: a1.expect(a1.base(r, bad), state, 4)
            return test
        show("3 to 15 s", window(3, 15))
        show("3 to 60 s", window(3, 60))
        for a, b, o in PAIRS:
            show(f"only {a[2:]} and {b[2:]}", a1, [(a, b, o)])
        for step in (-10, 10):
            show(f"clock of the second tag {step:+d} s", a1, [(a, b, o + step) for a, b, o in PAIRS])
        a1.bad_times = PLAIN
        show("sonar minutes left in", a1)
        for a, b, o in PAIRS:                                # one buzz on two lists
            x, y = a1.buzzes(R[a])[0], a1.buzzes(R[b])[0] + o
            n = [int((np.abs(x[:, None] - y - w) <= 3).any(1).sum()) for w in ws]
            print(f"   {a[2:]} and {b[2:]}: {n[0]} buzz starts within 3 s of one on the other tag, {np.mean(n[1:]):.1f} at wrong clocks")


if __name__ == "__main__":
    main()
