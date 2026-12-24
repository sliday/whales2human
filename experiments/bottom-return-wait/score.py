"""Audit the same-emission bottom-return order and adjacent interval contrast."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import os
from pathlib import Path

for setting in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[setting] = "1"

import numpy as np
from scipy.io import loadmat

PINS = {
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
}
OFFSETS = (0, -.04, .04, -2, 2)


def read_archive(root):
    arrays = []
    for stem, (key, checksum) in PINS.items():
        path = root / f"sw17_196a_{stem}.mat"
        if sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Unexpected input: {path.name}")
        arrays.append(loadmat(path, variable_names=[key])[key].ravel())
    if any(len(a) != 27 for a in arrays):
        raise ValueError("Expected 27 dives in each input")
    return zip(*arrays)


def unique_match(times, mark):
    left, right = np.searchsorted(times, [mark - .001, mark + .001], side="left")
    if right < len(times) and abs(times[right] - mark) <= .001:
        right += 1
    indices = np.arange(left, right)
    indices = indices[abs(times[indices] - mark) <= .001]
    return int(indices[0]) if len(indices) == 1 else None


def acoustic_rows(whale, dive, echo, counts):
    times, other = [np.sort(a[np.isfinite(a)]) for a in (whale["CLclean"], echo["CLclean"])]
    counts["nonfinite_whale_clicks"] += whale["CLclean"].size - len(times)
    counts["nonfinite_echo_clicks"] += echo["CLclean"].size - len(other)
    if not len(times) or not len(other):
        counts["missing_list"] += 1
        return
    if any(np.any(np.diff(a) <= 0) for a in (times, other)):
        counts["repeated_clock"] += 1
        return
    bottom = echo["bottom"]
    if bottom.dtype.kind != "O":
        if bottom.size and not np.isnan(bottom).all():
            raise ValueError("Unexpected numeric bottom field")
        counts["missing_bottom"] += 1
        return
    links = defaultdict(dict)
    for track_id, track in enumerate(bottom.ravel(), 1):
        if not track.size:
            continue
        if track.ndim != 2 or track.shape[1] < 2:
            raise ValueError("Unexpected bottom track columns")
        for row_id, (emission, delay) in enumerate(track[:, :2], 1):
            counts["knots"] += 1
            if not (np.isfinite(emission) and np.isfinite(delay) and delay > 0):
                counts["invalid_knot"] += 1
                continue
            i, q = unique_match(times, emission), unique_match(other, emission)
            if i is None or q is None or abs(times[i] - other[q]) > .001:
                counts["unlinked_knot"] += 1
                continue
            if (emission, delay) in links[i]:
                counts["identical_marks"] += 1
            else:
                links[i][(emission, delay)] = q, track_id, row_id
    low, high = dive["dive_start"].item() + 30, dive["dive_end"].item() - 30
    for i, returns in sorted(links.items()):
        counts["linked_clicks"] += 1
        if len(returns) != 1:
            counts["ambiguous_click"] += 1
            counts["ambiguous_distinct_knots"] += len(returns)
            continue
        (emission, delay), (q, track, row) = next(iter(returns.items()))
        if not (1 <= i < len(times) - 1 and 1 <= q < len(other) - 1):
            counts["missing_neighbors"] += 1
            continue
        if np.any(abs(times[i - 1:i + 2] - other[q - 1:q + 2]) > .001):
            counts["neighbor_disagreement"] += 1
            continue
        arrival = emission + delay
        if not (low <= min(times[i - 1], other[q - 1], arrival)
                and max(times[i + 1], other[q + 1], arrival) < high):
            counts["acoustic_boundary"] += 1
            continue
        pre, post = np.diff(times[i - 1:i + 2])
        if not (.2 <= pre <= 2.5 and .2 <= post <= 2.5):
            counts["acoustic_pace"] += 1
            continue
        counts["chronology"] += 1
        yield times, other, i, q, track, row, arrival - times[i], delay, pre, post, arrival - times[i + 1]


RELATIVE = np.arange(-250, 1) / 25
FREQUENCIES = np.arange(10, 31, 2) / 100
DESIGNS = np.array([
    np.column_stack((np.ones(251), RELATIVE, np.cos(2 * np.pi * f * RELATIVE),
                     np.sin(2 * np.pi * f * RELATIVE))) for f in FREQUENCIES
])
INVERSES = np.linalg.pinv(DESIGNS)


def contextual_row(acoustic, dive, counts):
    times, other, i, q, _, _, arrival, delay, pre, post, _ = acoustic
    if not (min(pre, post) >= .300 and arrival <= .290):
        counts["landmark"] += 1
        return None
    start, end = dive["dive_start"].item(), dive["dive_end"].item()
    a, b = times[i - 5:i] if i >= 5 else np.empty(0), other[q - 5:q] if q >= 5 else np.empty(0)
    if (len(a) != 5 or len(b) != 5 or max(abs(a - b)) > .001
            or min(a[0], b[0]) < start + 30 or max(a[-1], b[-1]) >= end - 30
            or np.any((np.diff(a) < .2) | (np.diff(a) > 2.5))):
        counts["older_history"] += 1
        return None
    pitch = dive["pitch_data"].ravel()
    depth = dive["depth_data"].ravel()
    if (dive["depth_fs"].item() != 25 or len(depth) != len(pitch)
            or abs(len(depth) - (round(25 * (end - start)) + 1)) > 1):
        counts["sensor_shape"] += 1
        return None
    indices = np.floor((times[i] - start + np.array(OFFSETS)) * 25).astype(int)
    if np.min(indices) < 250 or np.max(indices) >= len(pitch) or np.max(indices) / 25 >= end - start:
        counts["sensor_bounds"] += 1
        return None
    signal = pitch[indices[:, None] + np.arange(-250, 1)]
    depth_pair = depth[indices[:, None] + np.array([0, -50])]
    if not (np.isfinite(signal).all() and np.isfinite(depth_pair).all()):
        counts["nonfinite_sensor"] += 1
        return None
    if np.any(depth_pair[:, 0] <= 100):
        counts["shallow"] += 1
        return None
    contextual_values = []
    for values, (now, prior) in zip(signal, depth_pair):
        coefs = INVERSES @ values
        errors = np.sum(np.square(DESIGNS @ coefs[..., None] - values[:, None]), axis=(1, 2))
        best = np.flatnonzero(errors <= errors.min() + 1e-12)[0]
        co = coefs[best]
        contextual_values.append([*np.log(np.diff(a)), *co, np.hypot(co[2], co[3]),
                                  FREQUENCIES[best], now, now - prior])
    return int((times[i] - start) // 120), delay, pre, post, contextual_values


def collect(root):
    counts = {}
    chronology, rows = [], []
    for number, (whale, dive, echo) in enumerate(read_archive(root), 1):
        if (whale["dive_no"].item() != number or echo["dive_no"].item() != number
                or not np.array_equal(whale["dive_oldno"], echo["dive_oldno"])
                or dive["name"].item() != "sw17_196a"):
            raise ValueError(f"Check linkage for dive {number}")
        count = counts[number] = Counter()
        for ac in acoustic_rows(whale, dive, echo, count):
            _, _, i, _, track, row, arrival, delay, pre, post, margin = ac
            chronology.append((number, i + 1, track, row, delay, pre, post, margin))
            result = contextual_row(ac, dive, count)
            if result is not None:
                rows.append((number, i + 1, *result))
    sizes = Counter((r[0], r[2]) for r in rows)
    by_cell = []
    for r in rows:
        if sizes[(r[0], r[2])] >= 4:
            by_cell.append(r)
        else:
            counts[r[0]]["sparse_cell"] += 1
    sizes = Counter(r[0] for r in by_cell)
    kept = []
    for r in by_cell:
        if sizes[r[0]] >= 10:
            kept.append(r)
            counts[r[0]]["landmark_kept"] += 1
        else:
            counts[r[0]]["sparse_dive"] += 1
    return chronology, kept, counts


def centered(values, blocks):
    output = values.copy()
    for block in blocks:
        output[block] -= output[block].mean(axis=0)
    return output


def fit(x, values, weights):
    scale = np.sqrt(weights @ np.square(x))
    use = scale > 1e-12
    design = x[:, use] / scale[use]
    root = np.sqrt(weights)[:, None]

    def residual(v):
        return v - design @ np.linalg.lstsq(design * root, v * root, rcond=1e-10)[0]

    r = residual(values)
    v = weights @ np.square(r[:, 0])
    if v <= 0:
        return np.full(3, np.nan), r, residual
    beta = ((weights * r[:, 0]) @ r[:, 1:]) / v
    return beta, r, residual


def analyze(rows):
    if not rows:
        print("LANDMARK no usable rows, unresolved")
        return
    dive = np.array([r[0] for r in rows])
    cells = np.array([r[2] + 10_000 * r[0] for r in rows])
    blocks = [np.flatnonzero(cells == c) for c in np.unique(cells)]
    dives = np.unique(dive)
    dive_index = np.searchsorted(dives, dive)
    sizes = np.bincount(dive_index)
    delay, pre, post = np.array([r[3:6] for r in rows]).T
    raw = np.column_stack((delay, post, pre, post - pre))
    target = centered(raw, blocks)
    context = np.array([r[6] for r in rows])
    x = [centered(context[:, j, :], blocks) for j in range(len(OFFSETS))]
    weights = 1 / (len(dives) * sizes[dive_index])
    beta, residuals, extract_residual = fit(x[0], target, weights)
    offset = [fit(other, target, weights)[0][2] for other in x[1:]]
    predictive = residuals[:, 1:] - residuals[:, :1] * beta
    rms = np.sqrt(weights @ np.square(residuals[:, 0]))
    spread = np.diff(np.quantile(delay, [.05, .95]))[0]
    print("LANDMARK n/dives/cells:", len(rows), len(dives), len(blocks))
    print("LANDMARK delay spread and residual RMS:", format(spread, ".9f"), format(rms, ".9f"))
    def display(values):
        return " ".join(f"{v:.9f}" for v in values)

    print("LANDMARK raw post pre difference, ms per 100 ms:",
          display(100 * (np.cov(raw.T, bias=True)[0, 1:] / np.var(delay))))
    print("LANDMARK adjusted post pre difference, ms per 100 ms:", display(100 * beta))
    print("LANDMARK context MSE, post pre difference:", display(weights @ np.square(residuals[:, 1:])))
    print("LANDMARK context and echo MSE, post pre difference:", display(weights @ np.square(predictive)))
    print("LANDMARK offset directional slopes", OFFSETS[1:], display(100 * np.array(offset)))
    deletions = []
    if len(dives) > 1:
        for j, d in enumerate(dives):
            drop = np.full(len(dives), 1 / (len(dives) - 1))
            drop[j] = 0
            b = fit(x[0], target, drop[dive_index] / sizes[dive_index])[0][2]
            deletions.append(b)
            print("DIVE LANDMARK", d, sizes[j], "deletion", f"{100*b:.9f}")
    supported = len(rows) >= 100 and len(dives) >= 6 and spread >= .05 and rms >= .01
    rng = np.random.default_rng(1793)
    boot = []
    for _ in range(1999):
        n = np.bincount(rng.integers(len(dives), size=len(dives)), minlength=len(dives))
        w = (n[dive_index] / len(dives)) / sizes[dive_index]
        boot.append(fit(x[0], target, w)[0][2])
    finite = np.asarray(boot)[np.isfinite(boot)]
    lo, hi = np.quantile(finite, [.025, .975]) if len(finite) else (np.nan, np.nan)
    rng = np.random.default_rng(503)
    at_least = 0
    for _ in range(1999):
        rotated = np.empty(len(rows))
        for block in blocks:
            rotated[block] = np.roll(residuals[block, 0], rng.integers(len(block)))
        rotated = extract_residual(rotated[:, None]).ravel()
        v = (weights * rotated) @ rotated
        slope = (weights * rotated) @ residuals[:, 3] / v if v > 0 else np.nan
        at_least += slope >= beta[2] - 1e-12
    fraction = (at_least + 1) / 2000
    print("LANDMARK 95% interval, finite draws:", display(100 * np.array([lo, hi])), len(finite))
    print("LANDMARK rotation at least, fraction:", at_least, f"{fraction:.6f}")
    if not supported:
        print("LANDMARK insufficient coverage or delay variation, unresolved")
    elif (len(finite) >= 1900 and beta[0] > 0 and beta[2] >= .1 and lo > 0 and fraction <= .05
            and all(v > 0 for v in deletions) and all(v > 0 for v in offset)):
        print("LANDMARK directional support within this encounter")
    elif len(finite) >= 1900 and hi < .1 and all(v < .1 for v in offset):
        print("LANDMARK directional effect of stated size unsupported")
    else:
        print("LANDMARK unresolved directional comparison")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    order, rows, counts = collect(args.input_dir)
    retained = {(r[0], r[1]) for r in rows}
    largest = {}
    for dive, count in counts.items():
        events = [r for r in order if r[0] == dive]
        largest[dive] = max((r[-1] for r in events), default=-np.inf)
        margin = np.array([r[-1] for r in events])
        print("DIVE", dive, " ".join(f"{k}={v}" for k, v in sorted(count.items())),
              f"late={sum(margin>0)}/{sum(margin>.010)}/{sum(margin>.025)}")
    for cutoff in (0, .010, .025):
        late = [r for r in order if r[-1] > cutoff]
        by_dive = Counter(r[0] for r in late)
        deletion = [len(late) - by_dive[d] for d in counts]
        print(f"ORDER margin >{1000*cutoff:g} ms: {len(late)}/{len(order)}"
              f" in {len(by_dive)} dives; deletion min/max {min(deletion)}/{max(deletion)}")
    for ex in sorted(order, key=lambda r: (-r[-1], r[:4]))[:5]:
        print("ORDER example (dive click track knot delay preceding following margin):", *ex)
    print("ORDER largest margin after deletion, min/max:",
          min(max(v for j, v in largest.items() if j != d) for d in largest), max(largest.values()))
    for dive in counts:
        remaining = [r[-1] for r in order if r[0] != dive]
        print("DIVE ORDER deletion", dive, sum(v > .010 for v in remaining),
              sum(v > .025 for v in remaining), f"max margin {max(remaining, default=np.nan):.9f} s")
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="\n") as out:
            out.write("dive\tclick\ttrack\tknot\tdelay_s\tpreceding_s\tfollowing_s\tmargin_s\tlandmark\n")
            for r in order:
                out.write("\t".join(map(str, (*r, int(r[:2] in retained)))) + "\n")
    analyze(rows)


if __name__ == "__main__":
    main()
