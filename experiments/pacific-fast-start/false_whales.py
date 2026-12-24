#!/usr/bin/env python3
"""A minute of a sperm whale and of three things that pass for one, from the public archive.

    python3 false_whales.py OUT.png          fetches a few MB
"""
import io, sys
import numpy as np, soundfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from scipy.signal import spectrogram
import recount

INK, GREY, ORANGE = "#191919", "#666666", "#f47230"
BEFORE, AFTER = 25.0, 35.0           # s
SHOW = (("wake_07", "Wake_S_07_160707_230230", 53319.979, "A sperm whale, Wake, 11 July 2016: calls of a few clicks, then steady clicking"),
        ("hawaii_29", "Hawaii_K_29_200_190307_191615_df20", 65464.713, "A humpback singing, Hawaii, 8 March 2019: trains of pulses, grunts and rising cries"),
        ("saipan_01", "Saipan_A_01_100204_011630", 35244.648, "A machine, Saipan, 8 March 2010: five knocks every 2.25 s"),
        ("tinian_02", "Tinian_A_02_110804_074115", 30371.520, "Not known, Tinian, 5 August 2011: trains of pulses that fade above 3 kHz"))


def main(out):
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY, "axes.edgecolor": "#e3e3e3"})
    ramp = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cfe2fa", "#7fb2ee", "#257de0", "#0e3f7a"]); fig, ax = plt.subplots(len(SHOW), 1, figsize=(11, 8.8), sharex=True)
    for a, (recorder, file, at, title) in zip(ax, SHOW):
        with soundfile.SoundFile(io.BufferedReader(recount.Distant(recount.address(recorder, file)), 65536)) as f:
            fs = f.samplerate; f.seek(int((at - 75) * fs)); x = f.read(int(165 * fs), always_2d=True)[:, 0]
        _, t, s = recount.clicks(x, fs); c, _ = recount.call_at(t, s, 75.0); x = x[int((75 - BEFORE) * fs):int((75 + AFTER) * fs)]
        _, _, P = spectrogram(x, fs, "hann", 128, 64, 256); D = 10 * np.log10(P + 1e-20); D -= np.median(D, 1)[:, None]; k = D.shape[1] // 1800; D = D[:, :D.shape[1] // k * k].reshape(len(D), -1, k).max(2)
        a.imshow(D, origin="lower", aspect="auto", extent=[-BEFORE, AFTER, 0, 5], cmap=ramp, vmin=6, vmax=26, interpolation="antialiased")
        a.plot([c[0] - 75.15, c[-1] - 74.85], [5.3, 5.3], color=ORANGE, lw=3, clip_on=False, solid_capstyle="butt"); a.set_ylim(0, 5); a.set_yticks([0, 2, 4])
        a.set_title(title, loc="left", fontsize=11, fontweight="bold", color=INK, pad=14)
        for q in a.spines.values(): q.set_visible(False)
    ax[0].text(1, 1.12, "orange: what the detector took for a call", transform=ax[0].transAxes, ha="right", color=GREY, fontsize=9)
    fig.supylabel("kHz", color=GREY, fontsize=10); ax[-1].set_xlabel("seconds"); fig.tight_layout(); fig.savefig(out, dpi=100, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1])
