"""Figure of the result page. Usage: figure.py S06_DIR OUT.png  (also Matplotlib)"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = sys.argv.pop(2)
spec = importlib.util.spec_from_file_location("course", pathlib.Path(__file__).with_name("course.py"))
c = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(c)
at, ink, soft = c.at, "#1f2328", "#59636e"


def rel(m):
    base = np.nanmean(np.log(m[:, (at >= -150) & (at <= -60)]), 1, keepdims=True)
    return 100 * (np.log(m) - base)


y = rel(np.array([c.line(r, r[6]) for r in c.turn]))
z = rel(np.array([c.line(r, r[4] + 340) for r in c.stay]))
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=160)
for v in y:
    ax.plot(at / 60, v, color="#2a78d6", lw=.7, alpha=.28)
k = lambda m: np.where(np.isfinite(m).sum(0) >= 5, np.nanmean(m, 0), np.nan)
ax.plot(at / 60, k(z), color=soft, lw=2)
ax.plot(at / 60, k(y), color="#2a78d6", lw=2.6)
ax.axvspan(-.3, .3, color="#eda100", alpha=.25, lw=0)
ax.axhline(0, color="#d1d9e0", lw=1, zorder=0)
ax.set(xlim=(-4, 8), ylim=(-22, 36), xlabel="Minutes from the turn", ylabel="Change of the beat, %")
ax.text(.45, 35, "the whale turns\nfrom head down to head up", color=ink, fontsize=9, va="top")
ax.text(8.05, k(y)[at == 420][0], " 12 turns of\n two whales", color="#1c5cab", fontsize=9, va="center")
ax.text(8.05, k(z)[at == 420][0], " 10 rests of three\n whales, no turn", color=soft, fontsize=9, va="center")
for e in ("top", "right"):
    ax.spines[e].set_visible(False)
ax.tick_params(colors=soft)
ax.set_title("The beat of a sleeping sperm whale is faster after it turns head up", loc="left", color=ink, fontsize=12, fontweight="bold")
fig.subplots_adjust(right=.82, left=.09, bottom=.13, top=.91)
fig.savefig(out)
