"""Checks chosen after the score of plan.md. Usage: python3 -I experiments/clan-name-leak/after.py pacific_coda_data.csv [real | worlds | finer]"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("run", pathlib.Path(__file__).with_name("run.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


def line(label, t):
    r, p, reach, same, ng = t
    print(f"  {label:58} r {r:+.2f}  band {r - reach:+.2f} to {r + reach:+.2f}  p {p:.4f}  same length {same:+.2f}  groups {ng}", flush=True)


def by_speed(given, truth, part, rng):
    """Give a random part of the days the name of the clan whose speed is nearest, and repeat, so that speed makes these names."""
    name, pick = truth.copy(), rng.random(len(truth)) < part
    v = given - np.nanmean(given, 0)
    for _ in range(10):
        c = np.array([np.nansum(v[name == g], 0) / np.maximum(np.isfinite(v[name == g]).sum(0), 1) for g in range(7)])
        q = (v[:, None] - c[None]) ** 2
        d = np.where(np.isfinite(q).any(2), np.nansum(q, 2) / np.maximum(np.isfinite(q).sum(2), 1), np.inf)
        has = np.isfinite(given).any(1)
        name = np.where(pick & has, d.argmin(1), name)
    return name


def real_checks(real):
    name, year, nd = real["name"], real["year"], len(real["name"])
    print("days without any number of clicks with three calls, never scored:", end=" ")
    use, plain, given = m.features(real["day"], real["n"], real["x"], nd, np.random.default_rng(1))
    print(np.sum(~np.isfinite(given).any(1)))
    v = given - np.nanmean(given, 0)
    t = np.array([np.nanmean(q) if np.isfinite(q).any() else np.nan for q in v])
    res = np.concatenate([t[name == g] - np.nanmean(t[name == g]) for g in range(7)])
    print(f"spread of a day's speed given rhythm, inside published clans {np.nanstd(res):.3f}; published clan means "
          + " ".join(f"{c} {np.nanmean(t[name == g]):+.2f}" for g, c in enumerate(real['clans'])))
    new, _ = m.rename(use, name, year, 7)
    print("clan means under names from rhythm " + " ".join(f"{c} {np.nanmean(t[new == g]):+.2f}" for g, c in enumerate(real['clans'])))
    print("published names, one clan left out")
    for g, c in enumerate(real["clans"]):
        s = name != g
        line("published, without " + c, m.test(given[s], name[s], year[s], np.random.default_rng(2)))
    print("names from rhythm, one clan left out of the table before naming")
    for g, c in enumerate(real["clans"]):
        s = name != g
        nn, _ = m.rename(use[s], name[s], year[s], 7)
        line("from rhythm, without " + c, m.test(given[s], nn, year[s], np.random.default_rng(2)))
    print("other numbers of kinds and other starts of k-means")
    for k in (3, 5, 8, 12):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            u, _, g = m.features(real["day"], real["n"], real["x"], nd, rng, k)
            nn, _ = m.rename(u, name, year, 7)
            agree = np.mean([np.mean(nn[name == q] == q) for q in range(7)])
            a, b = m.test(g, name, year, rng), m.test(g, nn, year, rng)
            print(f"  kinds {k:2} start {seed}: agree {agree:.2f}  published r {a[0]:+.2f}  from rhythm r {b[0]:+.2f} p {b[1]:.4f}  share kept {b[0] / a[0]:.2f}", flush=True)
    print("tie of rhythm and speed inside published names, against days of one clan given each other's speed, 500 draws")
    rng = np.random.default_rng(4)
    for label, s in (("all", np.ones(nd, bool)), ("without SH", name != real["clans"].index("SH")), ("SH alone", name == real["clans"].index("SH"))):
        obs = m.tie(given[s], name[s], use[s], year[s])
        null = []
        for _ in range(500):
            o = np.arange(s.sum())
            for g in np.unique(name[s]):
                q = np.where(name[s] == g)[0]
                o[q] = rng.permutation(q)
            null.append(m.tie(given[s][o], name[s], use[s], year[s][:]))
        print(f"  {label:11} {obs:+.2f}  shuffled {np.mean(null):+.2f} (95% up to {np.quantile(null, .95):+.2f})  p {np.mean(np.array(null) >= obs):.3f}", flush=True)


def finer(real, trials=60):
    print("would the finer sorting (8 kinds) let the artefact through? No accent in any row")
    base = dict(accent=0, day_sd=.2)
    rows = [(f"no clans, tie {t}, days grouped by kind of call", dict(base, clans=False, own=0, tie=t, cut="types"), 0) for t in (0, .3, .6)]
    rows += [(f"clans in rhythm, tie {t}, 20% of days named by speed", dict(base, clans=True, own=.05, tie=t, cut="truth"), .2) for t in (0, .3, .6)]
    for i, (label, kw, part) in enumerate(rows):
        rng, out = np.random.default_rng(300 + i), []
        for _ in range(trials):
            x, nm = m.world(real, rng, **kw)
            if part:
                _, _, given = m.features(real["day"], real["n"], x, len(nm), rng)
                nm = by_speed(given, nm, part, rng)
            o = m.everything(real["day"], real["n"], x, nm, real["year"], 7, rng, 10, 300, k=8)[0]
            out.append((o["given rhythm", "published names"][0], o["given rhythm", "names from rhythm"][0], o["agree"], o["given rhythm", "names from rhythm"][1] < .05, m.verdict(o) == "stands", o["given rhythm", "tie"]))
        q = np.array(out)
        print(f"  {label:52}: published r {np.median(q[:, 0]):+.2f} (up to {np.quantile(q[:, 0], .95):+.2f}); from rhythm r {np.median(q[:, 1]):+.2f} (up to {np.quantile(q[:, 1], .95):+.2f}), p<.05 {q[:, 3].mean():.2f}; stands {q[:, 4].mean():.2f}; agree {q[:, 2].mean():.2f}; tie {np.median(q[:, 5]):+.2f}", flush=True)


def worlds(real, trials=60):
    print("made-up clans with own rhythms and NO accent; a part of the days is named by speed, the rest truly")
    for sd in (.15, .25):
        for part in (.1, .2, .3, .5):
            rng, out = np.random.default_rng(int(1000 * sd + 100 * part)), []
            for _ in range(trials):
                x, truth = m.world(real, rng, clans=True, accent=0, own=.05, day_sd=sd, tie=0, cut="truth")
                _, _, given = m.features(real["day"], real["n"], x, len(truth), rng)
                nm = by_speed(given, truth, part, rng)
                o = m.everything(real["day"], real["n"], x, nm, real["year"], 7, rng, 10, 300)[0]
                out.append((o["given rhythm", "published names"][0], o["given rhythm", "names from rhythm"][0], o["agree"], o["given rhythm", "names from rhythm"][1] < .05))
            q = np.array(out)
            print(f"  days differ {sd:.2f}, named by speed {part:.0%}: published r {np.median(q[:, 0]):+.2f} (up to {np.quantile(q[:, 0], .95):+.2f}), reaches +.73 in {np.mean(q[:, 0] >= .73):.2f}; from rhythm r {np.median(q[:, 1]):+.2f}, p<.05 {q[:, 3].mean():.2f}; agree {q[:, 2].mean():.2f}", flush=True)
    print("made-up clans with an accent, true names: how often is so little left as in the real table (r from rhythm <= .56 of published)?")
    for acc in (.10, .15, .20, .30):
        rng, out = np.random.default_rng(int(1000 * acc)), []
        for _ in range(trials):
            x, nm = m.world(real, rng, clans=True, accent=acc, own=.05, day_sd=.15, tie=0, cut="truth")
            o = m.everything(real["day"], real["n"], x, nm, real["year"], 7, rng, 10, 300)[0]
            out.append((o["given rhythm", "published names"][0], o["given rhythm", "names from rhythm"][0]))
        q = np.array(out)
        print(f"  accent {acc:.0%}: published r {np.median(q[:, 0]):+.2f}, share kept {np.median(q[:, 1] / q[:, 0]):.2f}, kept <= .56 in {np.mean(q[:, 1] <= .56 * q[:, 0]):.2f}", flush=True)


if __name__ == "__main__":
    table = m.read(sys.argv[1])
    for word, part in (("real", real_checks), ("worlds", worlds), ("finer", finer)):
        if word in sys.argv or len(sys.argv) == 2:
            part(table)
