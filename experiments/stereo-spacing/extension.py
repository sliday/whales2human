"""Post-score diagnostics and the frozen second-file screen."""
import hashlib
import io
import runpy
import sys
import wave
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE/"score.py"))
check = runpy.run_path(str(HERE/"check.py"))
FS = 48000


def duplicates(first, second):
    buf = first.tobytes()
    hits = total = 0
    for s in second.reshape(-1, FS, 2):
        if np.all(s == s[0]):
            continue
        total += 1
        query = s.tobytes()
        i = buf.find(query)
        while i >= 0 and i % 4:
            i = buf.find(query, i+1)
        hits += i >= 0
    print("exact seconds", hits, "/", total)


def signature(data, rows):
    centres = {"L": set(), "H": set()}
    for key, t, _, age, a0, a, b0, b, _target in rows:
        centres[key].update([t, t-b, t-b-b0])
        centres["H" if key == "L" else "L"].update([t-age, t-age-a, t-age-a-a0])
    for key, times in centres.items():
        curves = []
        for t in sorted(times):
            x = data[t-48:t+912, 0].astype(float)
            x = np.diff(x, prepend=x[0])
            x -= x.mean()
            curves.append(np.correlate(x, x, "full")[959+96:959+481]/(x@x))
        print(key, len(times), "peak ms / amplitude, all odd even")
        for group in (curves, curves[::2], curves[1::2]):
            average = np.mean(group, axis=0)
            print("%.6f %.6f" % ((96+average.argmax())/48, average.max()))


def main(path):
    first = score["read"](path)
    with zipfile.ZipFile(path) as z:
        buf = z.read("webTutorialDataset/spermWhalesPlusSeismic.wav")
    assert hashlib.sha256(buf).hexdigest() == (
        "8a8f0579b04bdfea1e5707b34030e262283adc90444eeeb90d2ef6baa24c0f3e")
    with wave.open(io.BytesIO(buf)) as w:
        assert w.getparams()[:4] == (2, 2, FS, 13982966)
        second = np.frombuffer(w.readframes(291*FS), "<i2").reshape(-1, 2)
    duplicates(first, second)
    for start, end in [(0, 150), (150, 358)]:
        print("original", start, end)
        tr = score["detect"](first[start*FS:end*FS], .70)
        signature(first, score["events"](tr, start, end))
    for mode, threshold in [("primary", .70), ("strict", .80), ("offset", .70)]:
        print("seismic", mode)
        raw = second.copy()
        if mode == "offset":
            raw[1440:, 1] = second[:-1440, 1]
            raw[:1440, 1] = 0
        rows = score["events"](score["detect"](raw, threshold), 0, 291)
        if mode != "offset":
            score["results"](rows, mode == "primary")
            if mode == "primary" and any(r[-1] for r in rows):
                check["audit"](rows, raw)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
