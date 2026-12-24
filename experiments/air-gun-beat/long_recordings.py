"""Can a sperm whale be followed in the 11-minute recordings, which hold only sound up to 4 kHz? Stations 14 and 16, not the test.

  python3 long_recordings.py        opens all recordings named in long_recordings.csv again, writes its other columns and prints the counts

The pairs: 60 one-minute recordings, drawn at random from the 273 of the development with a whale, and the long recording that ends just before each.
A whale is found by air_gun_beat.py, as in the test. In the long recording it is searched in the last 62 s, between 2 and 3.8 kHz.
The same pace: the middle intervals between clicks differ by less than 5%. By chance: the same after the whales were swapped at random.
"""

import concurrent.futures
import csv
import io
import pathlib
import zlib

import numpy as np
from scipy import fft

import air_gun_beat as a

TABLE = pathlib.Path(__file__).with_name("long_recordings.csv")


def read(name):
    import soundfile

    return soundfile.read(io.BytesIO(a.fetch(name)), dtype="float32")


def level(x, rate, lo=2000, hi=3800):
    """Size of the analytic signal between lo and hi Hz, with a cosine taper over a tenth of the width at each side."""
    n = len(x)
    hz = fft.rfftfreq(n, 1 / rate)
    ramp = np.clip(np.minimum(hz - lo, hi - hz) / (0.1 * (hi - lo)), 0, 1)
    whole = np.zeros(n, complex)
    whole[: len(hz)] = 2 * fft.rfft(x - x.mean()) * (0.5 - 0.5 * np.cos(np.pi * ramp))
    return np.arange(n) / rate, np.abs(fft.ifft(whole))


def seed(name):
    return zlib.crc32(name.split("/")[-1].encode())


def middle(tc):
    return round(float(np.median(np.diff(tc))), 3)


def measure(row):
    x, rate = read(row["long"])
    found = a.find_whale(*a.clicks(*level(x[-62 * rate :], rate)), seed(row["long"]))
    short = a.measure(*read(row["short"]), 1.0, seed(row["short"]))[0]["tc"]
    return row | {"clicks_long": len(found[0]) if found else 0, "interval_long": middle(found[0]) if found else "", "interval_short": middle(short)}


if __name__ == "__main__":
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(measure, csv.DictReader(TABLE.open())))
    with TABLE.open("w", newline="") as f:
        table = csv.DictWriter(f, rows[0], lineterminator="\n")
        table.writeheader()
        table.writerows(rows)
    long, short = np.log([[float(r["interval_long"]), float(r["interval_short"])] for r in rows if r["clicks_long"]]).T
    rng = np.random.default_rng(1)
    chance = [np.sum(np.abs(long - rng.permutation(short)) < 0.05) for _ in range(10000)]
    print(f"A whale in {len(long)} of {len(rows)} long recordings, {np.sum(np.abs(long - short) < 0.05)} at the same pace as in the short one.")
    print(f"By chance {np.mean(chance):.1f}, and in 95% of the draws not more than {np.quantile(chance, 0.95):.0f}.")
