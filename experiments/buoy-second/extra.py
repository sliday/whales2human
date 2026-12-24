"""Post-score extension of #1878 to every HAT file in #1152."""
import csv
import hashlib
import sys
from datetime import date
from pathlib import Path

import numpy as np
import soundfile as sf


def score(path):
    # Same 180 full seconds and earliest maximum as the original file rule.
    peaks = []
    with sf.SoundFile(path) as stream:
        if (stream.samplerate, stream.channels) != (16000, 4):
            raise ValueError(f"Unexpected recording format in {path.name}")
        if stream.frames < 190 * 16000:
            return None
        stream.seek(10 * 16000)
        for _ in range(180):
            second = stream.read(16000, dtype="float64")
            if len(second) != 16000:
                return None
            power = np.square(np.diff(second, axis=0)).sum(axis=1)
            peaks.append((int(power.argmax()) + 1) // 160)

    def inside(peak, center):
        return (peak - center) % 100 in (99, 0, 1)

    phase = max(range(100), key=lambda k: sum(inside(p, k) for p in peaks[:60]))
    fixed = sum(inside(p, phase) for p in peaks[60:])
    # The first evaluation second is already one bin later in the decoy.
    drift = sum(inside(p, phase + t) for t, p in enumerate(peaks[60:], 1))
    return phase, fixed, drift


def main(audio, inventory):
    hashes = (inventory / "audio.sha256").read_text().splitlines()
    pinned = {name: sha for sha, name in map(str.split, hashes)}
    with (inventory / "files.csv").open(newline="") as f:
        rows = [row for row in csv.DictReader(f) if row["site"] == "HAT"]
    days = {date.fromisoformat(row["date"]) for row in rows}
    if len(rows) != 15 or len(days) != 15:
        raise ValueError("Expected the 15 distinct HAT file dates from #1152")

    passed = short = 0
    print("| HAT file stem | Phase | Fixed | Drift | Pass |")
    print("| --- | ---: | ---: | ---: | --- |")
    for row in sorted(rows, key=lambda r: r["date"]):
        path = audio / Path(row["path"]).name
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if digest != pinned[path.name] or path.stat().st_size != int(row["size"]):
            raise ValueError(f"File mismatch for {path.name}")
        result = score(path)
        if result is None:
            print(f"| {path.stem} | — | — | — | short |")
            short += 1
            continue
        phase, fixed, drift = result
        hit = fixed >= 24 and fixed - drift >= 12
        passed += hit
        print(f"| {path.stem} | {phase} | {fixed} | {drift} | {'yes' if hit else 'no'} |")
    print(f"\nOf {len(rows)} HAT files on distinct dates, {passed} pass, {len(rows)-short-passed} fail and {short} are short.")


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "adeon-onsets"
    main(Path(sys.argv[1]), folder if len(sys.argv) == 2 else Path(sys.argv[2]))
