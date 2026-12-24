#!/usr/bin/env python3
"""Every call that votes, one small picture each: echo delay against time with the line the program found.
Run it after the count. The pictures need the sound that scan.py saves (KEEP).

    python3 lines.py DIRECTORY_WITH_TABLES DIRECTORY_WITH_SAVED_SOUND OUT.png
    python3 lines.py second DIRECTORY_WITH_TABLES DIRECTORY_WITH_SAVED_SOUND OUT.png     the second test: every clear caller seen to move
"""
import csv, datetime, os, sys, warnings
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import scan as m
import score as count
import surface as two
import surface_score as second
from cards import echo, load

INK, GREY, HAIR, BLUE, ORANGE = "#191919", "#666666", "#e3e3e3", "#257de0", "#f47230"
PLACE = dict(laddsm="Ladd", crosssm="Cross", phr="Pearl & H.", palmyra="Palmyra", hawaii="Hawaii", kauai="Kauai", saipan="Saipan", tinian="Tinian", pagan="Pagan", wake="Wake")
ACROSS, HALF = 8, 90                                                     # pictures in a row, ms shown either side


def main(tables, sound, out):
    S = [r for r in csv.DictReader(open(os.path.join(tables, "calls.csv"))) if count.readable(r) and int(r["near"]) >= count.BOUT]; F = count.firsts(count.encounters(S))
    G = [(k, sorted(F[k], key=lambda r: -float(r["after_v"]))) for k in (True, False) if F[k]]; rows = [-(-len(v) // ACROSS) for _, v in G]
    plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 8, "text.color": INK, "axes.edgecolor": HAIR, "xtick.color": GREY, "ytick.color": GREY})
    high = [1.28 * n + .42 for n in rows]; fig = plt.figure(figsize=(11, sum(high) + .35)); top = sum(high) + .35
    for (kind, V), n, h in zip(G, rows, high):
        name = "Fast start: first five clicks in under 0.5 s" if kind else "Slower start"; fig.text(.012, (top - .2) / fig.get_figheight(), f"{name}, {len(V)} encounters. Steepest way down first", fontsize=10, weight="bold", va="center")
        for i, r in enumerate(V):
            x, y = i % ACROSS, i // ACROSS; q = fig.add_axes([.012 + x * .1235, (top - .42 - 1.28 * (y + 1) + .2) / fig.get_figheight(), .115, .98 / fig.get_figheight()]); echo(r, sound, q)
            for a in list(q.lines): a.remove()
            d, v, a, b = float(r["after_delay_ms"]), float(r["after_v"]), float(r["after_from_s"]), float(r["after_to_s"]); c = ORANGE if kind else BLUE
            place, day = r["recorder"].split("_")[0], datetime.datetime.fromtimestamp(float(r["utc"]), datetime.timezone.utc).strftime("%d %b %y"); q.set_ylim(q.get_ylim()[0], max(18, d - HALF))
            q.axvline(0, color=GREY, lw=.7); q.grid(False); q.set_xticks([]); q.set_yticks([]); t = np.array([0, 60]); q.plot(t, d + v * t, color=c, lw=1.4, alpha=.9)
            q.text(.03, .04, f"{v:+.1f}", transform=q.transAxes, color=INK, fontsize=8, bbox=dict(fc="white", ec="none", pad=.8, alpha=.8)); q.set_title(f"{PLACE.get(place, place)} {day}  {d:.0f} ms", fontsize=6.5, color=GREY, pad=2, loc="left")
        top -= h
    fig.text(.012, .12 / fig.get_figheight(), "Each picture: 60 s before to 62 s after the call (grey line), echo delay ±90 ms around the caller's own, deeper is lower. Number: change of delay in ms per s, +0.3 or more is going down.", fontsize=8, color=GREY, va="center")
    fig.savefig(out, dpi=110, facecolor="white"); print({"fast" if k else "slower": len(v) for k, v in G})


def moving(r, sound, q, colour):
    """Level by delay (1 ms) in every 2 s of the minute after the call, less all that stands still, and the line found."""
    x, c0 = load(r, sound); t, s, e, noise, near = two.ears(m.sosfilt(m.BAND, x).astype("f4")); k = np.flatnonzero(near & (t - c0 >= 0) & (t - c0 <= m.WINDOW[1] + 1))
    R = two.contrast(two.levels(e, noise, t[k], s[k], t, s)); n = np.isfinite(R).sum(0); R -= np.maximum(np.nan_to_num(np.nanmedian(np.where(n >= 5, R, 0), 0)), 0); w = ((t[k] - c0) // 2).astype(int)
    G = np.array([np.nanmean(R[w == i], 0) if (w == i).any() else np.full(R.shape[1], np.nan) for i in range(31)]); down = second.way(r) > 0; v, d = (float(r[("down" if down else "up") + a]) for a in ("_v", "_ms"))
    q.imshow(G.T, origin="lower", aspect="auto", extent=[0, 62, 0, R.shape[1]], cmap="Greys", vmin=0, vmax=6, interpolation="nearest"); u = np.array([m.WINDOW[0], m.WINDOW[1]]); lo, hi = sorted((d, d + v * 60)); lo = max(0, (lo + hi) / 2 - 60)
    q.plot(u, d + v * u, color=colour, lw=1.3, alpha=.8); q.set_xlim(0, 62); q.set_ylim(lo + 120, lo); q.set_xticks([]); q.set_yticks([]); q.text(.03, .04, f"{v:+.1f}", transform=q.transAxes, color=INK, fontsize=8, bbox=dict(fc="white", ec="none", pad=.8, alpha=.8)); return d


def both(tables, sound, out):
    V = second.votes(second.encounters(tables)[0]); looks = second.looked(tables); G = [(k, sorted((r for r in V[k] if second.way(r) and looks.get((r["file"], r["at_s"])) == "call"), key=lambda r: (-second.way(r), -float(r["down_z"] if second.way(r) > 0 else r["up_z"])))) for k in (True, False)]
    plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 8, "text.color": INK, "axes.edgecolor": HAIR}); rows = [-(-len(v) // ACROSS) for _, v in G]; high = [1.28 * n + .42 for n in rows]; top = sum(high) + .35; fig = plt.figure(figsize=(11, top)); full = top
    for (kind, V), h in zip(G, high):
        fig.text(.012, (top - .2) / full, f"{'Fast' if kind else 'Slower'} start: seen going down {sum(second.way(r) > 0 for r in V)}, then coming up {sum(second.way(r) < 0 for r in V)}. Clearest line first", fontsize=10, weight="bold", va="center")
        for i, r in enumerate(V):
            q = fig.add_axes([.012 + i % ACROSS * .1235, (top - .42 - 1.28 * (i // ACROSS + 1) + .2) / full, .115, .98 / full]); d = moving(r, sound, q, ORANGE if kind else BLUE); place = r["recorder"].split("_")[0]
            q.set_title(f"{PLACE.get(place, place)} {datetime.datetime.fromtimestamp(float(r['utc']), datetime.timezone.utc).strftime('%d %b %y')}  {d:.0f} ms", fontsize=6.5, color=GREY, pad=2, loc="left")
        top -= h
    fig.text(.012, .12 / full, "Each picture: the minute after the call, 120 ms of echo delay, deeper is lower. What stands still is taken away. Number: change of delay in ms per s.", fontsize=8, color=GREY, va="center"); fig.savefig(out, dpi=110, facecolor="white"); print({"fast" if k else "slower": len(v) for k, v in G})


if __name__ == "__main__":
    warnings.filterwarnings("ignore"); both(*sys.argv[2:5]) if sys.argv[1] == "second" else main(*sys.argv[1:4])
