"""Does T-429's smooth score see a dodge made only at near-collisions? Wrong clocks and planted dodges, no true clock.

python3 -I versus.py clall.txt [tries]
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402

LAGS = np.arange(-2., 5)


def main(path, tries=20):
    source, trains = S.load(path)
    trains = {k: trains[k] for p in source for k in p}
    study = S.Study(source, trains, S.doubtful(source, trains))
    ear = {k: (S.nc.listener(t), S.nc.partner(t)) for k, t in trains.items()}
    keep = {k: ~S.nc.beside(h[0], study.bad[k]) for k, (h, _) in ear.items()}
    sent = {k: (a, g, ok & ~S.nc.beside(a, study.bad[k])) for k, (_, (a, g, ok)) in ear.items()}
    v = np.array([[S.nc.timing((ear[b][0][0][keep[b]], ear[b][0][1][keep[b]]), sent[a], o + s, LAGS) for s in S.FAR]
                  for b, a, o in study.pairs])
    mu, sd = v.mean(1)[:, None], v.std(1)[:, None]
    top = np.quantile(study.pool((v - mu) / sd), .99)
    print(f"T-429's score, 99th percentile of wrong clocks {top:.2f} (its own limit)")
    for size, half in (.03, .015), (.05, .015), (.08, .04):
        got = []
        for r in range(tries):
            rng, z = np.random.default_rng([31, r]), []
            for b, a, o in study.pairs:
                s = rng.choice([-1, 1]) * rng.uniform(130, 1100)
                t, _ = S.plant(trains[b], study.sent[a], o + s, rng, size=size, half=half)
                at, change = S.nc.listener(t)
                ok = ~S.nc.beside(at, study.bad[b])
                z.append(S.nc.timing((at[ok], change[ok]), sent[a], o + s, LAGS))
            got.append(study.pool((np.array(z)[:, None] - mu) / sd)[0])
        print(f"dodge {size * 1e3:.0f} ms within {half * 1e3:.0f} ms: above that limit in {sum(g >= top for g in got)} of {tries}, "
              f"mean {np.mean(got):+.2f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], *(int(x) for x in sys.argv[2:]))
