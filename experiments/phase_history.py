"""Replay the four-second SADEON forecast from local, unannotated FLACs."""

import argparse
import hashlib
from pathlib import Path
import subprocess

import numpy as np
from scipy.signal import butter, sosfilt


GRIDS = {"A": [233, 487, 1061, 1879, 4211, 7481],
         "B": [277, 557, 919, 2221, 3761, 8291]}
FILTER = butter(3, [3000, 24500], fs=512000, btype="bandpass", output="sos")


def recordings(folder):
    manifest = Path(__file__).with_name("phase-history.sha256")
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Unexpected data in {name}")
        audio = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", path, "-f", "f32le", "-"])
        filtered = sosfilt(FILTER, np.frombuffer(audio, "<f4")).astype(np.float32)
        frames = filtered[:filtered.size // 512 * 512].reshape(-1, 512)
        yield name[8:16], 10 * np.log10(1e-18 + (frames ** 2).mean(axis=1))


def dataset(files, periods):
    rows = []
    for day, energy in files:
        ends = np.arange(17000, len(energy) - 17000 + 1, 100)
        # Direct inner products at the requested window boundaries only.
        times, inverse = np.unique((ends[:, None] + [0, -100, -200, -300, 4000]).ravel(),
                                   return_inverse=True)
        columns = []
        for p in periods:
            kernel = np.exp(2j * np.pi * (np.arange(2*p)[::-1] + 0.5) / p) / (2*p)
            windows = np.lib.stride_tricks.sliding_window_view(energy, 2*p)
            columns.append(windows[times - 2*p] @ kernel)
        z = np.column_stack(columns)[inverse].reshape(len(ends), 5, 6)
        levels = energy[ends[:, None] + np.arange(-100, 0)].reshape(-1, 10, 10)
        rows.append((np.repeat(day, len(ends)), z[:, :-1], z[:, -1], levels.mean(2)))
    return tuple(np.concatenate(group) for group in zip(*rows))


def unit(z):
    if not np.all(np.isfinite(z)) or np.any(abs(z) == 0):
        raise ValueError("Undefined phase")
    return z / abs(z)


def errors(files, periods):
    days, history, target, levels = dataset(files, periods)
    y = unit(target)
    directions = unit(history)
    designs = {"sound100": levels}
    for i in range(4):
        h = history[:, :i+1]
        a = np.concatenate((h, directions[:, :i+1]), axis=2).reshape(len(days), -1)
        designs[f"phase{i*100}"] = np.column_stack((a.real, a.imag))
    for day in np.unique(days):
        test = days == day
        train = ~test
        _, groups, counts = np.unique(days[train], return_inverse=True, return_counts=True)
        w = 1 / (counts[groups] * len(counts))
        mean = w @ y[train]
        forecasts = {"mean": mean,
                     "rotate": directions[test, 0] * np.exp(2j*np.pi*4000 / periods)}
        for label, x in designs.items():
            centered = x - w @ x[train]
            scaled = centered / np.sqrt(w @ (centered[train] ** 2) + 1e-10)
            # Weighted least squares with extra rows for the ridge penalty.
            penalty = np.eye(x.shape[1]) * np.sqrt(0.1)
            root = np.sqrt(w[:, None])
            lhs = np.vstack((root * scaled[train], penalty))
            rhs = np.vstack((root * (y[train] - mean), np.zeros((x.shape[1], 6))))
            beta = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
            forecasts[label] = mean + scaled[test] @ beta
        for label, forecast in forecasts.items():
            degrees = np.rad2deg(np.angle(unit(forecast) * y[test].conj()))
            yield day, label, test.sum(), (degrees ** 2).mean(axis=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--detail", action="store_true", help="print per-period MSE")
    args = parser.parse_args()
    files = list(recordings(args.folder.resolve()))
    print("grid date model origins matched3 disjoint all6")
    for grid, values in GRIDS.items():
        periods = np.array(values)
        pooled = {}
        for day, label, n, mse in errors(files, periods):
            if args.detail:
                print("MSE", grid, day, label, n, *mse)
            scores = [mse[:3].mean(), mse[2*periods <= 4000].mean(), mse.mean()]
            pooled.setdefault(label, []).append(scores)
            print(grid, day, label, n, *np.sqrt(scores).round(4))
        for label, scores in pooled.items():
            print(grid, "equal-date", label, "-", *np.sqrt(np.mean(scores, axis=0)).round(4))
