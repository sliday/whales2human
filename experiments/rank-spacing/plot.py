"""Summary figure for T-1954 (experiments/rank-spacing/spacing.png), from the corrected distances.

    python3 -I experiments/rank-spacing/plot.py experiments/adeon/corrected     (the tables of #2272)

Panels A and B: the frozen scorer on the corrected tables, read by range_fix.py. The planted pushes of panel C are the 200 tries printed in
range-fix-output.txt. The first figure showed the wrong distances. It was replaced on 24 December 2026 and stays in the history of this file.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import range_fix
import score

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def load_eval(folder: Path) -> dict:
    """The frozen scorer on the corrected tables, as in the last block of range_fix.py."""
    for name, pin in range_fix.PIN.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == pin, f"{name}: another version"
    a, b, both = range_fix.seasons(range_fix.once, folder)
    ev = {k: score.evaluate_cohort(*score.extract_forecasts(*x), k) for k, x in (("pooled", both), ("adeon4", a), ("adeon2", b))}
    text = (HERE / "range-fix-output.txt").read_text(encoding="utf-8").split("--power, corrected table")[1]
    ev["planted"] = [(k, float(p), float(s), int(f)) for k, p, s, f in re.findall(r"(reactive|persistent) +(\S+) m/s: shows as (\S+), found in (\d+)%", text)]
    assert len(ev["planted"]) == 6
    return ev


def make_figure(ev: dict, out_path: Path) -> None:
    plt.rcParams.update(
        {
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )

    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4), constrained_layout=True)

    c_pool = "#1b3b6f"
    c_a4 = "#008080"
    c_a2 = "#d97706"
    c_null = "#6b7280"
    c_inj_r = "#b91c1c"
    c_inj_p = "#7c3aed"

    # ---------------- Panel A: Distance bins ----------------
    ax = axes[0]
    bins = ["<600m", "600-900m", "900-1500m", "1500-2200m"]
    bin_labels = ["<600", "600–900", "900–1500", "1500–2200"]
    xs = np.arange(len(bins), dtype=float)

    ax.axhspan(-0.15, 0.15, color="#e5e7eb", alpha=0.55, zorder=0, label="Frozen ±0.15 m/s bound")
    ax.axhline(0.0, color="#374151", lw=1.0, ls="--", zorder=1)
    ax.axvline(1.5, color="#9ca3af", lw=1.0, ls=":", zorder=1)

    for key, label, col, marker, dx, ms in [
        ("adeon4", "ADEON4 (2019–20)", c_a4, "s", -0.18, 5.2),
        ("adeon2", "ADEON2 (2017–18)", c_a2, "^", +0.18, 5.8),
        ("pooled", f"Pooled ({ev['pooled']['n_days']} days)", c_pool, "o", 0.0, 6.8),
    ]:
        ests, lo_err, hi_err = [], [], []
        for b in bins:
            st = ev[key]["distance_bins"][b]
            e = st["est"]
            lo, hi = st["ci95"]
            ests.append(e)
            lo_err.append(e - lo)
            hi_err.append(hi - e)
        lw = 1.9 if key == "pooled" else 1.1
        alpha = 1.0 if key == "pooled" else 0.85
        ax.errorbar(
            xs + dx,
            ests,
            yerr=[lo_err, hi_err],
            fmt=marker,
            color=col,
            ecolor=col,
            elinewidth=lw,
            capsize=3.0 if key == "pooled" else 2.0,
            markersize=ms,
            alpha=alpha,
            label=label,
            zorder=4 if key == "pooled" else 3,
        )

    ax.set_xticks(xs)
    ax.set_xticklabels(bin_labels)
    ax.set_xlabel("Nearest separated neighbour distance $d_0$ (m)")
    ax.set_ylabel("Lateral steering slope $s$ (m/s)\n(− away from neighbour, + toward)")
    ax.set_ylim(-0.78, 0.48)
    ax.text(0.5, 0.44, "Near (<900 m)", ha="center", va="top", fontsize=8.5, color="#374151")
    ax.text(2.5, 0.44, "Wide (900–2200 m)", ha="center", va="top", fontsize=8.5, color="#374151")
    sn = ev["pooled"]["s_near"]
    ax.text(
        0.02,
        0.03,
        f"Primary $s_{{near}}$ = {sn['est']:+.3f} m/s\n95% CI [{sn['ci95'][0]:+.3f}, {sn['ci95'][1]:+.3f}]\n$p_{{flip}}$ = {sn['p_flip']:.2f}",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d1d5db", alpha=0.94),
    )
    ax.set_title("A. Steering slope by neighbour distance")
    ax.legend(loc="lower right", frameon=True, fontsize=7.2, framealpha=0.94)

    # ---------------- Panel B: Per-station-day funnel plot ----------------
    ax = axes[1]
    per_day = ev["pooled"]["s_near"]["per_day"]
    ci_lo, ci_hi = sn["ci95"]
    ax.axvspan(ci_lo, ci_hi, color="#dbeafe", alpha=0.7, zorder=0, label="Pooled 95% CI")
    ax.axvline(sn["est"], color=c_pool, lw=1.6, zorder=1, label=f"Pooled ({sn['est']:+.3f} m/s)")
    ax.axvline(0.0, color="#374151", lw=1.0, ls="--", zorder=1)

    for season_tag, col, marker, lbl in [
        ("adeon4", c_a4, "s", "ADEON4 days"),
        ("adeon2", c_a2, "^", "ADEON2 days"),
    ]:
        days = {d["day"] for d in ev[season_tag]["s_near"]["per_day"]}
        pts = [d for d in per_day if d["day"] in days]
        ax.scatter(
            [p["slope"] for p in pts],
            [p["sum_w_x2"] for p in pts],
            c=col,
            marker=marker,
            s=42,
            edgecolors="white",
            linewidths=0.5,
            zorder=3,
            label=f"{lbl} ({len(pts)})",
        )

    # Annotate the 5 highest-weight station-days cleanly without overlapping legend or spine
    top_days = sorted(per_day, key=lambda d: -d["sum_w_x2"])[:5]
    offsets = {
        "ble20200615": (9, -3, "left"),
        "ble20200626": (-9, 3, "right"),
        "ble20200706": (-9, 6, "right"),
        "ble20180910": (9, -2, "left"),
        "ble20200503": (-9, -5, "right"),
    }
    for p in top_days:
        dx_t, dy_t, ha = offsets.get(p["day"], (6, 2, "left"))
        ax.annotate(
            f"{p['day']} (n={p['n']})",
            xy=(p["slope"], p["sum_w_x2"]),
            xytext=(dx_t, dy_t),
            textcoords="offset points",
            fontsize=7.3,
            color="#1f2937",
            ha=ha,
            va="center",
        )

    ax.set_xlim(-1.12, 1.42)
    ax.set_ylim(-3.0, 92.0)
    ax.set_xlabel("Station-day $s_{near}$ slope (m/s)")
    ax.set_ylabel("Day information weight $\\sum w_B \\alpha^2$")
    up = sum(d["slope"] > 0 for d in per_day)
    ax.set_title(f"B. Station-days ({up} pos / {len(per_day) - up} neg)")
    ax.legend(loc="upper right", frameon=True, fontsize=7.4, framealpha=0.94)

    # ---------------- Panel C: Planted-force sensitivity ----------------
    ax = axes[2]
    str_s = ev["pooled"]["stranger_near"]

    rows_c = [
        ("Observed $s_{near}$", sn["est"], sn["ci95"][0], sn["ci95"][1], c_pool, f"p = {sn['p_flip']:.2f}"),
        (
            "Different-day stranger",
            str_s["mean"],
            str_s["mean"] - 1.96 * str_s["sd"],
            str_s["mean"] + 1.96 * str_s["sd"],
            c_null,
            f"Δ={str_s['delta']:+.3f}",
        ),
    ]
    for kind, push, shows, found in ev["planted"]:
        lbl, col = ("Sudden", c_inj_r) if kind == "reactive" else ("Steady", c_inj_p)
        rows_c.append((f"{lbl} push {push:+.2f} m/s", shows, None, None, col, f"found in {found}%"))

    ys = np.arange(len(rows_c))[::-1]
    ax.axvspan(-0.15, 0.15, color="#e5e7eb", alpha=0.55, zorder=0)
    ax.axvline(0.0, color="#374151", lw=1.0, ls="--", zorder=1)
    ax.axhline(len(rows_c) - 2.5, color="#d1d5db", lw=0.9, ls="-", zorder=1)

    for y, (lbl, val, lo, hi, col, note) in zip(ys, rows_c):
        if lo is not None and hi is not None:
            ax.errorbar(
                val,
                y,
                xerr=[[val - lo], [hi - val]],
                fmt="o",
                color=col,
                ecolor=col,
                elinewidth=1.8,
                capsize=3.5,
                markersize=6.2,
                zorder=4,
            )
        else:
            ax.barh(y, val, height=0.48, color=col, alpha=0.78, zorder=3)
            ax.plot(val, y, "o", color=col, markersize=4.5, zorder=4)
        # Place annotation cleanly
        x_txt = 0.235 if val < 0 else -0.245
        ha_txt = "left" if val < 0 else "right"
        if lo is not None:
            ax.text(0.165, y, note, va="center", ha="left", fontsize=7.6, color="#1f2937")
        else:
            if val < 0:
                ax.text(0.012, y, note, va="center", ha="left", fontsize=7.5, color="#1f2937")
            else:
                ax.text(-0.012, y, note, va="center", ha="right", fontsize=7.5, color="#1f2937")

    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows_c], fontsize=8.4)
    ax.set_xlim(-0.27, 0.36)
    ax.set_xlabel("$s_{near}$ (m/s). Planted pushes: mean of 200 tries")
    ax.set_title("C. Observed, and planted pushes")

    fig.suptitle(
        f"T-1954 · Steering away from close neighbours is not shown (corrected distances, ADEON 2017–2020, {ev['pooled']['n_total']} forecasts, {ev['pooled']['n_days']} station-days)",
        fontsize=11.0,
        fontweight="bold",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=135)
    plt.close(fig)
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Plot the T-1954 summary figure from the corrected tables")
    ap.add_argument("tables", type=Path, help="folder with heading-windows.csv and season-windows.csv of #2272")
    ap.add_argument("--out", type=Path, default=HERE / "spacing.png")
    args = ap.parse_args()
    make_figure(load_eval(args.tables), args.out)


if __name__ == "__main__":
    main()
