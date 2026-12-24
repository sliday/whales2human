"""Fixed two-track search. Neither the answer key nor other annotations enter search()."""
import numpy as np

METHODS = ("T", "L", "B", "S", "H", "W")
NONE = (-1, -1, -1)


def heights(x, left, right, ms):
    """Integer centered deviations for every possible centre in [left, right]."""
    h = 2*ms
    z = x[left-h:right+h+1].astype(np.int64)
    width = 2*h + 1
    total = np.cumsum(np.r_[0, z])
    return np.abs(width*z[h:-h] - (total[width:] - total[:-width]))


def snippet(x, p, ms):
    z = x[p-ms:p+ms+1].astype(float)
    z -= z.mean()
    length = np.linalg.norm(z)
    return z/length if length else None


def anchors(x, marks, ms):
    levels, shapes, centers = [], [], set()
    for track in marks:
        level, shape = [], []
        for t in track:
            start = t-2*ms
            h = heights(x, start, t+2*ms, ms)
            j = int(h.argmax())
            center = start+j
            y = snippet(x, center, ms)
            if not h[j] or center in centers or y is None:
                return None
            centers.add(center)
            level.append(h[j])
            shape.append(y)
        levels.append(np.median(level))
        shapes.append(shape)
    return levels, shapes


def shortlist(x, first, visible, ms):
    start = first-600*ms
    h = heights(x, start, first-25*ms, ms)

    def mask(center):
        a, b = center-start-6*ms+1, center-start+6*ms
        if a < len(h) and b > 0:
            h[max(0, a):b] = 0

    for t in visible:
        mask(t)
    peaks = []
    for _ in range(24):
        j = int(h.argmax())
        if h[j] == 0:
            break
        p = start+j
        shape = snippet(x, p, ms)
        if shape is not None:
            peaks.append((p, int(h[j]), shape))
        mask(p)
    return peaks


def similarity(z, bank):
    # Each row of the view shifts a zero-padded anchor relative to the query.
    dots = np.einsum("ijk,k->ij", bank, z, optimize=False)
    return np.abs(dots).max(axis=1).mean()


def ratio(a, b):
    return min(a, b) / max(a, b)


def scores(peaks, marks, level, own, rival):
    gap = np.median(np.diff(marks))
    out = []
    for p, h, z in peaks:
        t = ratio(marks[0]-p, gap)
        l = ratio(h, level)
        b = (t+l)/2
        s = similarity(z, own)
        w = similarity(z, rival)
        out.append((t, l, b, s, (b+s)/2, (b+w)/2))
    return np.rint(np.array(out)*1e9).astype(np.int64)


def winners(a, b, left, right, ms):
    valid = abs(a[:, None] - b[None, :]) >= 6*ms
    sums = left[:, None, :] + right[None, :, :]
    sums[~valid] = -1
    out = {}
    for k, name in enumerate(METHODS):
        z = sums[:, :, k]
        best = z.max()
        if best < 0 or np.count_nonzero(z == best) != 1:
            out[name] = NONE
            continue
        i, j = np.unravel_index(z.argmax(), z.shape)
        out[name] = int(a[i]), int(b[j]), int(min(left[i, k], right[j, k]))
    return out


def search(x, tracks, ms):
    """Two sorted four-mark tracks and one channel. Return locations, confidence and lists."""
    times = sorted(t for track in tracks for t in track)
    failed = ({name: NONE for name in METHODS}, ((), ()))
    if times[0] < 602*ms or times[-1]+4*ms >= len(x):
        return failed
    refs = anchors(x, tracks, ms)
    if refs is None:
        return failed
    level, shape = refs
    bank = [np.lib.stride_tricks.sliding_window_view(
            np.pad(row, ((0, 0), (ms//4, ms//4))), 2*ms+1, axis=1) for row in shape]
    peaks = [shortlist(x, track[0], times, ms) for track in tracks]
    pos = tuple(tuple(p for p, _, _ in seq) for seq in peaks)
    if not all(pos):
        return failed[0], pos
    choices = [scores(peaks[i], tracks[i], level[i], bank[i], bank[1-i])
               for i in (0, 1)]
    return winners(np.array(pos[0]), np.array(pos[1]), *choices, ms), pos
