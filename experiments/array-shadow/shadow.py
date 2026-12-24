"""Known digital additions on a third receiver. No animal labels or field playback."""

import hashlib
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

LEVELS = (0.25, 0.125, 0.5, 1.0)
METHODS = ("raw", "near", "far")
CUT = 0.55


def inputs(root):
    seen = set()
    for line in Path(__file__).with_name("inputs.tsv").read_text().splitlines():
        group, q, r, f, ratio, full, digest, url = line.split("\t")
        path = root / Path(url).name
        if group in seen or path.suffix != ".flac":
            raise ValueError("manifest")
        seen.add(group)
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(path.name)
        yield group, path, [int(q), int(r), int(f)], float(ratio), float(full)
    if len(seen) != 5:
        raise ValueError("incomplete manifest")


def audio(path, phones):
    sos = signal.butter(4, [3000, 20000], btype="bandpass", output="sos", fs=500000)
    state = np.zeros((len(sos), 2, 3))
    x = np.empty((3, 6000000))
    clip = []
    with sf.SoundFile(path) as rec:
        if (rec.channels, rec.samplerate, rec.frames, rec.subtype) != (
            6,
            500000,
            30000000,
            "PCM_16",
        ):
            raise ValueError("unexpected FLAC format")
        for i in range(60):
            raw = rec.read(500000, dtype="int16")[:, phones]
            clip.extend(
                500000 * i
                + np.flatnonzero((raw[:, 0] == 32767) | (raw[:, 0] == -32768))
            )
            filtered, state = signal.sosfilt(
                sos, raw.astype(float) / 32768, axis=0, zi=state
            )
            x[:, i * 100000 : (i + 1) * 100000] = filtered[::5].T
    return x, np.asarray(clip, dtype=int)


def cosines(v, y):
    """Absolute normalized dot products, all valid shifts, no mean fitting."""
    dot = np.correlate(y, v, "valid")
    den = np.sqrt(np.correlate(y * y, np.ones(len(v)), "valid") * (v @ v))
    return np.divide(abs(dot), den, out=np.zeros_like(den), where=den > 0)


def energy(v):
    return np.convolve(v * v, np.ones(20), "same")


def detect(r, f, ratio, full):
    floor = 27 * np.median(energy(f))
    power = energy(r)
    peaks = signal.find_peaks(power, height=16 * np.median(power), distance=1000)[0]
    span = round((full + 2) * 100)
    marks = []
    # counts: all, edge, weak, ambiguous, low energy, outside array, kept
    counts = [len(peaks), 0, 0, 0, 0, 0, 0]
    for p in peaks:
        lo = max(0, int(p) - 10)
        t = lo + int(np.argmax(abs(r[lo : p + 10])))
        if t < 4000 or len(r) - t < 4000:
            counts[1] += 1
            continue
        scores = cosines(r[t - 30 : t + 30], f[t - span - 30 : t + span + 30])
        i = int(scores.argmax())
        if scores[i] < 0.60:
            counts[2] += 1
            continue
        runner = max(
            scores[: max(0, i - 6)].max(initial=0.0), scores[i + 7 :].max(initial=0.0)
        )
        if scores[i] - runner < 0.035:
            counts[3] += 1
            continue
        h = i - span
        fc = f[t + h - 30 : t + h + 30]
        if fc @ fc < floor:
            counts[4] += 1
            continue
        d = round(h / (ratio - 1))
        j = h + d
        if abs(j) > round(100 * full):
            counts[5] += 1
            continue
        marks.append((t, d, j))
        counts[6] += 1
    return marks, counts


def pairs(marks):
    used = set()
    out = []
    for i, a in enumerate(marks):
        if i in used:
            continue
        for k in range(i + 1, len(marks)):
            b = marks[k]
            delta = b[0] - a[0]
            if delta > 500000:
                break
            if k not in used and delta >= 10000 and abs(a[2] - b[2]) >= 500:
                out.append((a, b))
                used.add(k)
                break
    return out


def donor(x, mark):
    t, d, _ = mark
    return t - d, np.linalg.norm(x[1, t - 30 : t + 30])


def cases(x, a, b, level):
    """Only q changes between mixture, dropout and echo. Quiet also drops B on r."""
    u, na = donor(x, a)
    v, nb = donor(x, b)

    def mixed(phone, offset):
        l = offset - 52
        h = offset + 52
        return x[phone, u + l : u + h] / na + level * x[phone, v + l : v + h] / nb

    ra = x[1, u + a[1] - 52 : u + a[1] + 52] / na
    r = mixed(1, a[1])
    fa = mixed(2, a[2])
    fb = mixed(2, b[2])
    qa = x[0, u - 40 : u + 40] / na
    qb = x[0, v - 40 : v + 40] / nb
    delayed = x[0, u - 48 : u + 32] / na
    return (
        (qa + level * qb, r, fa, fb),
        (qa, r, fa, fb),
        (qa + level * delayed, r, fa, fb),
        (qa, ra, fa, fb),
    )


def score(q, r, fa, fb):
    def after(y):
        k = int(cosines(q, y).argmax())
        a = y[k : k + 80]
        res = q - a * ((q @ a) / (a @ a)) if a @ a else q
        if np.linalg.norm(res) <= 1e-12 * np.linalg.norm(q):
            return 0.0
        return max(cosines(res, fb))

    return [max(cosines(q, fb)), after(r), after(fa)]


def summary(groups):
    """Each group is (ordered pair, method, condition)."""

    def one(s):
        wins = np.sign(s[:, :, 0] - s[:, :, 1]) * 0.5 + 0.5
        return np.column_stack(((s >= CUT).mean(0), wins.mean(0)))

    return np.mean([one(s) for s in groups], axis=0)


def bound(groups):
    """Maximum in-panel sensitivity with each control separately capped at 1/10."""
    block = math.lcm(*(len(s) for s in groups))
    bad = -math.inf
    for col in (1, 2, 3):
        ranked = sorted(
            ((v, block // len(s)) for s in groups for v in s[:, col]), reverse=True
        )
        mass = 0
        for value, w in ranked:
            mass += w
            if 10 * mass > block * len(groups):
                bad = max(bad, value)
                break
    return np.mean([(s[:, 0] > bad).mean() for s in groups])


def gain(s):
    return (s[1, 0] - s[1, 1]) - (s[0, 0] - s[0, 1])


def gate(sizes, s, omitted):
    if sum(n >= 10 for n in sizes) < 4 or sum(sizes) < 100:
        return "inconclusive"
    if (
        s[1, 0] >= 0.75
        and max(s[1, 1:4]) <= 0.1
        and gain(s) >= 0.1
        and min(omitted) > 0
    ):
        return "pass"
    return "fail"


def run(root, verify=None):
    panel = {}
    sizes = []
    examples = set()
    print(
        "r peaks: all edge weak ambiguous low-energy outside kept; pairs unused clipped-q"
    )
    for group, path, phones, ratio, full in inputs(root):
        x, clip = audio(path, phones)
        marks, counts = detect(x[1], x[2], ratio, full)
        matched = pairs(marks)
        sizes.append(len(matched))
        orders = [o for p in matched for o in (p, p[::-1])]
        clipped = sum(
            np.any((clip >= 5 * (t - d - 48)) & (clip < 5 * (t - d + 40)))
            for t, d, _ in [a for a, b in orders]
        )
        print(
            group,
            *counts,
            ";",
            len(matched),
            len(marks) - len(orders),
            clipped,
            flush=True,
        )
        if not orders:
            continue
        table = []
        relative = []
        for a, b in orders:
            row = []
            for level in LEVELS:
                trials = cases(x, a, b, level)
                row.append(np.array([score(*trial) for trial in trials]).T)
                if level == 0.25:
                    q = trials[1][0]
                    extra = trials[0][0] - q
                    relative.append(
                        np.linalg.norm(extra) / np.linalg.norm(q) if q @ q else np.inf
                    )
                    for k, key in enumerate(("miss", "dropout", "echo", "quiet")):
                        if key not in examples and (row[0][1, k] >= CUT) == (k != 0):
                            print(
                                "first",
                                key,
                                group,
                                a,
                                b,
                                "near",
                                *(f"{v:.5f}" for v in row[0][1]),
                            )
                            examples.add(key)
            table.append(row)
        s = np.asarray(table)
        if not np.isfinite(s).all():
            raise ValueError("nonfinite")
        if verify:
            verify(group, x, marks, orders, s)
        panel[group] = s
        print(
            f"q ratio at 1:4: median {np.median(relative):.4f} weaker {sum(v < 1 for v in relative)}/{len(orders)}"
        )
    if not panel:
        print("inconclusive: no pairs")
        return
    print(
        "per level: group n-orders, raw / near / far counts (hit dropout echo quiet); near-only miss count, wins ties vs dropout"
    )
    for k, level in enumerate(LEVELS):
        blocks = {g: v[:, k] for g, v in panel.items()}
        print("B:A", level)
        for g, s in blocks.items():
            counts = (s >= CUT).sum(0)
            diff = s[:, 1, 0] - s[:, 1, 1]
            print(
                g,
                len(s),
                *counts.tolist(),
                ";",
                len(s) - counts[1, 0],
                sum(diff > 0),
                sum(diff == 0),
            )
        print(
            "pooled",
            sum(map(len, blocks.values())),
            *(np.concatenate(list(blocks.values())) >= CUT).sum(0).tolist(),
        )
        print(
            "equal-group rates per method: hit dropout echo quiet paired-rank; near net gain over raw"
        )
        omitted = []
        for omit in [None, *blocks]:
            groups = [s for g, s in blocks.items() if g != omit]
            if not groups:
                continue
            stats = summary(groups)
            print(
                "omit",
                omit,
                *[" ".join(f"{v:.5f}" for v in line) + " ;" for line in stats],
                f"{gain(stats):+.5f}",
            )
            if omit is None:
                whole = stats
                print(
                    "hindsight ceilings",
                    *(f"{bound([s[:, m] for s in groups]):.5f}" for m in range(3)),
                )
            else:
                omitted.append(gain(stats))
        if k == 0:
            print("primary", gate(sizes, whole, omitted))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
