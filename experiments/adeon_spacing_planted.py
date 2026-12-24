"""Usage: python3 -s -E experiments/adeon_spacing_planted.py                    # 3 random hosts again from sound, compared with planted.csv
       python3 -s -E experiments/adeon_spacing_planted.py --check N|all [--procs P]
       python3 -s -E experiments/adeon_spacing_planted.py --write [--procs P]    # makes planted.csv again

Made-up whales of known pulse spacing, laid into real ADEON recordings and measured by both programs of adeon_spacing.py.
Three whales go into each recording of adeon-spacing/planted-hosts.csv, 120 degrees apart. Their whole course follows from
the seed there. Clicks are then found and joined as in adeon_trains.py. Columns are explained in adeon-spacing/README.md.
Pulses follow Zimmer et al. 2005: with a = angle off the whale's axis, p1 comes spacing + exit * sin(a) * roll after p0, and
p1/2 comes spacing / 2 * (1 + cos(a)) after it. Every fourth whale has one pulse only, with its echoes, to count false finds.
"""

import argparse
import csv
import zlib
from pathlib import Path

import adeon_spacing as sp
import adeon_trains as at
import numpy as np
from adeon_clicks import FS, clicks

ARM = 5.2  # samples between the middle and each arm of the recorder
HIT, OWN = (-0.002, 0.020), 0.7  # s after a laid click; least share of a train's clicks that belong to the whale
ROW = "seed host whale train level_db exit_ms weak_db echo one_pulse whale_ms sound_ms far_exit clicks_used first_ms second_ms".split()


def pulse(t, f, s):
    return np.exp(-0.5 * (t / s) ** 2) * np.cos(2 * np.pi * f * t)


def whale(rng, x, noise, az, bare):
    """Adds one whale to x (samples by 4 channels) and returns its truth. The order of the random draws is part of the result."""
    long = len(x) / FS
    ipi = rng.uniform(2.1, 8.0)
    jz = rng.choice([0.2, 0.73]) * ipi / 6  # ms, how far the exit of the pulses moves the spacing
    f, s = rng.uniform(2.2, 4.2) * 1000, rng.uniform(6e-5, 1.1e-4)  # Hz and s, one pulse
    level, pace = rng.uniform(12, 34), rng.uniform(0.5, 1.0)  # dB over the noise, s between clicks
    last = min(rng.uniform(120, 480), long - 15)
    t, w = [rng.uniform(6, long - last - 5)], 0
    end = t[0] + last
    while t[-1] < end:
        w = 0.95 * w + rng.normal(0, 0.02)
        t.append(t[-1] + pace * np.exp(w + rng.normal(0, 0.02)))
    t = np.array(t)
    u = (t - t[0]) / 60
    el = np.radians(rng.uniform(5, 55) + rng.uniform(-3, 3) * u)
    az = az + np.radians(rng.uniform(-4, 4) * u)

    def wander(sd, tau):
        return np.convolve(rng.normal(size=len(t) + 400), np.exp(-np.arange(400) * pace / tau), "valid")[: len(t)] * sd * np.sqrt(2 * pace / tau)

    def db(m, sd):
        return 10 ** ((m + rng.normal(0, sd, len(t))) / 20)

    off = np.clip(rng.uniform(20, 90) + wander(20, 40) + 8 * np.sin(2 * np.pi * t / 6), 0, 175)  # degrees off the axis
    roll = np.cos(2 * np.pi * u / rng.uniform(1, 4) + rng.uniform(0, 6.3))
    p1 = ipi + jz * np.sin(np.radians(off)) * roll
    half = ipi / 2 * (1 + np.cos(np.radians(off)))
    base, weak = rng.normal(0, 3, 4), rng.uniform(0, 12)
    parts = [  # ms after p0, strength, elevation, azimuth
        (0 * t, db(0, 2), el, az),
        (half, db(-6 + base[0], 4), el, az),
        (p1, db(-3 + base[1] - weak - off / 30, 3), el, az),
        (2 * p1, db(-11 + base[2] - weak - off / 30, 3), el, az),
    ]
    echo = bare or bool(rng.random() < 0.5)
    if bare:
        parts = parts[:1]
    bottom = rng.uniform(0.5, 1.0)  # m to the bottom
    parts.append((2 * bottom * np.sin(np.maximum(el, 0)) / 1.5, db(-8, 3), -el, az))
    if echo:  # one more reflection, whose lag drifts
        lag = np.clip(rng.uniform(3, 8) + rng.uniform(0.4, 1.5) * rng.choice([-1, 1]) * u + wander(0.2, 20), 1, 20)
        parts.append((lag, db(-6, 3), el + 0.15, az))
    swell = 10 ** ((level + wander(4, 15)) / 20) * noise
    n = np.arange(-24, 25)
    for d, a, e, z in parts:
        lead = -ARM * np.column_stack([np.sin(e), np.cos(e) * np.cos(z), 0 * z, np.cos(e) * np.sin(z)])
        for ch in range(4):
            here = (t + d / 1000) * FS + lead[:, ch]
            i = np.round(here).astype(int)[:, None] + n
            ok = i.max(1) < len(x)
            np.add.at(x[:, ch], i[ok], ((swell * a)[:, None] * pulse((i - here[:, None]) / FS, f, s))[ok].astype("f4"))
    return dict(t=t, p1=p1, whale_ms=ipi, exit_ms=jz, level_db=level, weak_db=weak, echo=int(echo), one_pulse=int(bare))


def tracks(c):
    """{name: clicks} of the steady trains that repeat no longer one, the rows with echo = no in adeon-trains/trains.csv."""
    some = at.follow(c[:, 0], c[:, 4:])
    x = [at.bp.Train(k, c[i, 0], np.zeros(len(i))) for k, i in enumerate(some) if np.median(c[i, 2]) >= at.SPERM]
    of, _ = at.originals([q for q in x if q.windows])
    return {k: some[k] for k in sorted(of) if of[k] is None}


def plant(host):
    """Rows of planted.csv for one host."""
    from scipy.signal import butter, sosfilt, sosfiltfilt

    seed = int(host["seed"])
    x, rng = at.sound(host).copy(), np.random.default_rng([77, seed])
    noise = np.median(np.abs(sosfilt(butter(3, [1900, 7400], fs=FS, btype="bandpass", output="sos"), x[:, 0]))) / 0.67449
    az = rng.uniform(0, 2 * np.pi)
    laid = [whale(rng, x, noise, az + j * 2 * np.pi / 3, bare=(seed + j) % 4 == 0) for j in range(3)]
    h = sosfiltfilt(butter(4, [1000, 7800], fs=FS, btype="bandpass", output="sos"), x, axis=0).astype("f4")
    c = clicks(x).astype("f8")
    d = np.diff(c[:, 0], prepend=-1e9, append=1e9)
    free, found, out = np.minimum(d[1:], d[:-1]) > sp.FREE, tracks(c), []
    for j, w in enumerate(laid):
        for k, i in found.items():
            n = np.clip(np.searchsorted(w["t"], c[i, 0] - HIT[0]) - 1, 0, len(w["t"]) - 1)
            late = c[i, 0] - w["t"][n]
            hit = (late > HIT[0]) & (late < HIT[1])
            if hit.mean() <= OWN:
                continue
            a = sp.first(h, c[i], free[i], rng)
            if a:  # the first run tested the autocorrelation against chance too and used up these draws
                rng.integers(0, 455, (sp.TURNS, free[i].sum() // sp.BLOCK, 1))
            b = sp.second(x, c[i], free[i], zlib.crc32(f"{seed}{k}".encode()))
            if not b:
                continue
            row = dict(seed=seed, host=Path(host["path"]).stem, whale=j, train=k, sound_ms=f"{np.median(w['p1'][n[hit]]):.4f}", far_exit=int(w["exit_ms"] / w["whale_ms"] > 0.1), clicks_used=free[i].sum())
            row |= {q: f"{w[q]:.4f}" for q in ("whale_ms", "exit_ms")} | {q: f"{w[q]:.1f}" for q in ("level_db", "weak_db")} | {q: w[q] for q in ("echo", "one_pulse")}
            row |= dict(first_ms=f"{a[0]:.4f}" if a and a[1] != "none" else "", second_ms=f"{b[0]:.4f}" if b[1] != "none" else "")
            out.append({q: str(row[q]) for q in ROW})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", metavar="N", default="3")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    hosts = sp.read("planted-hosts.csv")
    if not a.write and a.check != "all":
        hosts = [hosts[i] for i in np.random.default_rng().permutation(len(hosts))[: int(a.check)]]
    with at.pool(a.procs) as p:
        got = p.map(plant, hosts, chunksize=1)
    if a.write:
        with (sp.HERE / "planted.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, ROW, lineterminator="\n")
            w.writeheader()
            w.writerows(r for g in got for r in g)
        return
    table = sp.read("planted.csv")
    old = [[r for r in table if r["seed"] == h["seed"]] for h in hosts]
    for h, g, o in zip(hosts, got, old, strict=True):
        if g != o:
            print(f"seed {h['seed']}: DIFFERENT")
    same = sum(g == o for g, o in zip(got, old, strict=True))
    print(f"{same} of {len(hosts)} hosts give the same rows of planted.csv, {sum(map(len, old))} rows")
    raise SystemExit(same < len(hosts))


if __name__ == "__main__":
    main()
