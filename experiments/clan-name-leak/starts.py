"""How much does the planned result hang on the random start of k-means? Chosen after the review of the score.

Usage: python3 -I experiments/clan-name-leak/starts.py pacific_coda_data.csv seeds        run.py unchanged, seeds 1 to 40
       python3 -I experiments/clan-name-leak/starts.py pacific_coda_data.csv settled      best of 60 starts, each run until nothing moves
       python3 -I experiments/clan-name-leak/starts.py pacific_coda_data.csv worlds [n]   the rule on made-up whales with the best of 20 such starts
       python3 -I experiments/clan-name-leak/starts.py pacific_coda_data.csv distinct [n] no accent, names from rhythm and speed, clans with more and more distinct rhythms
Needs NumPy.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("run", pathlib.Path(__file__).with_name("run.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
planned = m.kmeans


def settled(starts):
    """run.py's k-means, but every start runs until no call changes its kind (at most 500 steps)."""
    def f(z, w, k, rng, tries=None):
        if tries:                       # the made-up catalogue names its days as before
            return planned(z, w, k, rng, tries=tries)
        best, zz = (np.inf, None), (z ** 2).sum(1)[:, None]
        for _ in range(starts):
            c, old = z[rng.choice(len(z), k, replace=False, p=w / w.sum())], None
            for _ in range(500):
                d = zz - 2 * z @ c.T + (c ** 2).sum(1)
                lab = d.argmin(1)
                if old is not None and (lab == old).all():
                    break
                old, one = lab, np.eye(k)[lab] * w[:, None]
                size = one.sum(0)
                c = np.where(size[:, None] > 0, one.T @ z / np.maximum(size, 1e-12)[:, None], c)
            cost = w @ d[np.arange(len(z)), lab]
            if cost < best[0]:
                best = cost, lab
        return best[1]
    return f


def many(real, seeds, k):
    out = [m.everything(real["day"], real["n"], real["x"], real["name"], real["year"], 7, np.random.default_rng(s), k=k)[0] for s in seeds]
    q = np.array([o["given rhythm", "names from rhythm"][:2] for o in out])
    r0 = np.median([o["given rhythm", "published names"][0] for o in out])
    says = [m.verdict(o) for o in out]
    print(f"  kinds {k:2d}, {len(out)} seeds | published r {r0:+.2f} | from rhythm r median {np.median(q[:, 0]):+.2f}, range {q[:, 0].min():+.2f} to {q[:, 0].max():+.2f}"
          f" | r at least .41 in {np.mean(q[:, 0] >= .405):.0%} | p<.05 in {np.mean(q[:, 1] < .05):.0%}, median p {np.median(q[:, 1]):.3f} | agree {np.median([o['agree'] for o in out]):.2f} | "
          + ", ".join(f"{v} {says.count(v)}" for v in ("stands", "undecided", "falls")), flush=True)


def main():
    real, what = m.read(sys.argv[1]), sys.argv[2]
    if what == "seeds":
        print("run.py as planned (best of 4 starts, 30 steps), other seeds")
        for k in (5, 8):
            many(real, range(1, 41), k)
    if what == "settled":
        print("k-means settled, best of 60 starts")
        m.kmeans = settled(60)
        for k in (3, 5, 8, 12):
            many(real, range(1, 13), k)
    if what == "worlds":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 60
        print(f"the rule on made-up whales, k-means settled, best of 20 starts, {n} trials each")
        m.kmeans = settled(20)
        for i in (0, 3, 5, 7, 8, 9):
            rng = np.random.default_rng(500 + i)
            out = []
            for _ in range(n):
                x, name = m.world(real, rng, **m.WORLDS[i][1])
                out.append(m.everything(real["day"], real["n"], x, name, real["year"], 7, rng, 10, 300)[0])
            a, b = (np.array([o["given rhythm", w][:2] for o in out]) for w in ("published names", "names from rhythm"))
            says = [m.verdict(o) for o in out]
            print(f"  {m.WORLDS[i][0]:63} | published r {np.median(a[:, 0]):+.2f} | from rhythm r {np.median(b[:, 0]):+.2f}, p<.05 in {np.mean(b[:, 1] < .05):.2f}"
                  f" | a third of the link or less kept {np.mean(b[:, 0] <= a[:, 0] / 3):.2f} | agree {np.mean([o['agree'] for o in out]):.2f} | "
                  + ", ".join(f"{v} {says.count(v) / n:.2f}" for v in ("stands", "undecided", "falls")), flush=True)
    if what == "distinct":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
        print(f"no accent; days differ by 15%, tie .6, days named by kinds of call sorted by rhythm and speed; k-means as planned, {n} trials each")
        old = "rng.normal(0, 1.5 if clans else 0, (ng, L, k))"
        text = pathlib.Path(__file__).with_name("run.py").read_text()
        assert text.count(old) == 1
        for spread in (1.5, 3, 5, 8):
            w = {"__name__": "wider"}
            exec(text.replace(old, old.replace("1.5", str(spread))), w)
            rng, out = np.random.default_rng(700), []
            for _ in range(n):
                x, name = w["world"](real, rng, clans=True, accent=0, own=.05, day_sd=.15, tie=.6, cut="types")
                out.append(m.everything(real["day"], real["n"], x, name, real["year"], 7, rng, 10, 300)[0])
            get = lambda key: np.array([o[key][0] for o in out])
            old_r, agree = get("as T-1709"), np.array([o["agree"] for o in out])
            print(f"  spread of rhythm taste {spread:3}: T-1709 as it was r {np.median(old_r):+.2f} | published r {np.median(get(('given rhythm', 'published names'))):+.2f}"
                  f" | from rhythm r {np.median(get(('given rhythm', 'names from rhythm'))):+.2f} | agree {np.median(agree):.2f}"
                  f" | T-1709 r at least .65 and agree at least .70 in {np.mean((old_r >= .65) & (agree >= .7)):.2f}", flush=True)


if __name__ == "__main__":
    main()
