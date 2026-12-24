"""Usage: python3 -s -E experiments/adeon_trains.py                    # self-tests, then rebuild 3 files from sound and compare
       python3 -s -E experiments/adeon_trains.py --check N|all [--procs P]
       python3 -s -E experiments/adeon_trains.py --build CLICKS_DIR [--procs P]    # writes the two tables again

Trains of sperm whale clicks in 624 four-channel ADEON recordings, as described in adeon-trains/README.md. A recording is
streamed from NOAA's public bucket and checked against its MD5. Its clicks are found by the detector of T-1152 and joined
by direction with the tracker of #1545. No sound is kept. With --build, click tables stay in CLICKS_DIR.
"""

import argparse
import base64
import csv
import hashlib
import io
import multiprocessing
import sys
import urllib.parse
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_pace as bp
from adeon_clicks import BUCKET, FS, angle, clicks, get, mixed

HERE = Path(__file__).resolve().parent / "adeon-trains"
GATE, KEEP = 6.5, 0.85  # degrees to a train's running direction, and the weight of its past
SPERM = 6.0  # dB, least median of 1-4.5 over 6.5-7.8 kHz
ECHO, REACH, SHARE = 0.005, 3.0, 0.2  # s, s, share of clicks at one lag that makes a train an echo
SLOPES = np.arange(-2.0, 2.01, 0.1) / 1000  # s/s, how fast that lag may drift
NEAR = 15.0  # degrees
MINUTE = bp.WINDOW * bp.BIN
FILES = "recorder path bytes md5 seconds clicks trains tilt_uncertain clicks_sha256".split()
TRAINS = (
    "recorder file train start_s end_s clicks interval_s regular azimuth_deg elevation_deg click_error_deg drift_deg "
    "level_db spectrum_db steady_minutes echo echo_of echo_minutes nearest_deg near_15 tilt_uncertain"
).split()


# ---------------------------------------------------------------- the tracker and echo rule of #1545 (adeon_coupling.py)


def follow(time, u):
    """Chain clicks by direction alone."""
    alive, done = [], []
    for i, t in enumerate(time):
        done += [k for k in alive if t - k[0] > bp.FORGET]
        alive = [k for k in alive if t - k[0] <= bp.FORGET]
        off = angle(np.array([k[1] for k in alive]), u[i]) if alive else np.array([np.inf])
        j = int(np.argmin(off))
        if off[j] < GATE:
            k = alive[j]
            v = KEEP * k[1] + (1 - KEEP) * u[i]
            k[0], k[1] = t, v / np.linalg.norm(v)
            k[2].append(i)
        else:
            alive.append([t, u[i], [i]])
    return [np.array(k[2]) for k in done + alive if len(k[2]) >= bp.LEAST]


def share(a, b):
    """Largest share of the clicks of the sparser train that have a click of the other at one, steadily drifting lag."""
    if min(len(a), len(b)) < 5:
        return 0.0
    lag, at = (b[:, None] - a[None]).ravel(), np.repeat(b - b.mean(), len(a))
    near = np.abs(lag) <= REACH
    lag = np.sort(lag[near][None] - SLOPES[:, None] * at[near][None], axis=1)
    most = max((np.searchsorted(x, x + ECHO, "right") - np.arange(len(x))).max(initial=0) for x in lag)
    return float(most / min(len(a), len(b)))


def repeats(A, B):
    """The steady minutes of both trains, and in which of them one repeats the other."""
    both = sorted({w[0] for w in A.windows} & {w[0] for w in B.windows})
    cut = lambda t, w: t[(t >= w * MINUTE) & (t < (w + 1) * MINUTE)]  # noqa: E731
    return {w: share(cut(A.t, w), cut(B.t, w)) >= SHARE for w in both}


def originals(trains):
    """{name of a train: name of the longer one that it repeats in at least half of their common minutes, or None}"""
    kept, of = [], {}
    for B in sorted(trains, key=lambda x: -len(x.t)):
        of[B.name] = next((A.name for A in kept if (r := repeats(A, B)) and np.mean(list(r.values())) >= 0.5), None)
        if of[B.name] is None:
            kept.append(B)
    return of, {B.name: len({w for A in kept if A is not B for w, r in repeats(A, B).items() if r}) for B in kept}


# ---------------------------------------------------------------- the table


def middle(v):
    m = np.median(v, 0)
    return m / np.linalg.norm(m)


def trains(c, recorder, file):
    """Rows of the table for one recording. c holds time, level, two spectral ratios and the direction of each click."""
    x = []
    for n, i in enumerate(i for i in follow(c[:, 0], c[:, 4:]) if np.median(c[i, 2]) >= SPERM):
        t = bp.Train(n, c[i, 0], np.zeros(len(i)))
        t.row, bins = c[i], (c[i, 0] // bp.BIN).astype(int)
        t.way = {int(b): middle(c[i][bins == b, 4:]) for b in np.unique(bins)}
        t.off = angle(c[i, 4:], np.array([t.way[b] for b in bins]))
        x.append(t)
    echo, some = originals([t for t in x if t.windows])  # a train without a steady minute cannot be tested
    order = sorted(x, key=lambda t: (t.t[0], t.t[-1], t.name))
    number, out = {t.name: k + 1 for k, t in enumerate(order)}, []
    for t in order:
        m = middle(t.row[:, 4:])
        first, last = (t.way[f(t.way)] for f in (min, max))
        d = [np.mean([angle(t.way[b], s.way[b]) for b in both]) for s in x if s is not t and (both := t.way.keys() & s.way.keys())]
        near = min(d, default=np.nan)
        blank = lambda v, k: "" if v is None or v != v else f"{v:.{k}f}"  # noqa: E731
        out.append(dict(zip(TRAINS, (
            recorder, file, str(number[t.name]), f"{t.t[0]:.3f}", f"{t.t[-1]:.3f}", str(len(t.t)),
            blank(np.median(t.x[t.ok]) if t.ok.any() else None, 4), f"{t.ok.mean():.2f}",
            f"{np.degrees(np.arctan2(m[1], m[0])) % 360:.1f}", f"{np.degrees(np.arcsin(m[2])):.1f}",
            f"{np.median(t.off):.2f}", f"{angle(first, last):.1f}",
            f"{np.median(t.row[:, 1]):.1f}", f"{np.median(t.row[:, 2]):.1f}",
            str(len(t.windows)), "untested" if t.name not in echo else "no" if echo[t.name] is None else "yes",
            str(number.get(echo.get(t.name), "")), str(some.get(t.name, "")), blank(near, 1), str(int(near < NEAR)),
            str(int(recorder == "BLE3")),
        ), strict=True)))
    return out


def sound(row):
    """Samples of one listed recording, four channels, if its MD5 is right."""
    import soundfile as sf

    raw = get(BUCKET + urllib.parse.quote(row["path"]))
    if base64.b64encode(hashlib.md5(raw).digest()).decode() != row["md5"]:
        raise ValueError(f"MD5 mismatch {row['path']}")
    x, fs = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    if fs != FS or x.shape[1] != 4:
        raise ValueError(f"format {row['path']}")
    return x


def rebuild(job):
    """The rows of one recording from its public sound."""
    row, folder = job
    x = sound(row)
    c = clicks(x).astype("f8")
    name = Path(row["path"]).stem
    if folder:
        np.save(Path(folder) / f"{name}.npy", c)
    got = trains(c, row["recorder"], name)
    new = {**row, "seconds": f"{len(x) / FS:.3f}", "clicks": str(len(c)), "trains": str(len(got)),
           "tilt_uncertain": str(int(row["recorder"] == "BLE3")), "clicks_sha256": hashlib.sha256(c.tobytes()).hexdigest()}  # fmt: skip
    return new, got


def read(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))


def write(name, fields, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def save(done):
    write("files.csv", FILES, [f for f, _ in done])
    write("trains.csv", TRAINS, [t for _, rows in done for t in rows])
    names = ("files.csv", "trains.csv")
    (HERE / "SHA256SUMS").write_text("".join(f"{hashlib.sha256((HERE / n).read_bytes()).hexdigest()}  {n}\n" for n in names))


def pool(procs):
    return multiprocessing.get_context("fork").Pool(procs)


def check(some, procs):
    files, table = read("files.csv"), read("trains.csv")
    pick = files if some == "all" else [files[i] for i in np.random.default_rng().permutation(len(files))[: int(some)]]
    same = exact = 0
    with pool(procs) as p:
        for row, (new, got) in zip(pick, p.imap(rebuild, [(r, None) for r in pick]), strict=True):
            old = [r for r in table if r["file"] == Path(row["path"]).stem]
            ok, bits = got == old and new["trains"] == row["trains"], new["clicks_sha256"] == row["clicks_sha256"]
            same, exact = same + ok, exact + bits
            if not (ok and bits) or len(pick) < 20:
                print(Path(row["path"]).stem, len(old), "trains", "the same" if ok else "DIFFERENT", "| clicks", "the same bit for bit" if bits else "differ")
    print(f"{same} of {len(pick)} recordings give the same rows; clicks of {exact} are the same bit for bit")
    raise SystemExit(same < len(pick))


def none_reserved(names):
    """No recording (site, file name) is on a date that #1545 keeps closed, or in one encounter with such a date."""
    days = {}
    for r in read("dates.csv"):
        days.setdefault(r["site"], {})[r["date"]] = r["part"]
    for site, name in names:
        d = name.split(".")[1]
        assert days[site][f"{d[:4]}-{d[4:6]}-{d[6:8]}"] == "dev", name
    for site, split in days.items():
        assert "held" in split.values() and not mixed(split), site
        last = max(d for d, p in split.items() if p == "dev")
        assert mixed({**split, last + "T12": "held"})  # a reserved recording half a day later would be caught


def self_test():
    rng = np.random.default_rng(0)
    a = np.cumsum(0.8 * np.exp(0.03 * rng.normal(size=300)))
    b = np.cumsum(0.9 * np.exp(0.03 * rng.normal(size=280)))
    e = a[rng.random(300) < 0.9] + 0.4

    def rows(t, u):
        u = np.array(u) + 0.01 * rng.normal(size=(len(t), 3))
        return np.column_stack([t, np.full((len(t), 3), 10.0), u / np.linalg.norm(u, axis=1)[:, None]])

    c = np.concatenate([rows(a, (1, 0, 0)), rows(b, (0, 1, 0)), rows(e, (0.7, 0, 0.7))])
    got = trains(c[np.argsort(c[:, 0])], "BLE4", "x")
    assert [int(r["clicks"]) for r in got if not r["echo_of"]] in ([300, 280], [280, 300])
    (last,) = (r for r in got if r["echo_of"])
    assert got[int(last["echo_of"]) - 1]["clicks"] == "300" and abs(float(last["elevation_deg"]) - 45) < 1
    assert last["echo"] == "yes" and sum(r["echo"] == "no" and r["echo_minutes"] == "0" for r in got) == 2
    files, table = read("files.csv"), read("trains.csv")
    n = {}
    for r in table:
        n[r["file"]] = n.get(r["file"], 0) + 1
        assert r["train"] == str(n[r["file"]]) and float(r["start_s"]) < float(r["end_s"]) and int(r["clicks"]) >= bp.LEAST // 2  # repeats within 30 ms are gone
    assert {Path(r["path"]).stem: int(r["trains"]) for r in files if r["trains"] != "0"} == n
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        want, name = line.split()
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == want, name
    none_reserved([(r["recorder"][:3], Path(r["path"]).stem) for r in files])
    print(f"self-tests passed: {len(files)} recordings, {len(table)} trains, none in an encounter with a reserved date")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", metavar="N")
    ap.add_argument("--build", type=Path, metavar="CLICKS_DIR")
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if a.build:
        a.build.mkdir(parents=True, exist_ok=True)
        with pool(a.procs) as p:
            done = p.map(rebuild, [(r, a.build) for r in read("files.csv")], chunksize=2)
        return save(done)
    if not a.check:
        self_test()
    check(a.check or 3, a.procs)


if __name__ == "__main__":
    main()
