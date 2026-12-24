"""One post-score sensitivity analysis. Keep the peak picker and change localization."""
import csv
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plant
import run
import summary
from extract import FS, calibration, inputs, lander, rows, sound

OS = 16
AZ = np.tile(np.arange(-180, 180), 91)
EL = np.repeat(np.arange(-90, 91, 2), 360)


def steering_grid(cal):
    up = cal["up"]
    a = np.cross(up, [1, 0, 0] if abs(up[0]) < .9 else [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)
    az, el = np.radians(AZ[:, None]), np.radians(EL[:, None])
    u = np.cos(el) * (np.cos(az)*a + np.sin(az)*b) + np.sin(el)*up
    offsets = -(FS / lander.C) * (u @ (lander.DELTA @ np.linalg.inv(cal["T"])).T)
    if np.max(np.abs(offsets)) >= 9:
        raise ValueError("grid outside cross-correlation support")
    return np.rint(offsets*OS).astype(np.int32) + 9*OS


@njit(cache=True)
def best(cc, grid):
    index = np.empty(len(cc), dtype=np.int32)
    for k in range(len(cc)):
        strength, index[k] = 6 * .4, -1
        for i in range(len(grid)):
            value = 0.
            for j in range(6):
                value += cc[k, j, grid[i, j]]
            if value > strength:
                strength, index[k] = value, i
    return index


def bearings(seg, grid):
    z = seg * np.hanning(49)
    norm = np.linalg.norm(z, axis=2)
    s = np.fft.rfft(z / np.where(norm > 0, norm, 1)[:, :, None], n=128)
    cc = np.empty((len(norm[0]), 6, 18*OS + 1))
    for k, (i, j) in enumerate(lander.PAIRS):
        cross = s[j] * np.conj(s[i])
        cross[:, -1] *= .5
        interp = np.fft.irfft(cross, n=128*OS) * OS
        cc[:, k] = interp[:, np.arange(-9*OS, 9*OS+1)]
    index = best(cc, grid)
    index[(norm == 0).any(axis=0)] = -1
    return index


def steer(x, grid, low):
    sos, h = (lander.LOW, 64) if low else (lander.SOS, 48)
    y = np.stack([lander._band(ch, sos) for ch in x])
    e = lander._energy(y, 8)
    nf = np.median(e.reshape(70, FS)[:, ::8], axis=1)
    nf[nf <= 0] = np.inf
    pk = lander._pick(e, nf, 4., 128)
    pk = pk[(pk > h + 11) & (pk <= y.shape[1] - 3*h//2)]
    chunks = []
    for k in range(0, len(pk), 512):
        p = pk[k:k+512]
        idx = bearings(y[:, p[:, None] + np.arange(-24, 25)], grid)
        p, idx = p[idx >= 0], idx[idx >= 0]
        chunks.append(np.column_stack((p/FS, AZ[idx], EL[idx], 10*np.log10(e[p]/nf[p//FS]))))
    return np.concatenate(chunks) if chunks else np.empty((0, 4))


def quartets(peaks, center, height):
    return [g[:, 0] for g, veto in run.trains(peaks, 70, center, height) if not veto]


def compare(root):
    paths, targets = inputs(root)
    cals = calibration(root)

    def key(r):
        return tuple(r[k] for k in ("line", "A", "B", "p", "q"))

    base = {key(r): r for r in rows(root / "cases.csv")}
    plants = {(*key(r), r["level"], r["placement"]): r for r in rows(root / "implants.csv")}
    results = []
    for line, row in enumerate(rows(root / "hunts.csv"), 2):
        pairs = list(run.pairs(row))
        if not pairs:
            continue
        name = row["recording"]
        grid = steering_grid(cals[targets[name]])
        x, low = sound(paths[name]), len(paths[name]) == 4
        with np.load(root / "arrivals" / (name + ".npz"), allow_pickle=False) as data:
            strong, noise = data["strong"], data["noise"]
        for a, b in pairs:
            ids = tuple(map(str, (line, a.index, b.index, a.time, b.time)))
            r = base.pop(ids)
            peaks = steer(x[:, (a.time-70)*FS:a.time*FS], grid, low)
            found = quartets(peaks, b.az, b.height)
            controls = ["-" if s == "-" else str(int(bool(quartets(peaks, b.az+15*k, b.height))))
                        for k, s in enumerate(r["rotated"].split(), 1)]
            results.append(dict(zip(("line", "A", "B", "p", "q"), ids),
                                recording=name, deployment=targets[name], lag=r["lag"],
                                prior=int(bool(found)), controls=r["controls"], rotated=" ".join(controls),
                                first_s=" ".join(f"{t+a.time-70:.7f}" for t in found[0]) if found else ""))
            if b.time < a.time:
                continue
            four = np.array(plant.template(strong, b))
            fits = (np.ptp(run.wrap(four[:, 1]-b.az)) <= 4 and np.ptp(four[:, 2]) <= 6
                    and np.max(abs(four[:, 2]-b.height)) <= 8)
            for level in (10, 16):
                for start in plant.STARTS:
                    times = start + .75*np.arange(4)
                    y = plant.insert(x, a.time, four, noise, times, level)
                    hits = quartets(steer(y, grid, low), b.az, b.height)
                    entry = plants[(*ids, str(level), str(start))]
                    entry["steered"] = int(any(np.max(abs(g-times)) <= .004 for g in hits))
                    entry["fits"] = int(fits)
        if len(results) % 10 == 0:
            print(len(results), "pairs", file=sys.stderr, flush=True)
    if base or len(plants) != 342 or not all("steered" in v for v in plants.values()):
        raise ValueError("incomplete comparison")
    for filename, table in (("steered.csv", results), ("sensitivity.csv", list(plants.values()))):
        with (root / filename).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(table)
    summary.steering(root)


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
