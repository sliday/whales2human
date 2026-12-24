"""After review: the names in m are the Southern Residents. Do the two populations roll by different sides? Usage: population.py DIR"""
import contextlib
import importlib.util
import io
import itertools
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("attack", pathlib.Path(__file__).with_name("attack.py"))
a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(a)
rng = np.random.default_rng(12)
# from foraging_data.csv of the same archive: deployment, sex, number of the instrument
SEX = dict(x.split() for x in "09_234a M,09_235a F,09_237c F,09_237d M,09_239a M,09_240a M,09_244a M,09_245b M,09_247a F,10_256a F,10_261a M,10_261m F,10_264m F,10_265a F,10_265m M,11_224a F,11_224b M,11_244a M,11_244b M,11_245a M,11_246a F,11_248a M,11_248b M,14_263m M,14_264m F".split(","))
south = lambda t: t.endswith("m")


def test(x, s):
    """difference of the mean shares and its exact chance over all ways to name the same number of tags southern"""
    x, s = np.array(x), np.array(s)
    d = x[s].mean() - x[~s].mean()
    null = [x[list(c)].mean() - np.delete(x, c).mean() for c in itertools.combinations(range(len(x)), int(s.sum()))]
    return 100 * d, np.mean(np.abs(null) >= abs(d) - 1e-12), len(null)


for word, kw, least in (("beyond 135 degrees", {}, 5), ("beyond 90 degrees", {"high": 90}, 5), ("full turns", {"full": True}, 3)):
    d = {t: a.sides(t, **kw) for t in a.T}
    d = {t: e for t, e in d.items() if len(e) >= least}
    f = {t: (e[:, 1] > 0).mean() for t, e in d.items()}
    for name, pick in (("all", lambda t: True), ("without 10_264m", lambda t: t != "10_264m"), ("2010 only", lambda t: t.startswith("10")), ("males", lambda t: SEX[t] == "M"), ("females", lambda t: SEX[t] == "F")):
        k = [t for t in f if pick(t)]
        s = [south(t) for t in k]
        if not 0 < sum(s) < len(s):
            continue
        diff, p, n = test([f[t] for t in k], s)
        m = lambda q: f"{100 * np.mean([f[t] for t in k if south(t) == q]):.0f}% ({sum(south(t) == q for t in k)} tags, {sum(len(d[t]) for t in k if south(t) == q)})"
        print(f"{word}, {name}: by the left, southern {m(True)}, northern {m(False)}, difference {diff:+.0f} points, exact two-sided p {p:.4f} of {n}")
    # rolls of the two populations at the same depth: does depth, length or time in the record make the side?
r = {}
for t in a.T:
    e, (roll, pitch, z) = a.sides(t, high=90), a.T[t]
    r[t] = np.median(z[z > 5]), np.mean(z > 5), len(e) / (len(z) / 5 / 3600)
for q in (True, False):
    v = np.array([r[t] for t in r if south(t) == q])
    print(("southern" if q else "northern"), f"median depth below 5 m {np.median(v[:, 0]):.0f} m, share of time below 5 m {np.median(v[:, 1]):.2f}, rolls beyond 90 degrees an hour {np.median(v[:, 2]):.1f}")
