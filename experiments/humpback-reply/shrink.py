"""Released call sounds (192 kHz wav, 4.6 GB unpacked) -> one small file per tag.

python3 -I shrink.py WAV_FOLDER OUT_FOLDER
Keeps 0 to 2 kHz at 4 kHz sampling. The key is start and duration as in the file name.
"""
import glob
import os
import sys
import wave

import numpy as np

src, dst = sys.argv[1:3]
os.makedirs(dst, exist_ok=True)
groups = {}
for p in sorted(glob.glob(os.path.join(src, "**", "*.wav"), recursive=True)):
    s = os.path.basename(p).split("_")
    if s[0].startswith("mn"):
        groups.setdefault(s[0] + "_" + s[1], {})["%.1f_%.1f" % (float(s[2]), float(s[3]))] = p
for tag, files in groups.items():
    out = {}
    for key, p in files.items():
        w = wave.open(p)
        q = w.getframerate() // 4000
        assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == q * 4000
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 2 ** 15
        n = len(x) // q
        out[key] = (np.fft.irfft(np.fft.rfft(x)[:n // 2 + 1], n) / q).astype("f4")
    np.savez(os.path.join(dst, tag + ".npz"), **out)
    print(tag, len(out), flush=True)
