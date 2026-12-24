"""Remeasure fixed peaks from raw sound. Positive lag means channel j is later."""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.signal import butter, correlate, resample_poly, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import extract

FS = 16000
OS = 32
PAIRS = list(combinations(range(4), 2))
BAND = butter(3, [1800, 7200], "bandpass", fs=FS, output="sos")


def delays(x, t, half):
    """Zero phase, symmetric window, correlation on an oversampled time grid."""
    at = round(t * FS)
    cut = sosfiltfilt(BAND, x[:, at-640:at+640].astype(float), axis=1)
    z = resample_poly(cut[:, 640-half:640+half+1], OS, 1, axis=1)
    z = z[:, :2*half*OS+1] * np.hanning(2*half*OS+1)
    z /= np.linalg.norm(z, axis=1)[:, None]
    grid = np.arange(-9*OS, 9*OS+1)
    tau, rivals = [], []
    for i, j in PAIRS:
        cc = correlate(z[j], z[i], method="fft")[len(z[i])-1 + grid]
        k = cc.argmax()
        tau.append(grid[k] / OS)
        rival = cc[np.abs(grid - grid[k]) >= OS].max()
        rivals.append(rival / cc[k])
    return np.array(tau), max(rivals)


def reconstruct(tau, cal, center=-177):
    # Same geometry as lander.py. Fit all six lags by least squares.
    v = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]])
    design = np.array([v[i] - v[j] for i, j in PAIRS]) * .589 * FS / (2*np.sqrt(2)*1500)
    u = np.linalg.lstsq(design, tau, rcond=None)[0]
    residual = np.sqrt(np.mean((tau - design @ u)**2))
    direction = cal["T"] @ u
    axis = cal["up"]
    a = np.cross(axis, [1, 0, 0] if abs(axis[0]) < .9 else [0, 1, 0])
    b = np.cross(axis, a)
    az = np.degrees(np.arctan2(direction @ b, direction @ a))
    length = np.linalg.norm(direction)
    height = np.degrees(np.arcsin(np.clip(direction @ axis / length, -1, 1)))
    return (az - center + 180) % 360 - 180, residual, length, height


def analyze(root):
    files, targets = extract.inputs(root)
    case, = [r for r in extract.rows(HERE / "cases.csv") if int(r["lag"]) > 0 and r["prior"] == "1"]
    line, name = case["line"], case["recording"]
    if line != "1092" or targets[name] != "2024":
        raise ValueError("unexpected case")
    cal = extract.calibration(root)["2024"]
    x = extract.sound(files[name])
    times = [float(r["t"]) for r in extract.rows(root / "witnesses.csv") if r["line"] == line]
    if len(times) != 4:
        raise ValueError("expected one quartet")
    with np.load(root / "arrivals" / (name + ".npz"), allow_pickle=False) as data:
        peaks = data["strong"]
    offset = (peaks[:, 1] + 177 + 180) % 360 - 180
    b = peaks[np.abs(offset) < 6, 0]
    groups = {"early": times, "onset": b[(b >= 255) & (b < 260)]}
    for start in range(260, 375, 5):
        same = peaks[(offset > 0) & (offset < 6) &
                     (peaks[:, 0] >= start) & (peaks[:, 0] < start+5), 0]
        if len(same) >= 2:
            groups["later"] = same
            print("first later bin on early side", start)
            break
    print("line", line, name, "six lags in 16 kHz samples, channel order 12 13 14 23 24 34")
    for half in (32, 24, 48):
        print("window half-width (samples)", half)
        for label, group in groups.items():
            offsets, residuals, norms, competitors, readings = [], [], [], [], []
            for t in group:
                lag, rival = delays(x, t, half)
                angle, err, length, _ = reconstruct(lag, cal)
                readings.append(lag)
                offsets.append(angle)
                residuals.append(err)
                norms.append(length)
                competitors.append(rival)
                if half == 32:
                    print(f"{label:5s} {t:9.4f}", " ".join(f"{v:+.3f}" for v in lag),
                          f"az offset {angle:+.2f} rms {err:.3f} norm {length:.3f} rival {rival:.3f}")
            print(f"{label} n={len(group)} offset {min(offsets):+.2f}..{max(offsets):+.2f} "
                  f"median {np.median(offsets):+.2f} max rms {max(residuals):.3f} "
                  f"norm {min(norms):.3f}..{max(norms):.3f} max rival {max(competitors):.3f}")
            print("  median lags", " ".join(f"{v:+.3f}" for v in np.median(readings, axis=0)))


def agreement(root):
    import run
    import steer

    files, targets = extract.inputs(root)
    cals = extract.calibration(root)
    hunts = extract.rows(root / "hunts.csv")
    counts = {"B": [], "rotated": []}
    print("line rotation agreed/4 peak_s az_offset el_offset rms length rival (repeated four times)")
    for r in extract.rows(root / "steered.csv"):
        flags = [r["prior"], *r["rotated"].split()]
        if int(r["lag"]) < 0 or int(r["controls"]) < 3 or "1" not in flags:
            continue
        line, p, name = int(r["line"]), int(r["p"]), r["recording"]
        _, b = next((a, b) for a, b in run.pairs(hunts[line-2])
                    if a.index == int(r["A"]) and b.index == int(r["B"]))
        if len(files[name]) != 1:
            raise ValueError("this check requires native 16 kHz")
        cal = cals[targets[name]]
        x = extract.sound(files[name])
        peaks = steer.steer(x[:, (p-70)*FS:p*FS], steer.steering_grid(cal), False)
        for k, flag in enumerate(flags):
            if flag != "1":
                continue
            center = b.az + 15*k
            times = steer.quartets(peaks, center, b.height)[0] + p - 70
            if k == 0 and not np.allclose(times, list(map(float, r["first_s"].split())), atol=1e-7, rtol=0):
                raise ValueError("first quartet changed")
            good, details = 0, []
            for t in times:
                lag, rival = delays(x, t, 32)
                az, err, length, el = reconstruct(lag, cal, center)
                good += int(abs(az) < 6 and abs(el-b.height) <= 8 and err < .5 and abs(length-1) < .12)
                details.append(f"{t:.6f} {az:+.2f} {el-b.height:+.2f} {err:.3f} {length:.3f} {rival:.3f}")
            counts["rotated" if k else "B"].append(good)
            print(line, k*15, good, *details, sep="  ")
    for label, n in counts.items():
        print(label, sum(n), "/", 4*len(n), "peaks,", n.count(4), "/", len(n), "all four")


if __name__ == "__main__":
    (agreement if "--steered" in sys.argv else analyze)(Path(sys.argv[1]))
