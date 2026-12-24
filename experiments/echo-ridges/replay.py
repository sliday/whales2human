"""Track late delay independently on two views of S04. See plan.md."""
import hashlib
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt

FS = 60000
HASHES = {
    "a15": "577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048",
    "b19": "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
    "a16": "fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52",
    "b21": "8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802",
}


def measure(folder, key):
    path = folder / f"sw140{key[0]}_Coda_{key[1:]}.flac"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASHES[key]:
        raise ValueError(f"Unexpected audio for {key}")
    decoded = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", "pipe:0", "-f", "f32le", "-"],
        input=raw,
    )
    x = np.frombuffer(decoded, "<f4")
    y = sosfiltfilt(butter(3, [2000, 25000], fs=FS, btype="band", output="sos"), x)
    env = np.sqrt(np.maximum(0, uniform_filter1d(y*y, 3)))
    floor = median_filter(env[:len(env)//60*60].reshape(-1, 60).max(1), 1001)
    p = find_peaks(env, distance=2400)[0]
    p = p[(p > 1700) & (p < len(env)-800)]
    contrast = env[p] / np.maximum(1/32768, floor[p//60])
    keep = contrast > 5
    p = p[keep]
    y = sosfiltfilt(butter(3, [2000, 19500], fs=FS, btype="band", output="sos"), x)
    return p, contrast[keep], y


def suppress(w):
    # Secondary check. Fit the short recurrence before looking at later samples.
    grid = np.arange(150, 221)
    t = np.arange(330, 780)
    u = w[t[:, None] - grid]
    lag = grid[np.argmax(abs(w[t] @ u) / np.maximum(np.linalg.norm(u, axis=0), 1e-20))]
    taps = lag + np.arange(-5, 6)
    design = w[t[:, None] - taps]
    gram = design.T @ design
    beta = np.linalg.solve(gram + .01*np.trace(gram)/11*np.eye(11), design.T @ w[t])
    z = w.copy()
    late = np.arange(780, len(z))
    z[late] -= w[late[:, None] - taps] @ beta
    return z


def lattice(signal, indices, residual=False):
    rows = []
    for i in indices:
        if residual:
            z = suppress(signal[i-60:i+2760])
            pulses = np.lib.stride_tricks.sliding_window_view(z[822:2789], 48)
            y = abs(pulses @ z[42:90])
            rows.append(y.reshape(64, 30).max(1) / max(y.max(), 1e-20))
            continue
        ref = signal[i-18:i+30]
        candidates = signal[i+780-18:i+2700+29]
        power = np.convolve(candidates**2, np.ones(48), 'valid')
        scale = np.linalg.norm(ref) * np.sqrt(power.max())
        score = abs(np.correlate(candidates, ref, 'valid')) / max(scale, 1e-20)
        rows.append(score.reshape(64, 30).max(axis=1))
    return np.array(rows)


def viterbi(scores):
    """Use a five-state neighborhood on a single delay axis."""
    states = np.arange(scores.shape[1])
    neighbors = np.abs(states[:, None] - states[None, :]) <= 2
    total = scores[0]
    back = []
    for row in scores[1:]:
        best = np.where(neighbors, total, -np.inf).argmax(axis=1)
        back.append(best)
        total = total[best] + row
    path = [total.argmax()]
    for previous in reversed(back):
        path.append(previous[path[-1]])
    return np.array(path[::-1])


def paired(left, right, offset):
    a, ca, x = left
    b, cb, y = right
    i, j = np.where(abs(a[:, None] - (b + offset)) < 720)
    keep = (np.minimum(ca[i], cb[j]) >= 30) & (np.maximum(ca[i], cb[j]) >= 300)
    u, v = a[i[keep]], b[j[keep]]
    valid = (u >= 60) & (v >= 60) & (u + 2760 < len(x)) & (v + 2760 < len(y))
    u, v = u[valid], v[valid]
    groups = np.split(np.arange(len(u)), np.flatnonzero(np.diff(u) > FS/2) + 1)
    return u, v, [g for g in groups if len(g) >= 3], len(i[keep])


def compare(a, b, groups, smooth):
    results = []
    variable = 0
    for g in groups:
        x, y = (viterbi(s[g]) if smooth else s[g].argmax(axis=1) for s in (a, b))
        hits = [np.count_nonzero(abs(x - np.roll(y, k)) <= 2) for k in range(len(g))]
        variable += min(hits) != max(hits)
        results.append((int(g[0]), len(g), hits[0], np.mean(hits[1:])))
    return np.array(results), variable


SCENES = [('a15', 'b19', -71441), ('a16', 'b21', 1096474)]
if __name__ == '__main__':
    folder = Path(sys.argv[1])
    for a, b, offset in SCENES:
        left, right = measure(folder, a), measure(folder, b)
        i, j, groups, count = paired(left, right, offset)
        print(a, b, 'pairs', count, 'complete', len(i), 'groups', len(groups))
        x, y = lattice(left[2], i), lattice(right[2], j)
        for smooth in (True, False):
            rows, variable = compare(x, y, groups, smooth)
            print('tracked' if smooth else 'raw', 'n, hits, rotated',
                  rows[:, 1:].sum(axis=0).round(4), 'groups ahead',
                  np.sum(rows[:, 2] > rows[:, 3]), 'variable', variable)
            if smooth:
                for start, n, hits, control in rows:
                    print(f'{i[int(start)]/FS:.4f} {int(n)} {int(hits)} {control:.4f}')

                if a == "a15":
                    # Post hoc sensitivity checks requested in review.
                    delta = rows[:, 2] - rows[:, 3]
                    draws = np.random.default_rng(2557).choice(delta, (100000, len(delta)))
                    print("train bootstrap", np.quantile(draws.sum(axis=1), [.025, .975]))
                    for g, gain in zip(groups, delta):
                        if gain <= 0:
                            continue
                        steps = np.arange(len(g))
                        tracks = np.column_stack([viterbi(z[g]) for z in (x, y)])
                        slopes = np.polyfit(steps, tracks, 1)[0]
                        adjusted = tracks - (steps - steps.mean())[:, None] * slopes
                        hits = [np.count_nonzero(abs(adjusted[:, 0] -
                                np.roll(adjusted[:, 1], k)) <= 2 + 1e-10)
                                for k in steps]
                        print("detrended", i[g[0]] / FS, slopes, hits[0], np.mean(hits[1:]))
        paths = np.vstack([np.column_stack([viterbi(x[g]), viterbi(y[g])]) for g in groups])
        print('both at lower edge', np.sum(np.all(paths == 0, axis=1)))
        ra, rb = lattice(left[2], i, True), lattice(right[2], j, True)
        for start in [13, 17, 25]:
            k = 2 * (start - 13)
            # Restore a per-event maximum of one over the selected interval.
            u, v = [z[:, k:] / np.maximum(z[:, k:].max(1, keepdims=True), 1e-20)
                    for z in (ra, rb)]
            rows, variable = compare(u, v, groups, True)
            print("ahead / behind", (rows[:, 2] > rows[:, 3]).sum(),
                  (rows[:, 2] < rows[:, 3]).sum())
            print('residual', start, rows[:, 1:].sum(axis=0).round(4), 'variable', variable)
