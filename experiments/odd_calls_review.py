"""Questions of the reviews of T-2113, after the score. Uses the program of odd_calls.py.

python3 -I experiments/odd_calls_review.py pacific|dominica|caribbean|mediterranean TABLE [--jobs N]

Mean over 20 splits of the dates with 20 slip worlds each: all kept calls, without places that have one date in
the table, without usual calls at another speed, without both, each with a 95% interval from resampled dates.
Another speed: a usual call of the same clan, place and day has the same number of clicks, and after each call is
divided by its mean gap no gap differs by more than .15.
"""
import argparse
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from odd_calls import SHA, Calls, np

DEALS, WORLDS = 20, 20
CUTS = ("all kept calls", "without places with one date", "without other speeds", "without both", "years from 2018 without both")


def speeds(c, odd, t):
    out = np.zeros(len(t[0]), bool)
    for k, (n, q) in enumerate(c.where):
        b = c.by[n]
        y = b["g"][(b["cell"] == t[0][k]) & ~b["odd"]]
        if len(y):
            g = odd[n][0][q]
            out[k] = (np.abs(g / g.mean() - y / y.mean(1, keepdims=True)).max(1) <= .15).any()
    return out


def deal(args):
    path, name, d = args
    c = Calls(path, name, .15, d)
    dates = sorted({x[2] for x in c.cells})
    day = np.array([dates.index(x[2]) for x in c.cells])
    place = {p: len({x[2] for x in c.cells if x[1] == p}) for p in {x[1] for x in c.cells}}
    single = np.array([place[x[1]] == 1 for x in c.cells])
    late = np.array([x[2] >= "2018" for x in c.cells])
    out = np.zeros((2, len(CUTS), 2, len(dates)))                # real or slips, cut, calls or twins, date
    for k in range(WORLDS + 1):
        odd = c.real() if k == 0 else c.slips(np.random.default_rng(9000 + 100 * d + k))
        t = c.twins(odd, True)
        one, fast = single[t[0]], speeds(c, odd, t)
        for m, keep in enumerate((one | True, ~one, ~fast, ~one & ~fast, ~one & ~fast & late[t[0]])):
            i, j = t[2:]
            ok = keep[i] & keep[j]
            h = c.has((t[0], t[1], i[ok], j[ok]))
            for q, x in enumerate((keep, keep & h)):
                out[min(k, 1), m, q] += np.bincount(day[t[0][x]], minlength=len(dates)) / (1 if k == 0 else WORLDS)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("name", choices=SHA)
    p.add_argument("table")
    p.add_argument("--jobs", type=int, default=8)
    a = p.parse_args()
    with ProcessPoolExecutor(a.jobs) as pool:
        x = np.array(list(pool.map(deal, [(a.table, a.name, d) for d in range(DEALS)])))     # split, real or slips, cut, calls or twins, date
    rng, days = np.random.default_rng(7), x.shape[-1]
    draws = rng.multinomial(days, np.full(days, 1 / days), 2000)
    for m, what in enumerate(CUTS):
        y = x[:, :, m]
        if y[:, 0, 0].sum(1).min() == 0:
            continue
        share = y[:, :, 1].sum(2) / y[:, :, 0].sum(2)
        b = np.einsum("srqd,wd->wsrq", y, draws)
        e = b[..., 1] / np.maximum(b[..., 0], 1e-9)
        e = (e[..., 0] - e[..., 1]).mean(1)
        print(f"{a.name}, {what}: {y[:, 0, 0].sum(1).mean():.0f} calls, with a twin {share[:, 0].mean():.3f}, slips {share[:, 1].mean():.3f}, "
              f"excess {(share[:, 0] - share[:, 1]).mean():+.3f}, dates resampled {np.quantile(e, .025):+.3f} to {np.quantile(e, .975):+.3f}, "
              f"above 0 in {(share[:, 0] > share[:, 1]).sum()} of {DEALS} splits")


if __name__ == "__main__":
    main()
