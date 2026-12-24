"""Only input reading is shared between the two opening searches."""
import hashlib
import runpy
import wave
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RATES = {"S04": 60000, "Remote": 96000}
PINS = {
    "s04_biff.py": "0ed9c3354d0ddb6d7359bc5d4e776a798de44ea8281caf084a098401e3d459b0",
    "inputs.sha256": "6669ad80142cec467dc2a51f1e66f4121cc177c2f696edfbd5130e50f9fabbbb",
    "may-audio.sha256": "79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86",
    "paired-opening.sha256": "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a",
}
for name, pin in PINS.items():
    if hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != pin:
        raise ValueError(f"Changed input reader or manifest: {name}")
read = runpy.run_path(str(ROOT / "s04_biff.py"))["read_first_sheet"]


def sheets(data, panel):
    """Verify all original files. Keep physical line numbers, never execute macros."""
    names = []
    manifests = ("inputs.sha256", "may-audio.sha256") if panel == "S04" else ("paired-opening.sha256",)
    for file in manifests:
        for line in (ROOT / file).read_text().splitlines():
            if not line.strip():
                continue
            expected, location = line.split()
            if not location.startswith(panel + "/"):
                continue
            path = data / location
            with path.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                    raise ValueError(f"Wrong original: {location}")
            if path.suffix == ".xls":
                names.append(path.stem)
    if len(names) != (27 if panel == "S04" else 33):
        raise ValueError("Unexpected panel size")
    tables = {}
    for stem in sorted(names):
        values = defaultdict(list)
        cells = read(data / panel / (stem + ".xls"))
        for (r, c), value in sorted(cells.items()):
            if panel == "S04" and (r == 0 or c < 4):
                continue
            if value not in (None, ""):
                values[r+1].append(round(float(value)*RATES[panel]))
        tables[stem] = {i: tuple(t) for i, t in values.items() if len(t) >= 2}
    return tables


def pcm(data, panel, stem):
    """For May, also check every decoded sample against FLAC STREAMINFO."""
    may = panel == "S04"
    folder = data / panel
    with wave.open(str(folder / (stem + (".wav" if may else ".WAV"))), "rb") as w:
        channels = w.getnchannels()
        if (channels != (2 if stem == "CETI22-027" else 1) or w.getsampwidth() != 2
                or w.getframerate() != RATES[panel] or w.getcomptype() != "NONE"):
            raise ValueError(f"Unexpected PCM format: {stem}")
        raw = w.readframes(w.getnframes())
        if len(raw) != 2*channels*w.getnframes():
            raise ValueError(f"Truncated PCM: {stem}")
    if may:
        with (folder / (stem + ".flac")).open("rb") as f:
            header = f.read(42)
        info = int.from_bytes(header[18:26], "big")
        # Mono, signed 16-bit, 60 kHz, unaltered sample count and byte stream.
        if (header[:4] != b"fLaC" or header[4] & 127 or info >> 44 != 60000
                or (info >> 36) & 255 != 15 or info % (1 << 36) != len(raw)//2
                or hashlib.md5(raw, usedforsecurity=False).digest() != header[26:42]):
            raise ValueError(f"Not a lossless decode of {stem}")
    return np.frombuffer(raw, dtype="<i2").reshape(-1, channels)
