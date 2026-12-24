"""One phase estimate per recording, evaluated on the following 120 seconds."""
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf


def score(path):
    data, rate = sf.read(path, start=160000, frames=180*16000)
    assert rate == 16000 and data.shape[1] == 4
    if len(data) != 180*16000:
        return None
    # Work in blocks to limit peak memory use.
    bins = []
    for w in data.reshape(180, 16000, 4):
        delta = np.diff(w, axis=0)
        bins.append((np.argmax((delta**2).sum(1))+1)//160)
    counts = np.bincount(bins[:60], minlength=100)
    gate = np.argmax(counts + np.roll(counts, 1) + np.roll(counts, -1))
    phases = np.array(bins[60:]) - gate
    fixed = (phases+1) % 100 < 3
    drift = (phases-np.arange(120)) % 100 < 3
    return int(gate), int(fixed.sum()), int(drift.sum())


def main():
    manifest = Path(__file__).resolve().parents[1] / "adeon-onsets/audio.sha256"
    names = ("495.20200929T224101 495.20201211T044101 510.20190328T134139 "
             "510.20190524T234139 510.20200413T024211 384.20181208T210618 "
             "384.20191028T180618 384.20191028T184618 504.20190715T155454 "
             "705.20200322T043958 705.20200706T055956").split()
    shas = {f: h for h, f in map(str.split, manifest.read_text().splitlines())}
    rates = defaultdict(list)
    for key in names:
        name = "AMAR"+key+"Z.flac"
        p = Path(sys.argv[1], name)
        with p.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != shas[name]:
                raise ValueError(name)
        answer = score(p)
        if answer is None:
            print(name, "short")
            continue
        phase, fixed, drift = answer
        hit = int(fixed >= 24 and fixed-drift >= 12)
        site = "flag" if key[:3] in ("495", "510") else "comparison"
        rates[site, key[4:12]].append(hit)
        print(name, site, "phase", phase, "fixed", fixed, "drift", drift, "hit", hit)
    for site in ("flag", "comparison"):
        grouped = [np.mean(items) for (s, _), items in rates.items() if s == site]
        print(site, "dates", len(grouped), "mean", np.mean(grouped))
        print("omit one date", [np.delete(grouped, i).mean() for i in range(len(grouped))])


if __name__ == "__main__":
    main()
