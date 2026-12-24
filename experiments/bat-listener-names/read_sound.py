"""Read the front of each chosen recording by range request and keep sound measures only.

For every recording: up to 200 ms of voice (the voice times of FileInfo.csv) and as many
frames of the background before the first voice. 20 ms Hann frames every 5 ms, 8192-point
spectrum, 96 mel filters from 1 to 125 kHz, log, cosine transform, 64 coefficients.
The archives are zip files with LZMA; decompression stops when the needed samples are out.

usage: python3 -I read_sound.py SELECTION.csv ZIPDIR.json OUT.npz
"""
import csv, json, lzma, struct, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SR, WIN, HOP, NFFT = 250000, 5000, 1250, 8192
VOICE, MARGIN = 50000, 1250
sel, zipdir, out = sys.argv[1:]
z = json.load(open(zipdir)); url = {k: v["url"] for k, v in z.items()}
entry = {(k, e[0]): e for k, v in z.items() for e in v["entries"]}
rows = list(csv.DictReader(open(sel)))
total = [0]; lock = threading.Lock()


def mel_bank():
    m = lambda f: 2595 * np.log10(1 + f / 700.0)
    e = 700 * (10 ** (np.linspace(m(1000.0), m(125000.0), 98) / 2595) - 1)
    f = np.fft.rfftfreq(NFFT, 1 / SR); B = np.zeros((96, len(f)))
    for i in range(96):
        a, b, c = e[i:i + 3]
        B[i] = np.clip(np.minimum((f - a) / (b - a), (c - f) / (c - b)), 0, None)
    return B


BANK = mel_bank()
k = np.arange(96); DCT = np.array([np.cos(np.pi * q * (2 * k + 1) / 192) for q in range(64)]) * np.sqrt(2 / 96); DCT[0] /= np.sqrt(2)
HANN = np.hanning(WIN)


def fetch(u, a, b):
    for i in range(6):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={"Range": f"bytes={a}-{b}"}), timeout=60).read()
            with lock: total[0] += len(d)
            return d
        except Exception as e:
            err = e; time.sleep(5 + 10 * i)
    raise err


def samples(row, by):
    en = entry[(row["folder"], row["name"])]; n = min(int(row["need"]), en[3])
    d = fetch(url[row["folder"]], en[4], en[4] + 30 + len(row["name"]) + int(0.85 * by))
    assert d[:4] == b"PK\3\4"
    nl, xl = struct.unpack("<HH", d[26:30]); p = 30 + nl + xl
    ps = struct.unpack("<H", d[p + 2:p + 4])[0]; pr = d[p + 4]; ds = struct.unpack("<I", d[p + 5:p + 9])[0]
    f = [dict(id=lzma.FILTER_LZMA1, dict_size=ds, lc=pr % 9, lp=pr // 9 % 5, pb=pr // 45)]
    dec = lzma.LZMADecompressor(format=lzma.FORMAT_RAW, filters=f)
    raw = dec.decompress(d[p + 4 + ps:], max_length=n); at = en[4] + len(d); stop = en[4] + p + en[2]
    while len(raw) < n and at < stop and not dec.eof:      # not enough yet: read on
        d = fetch(url[row["folder"]], at, min(at + 15000, stop) - 1); at += len(d)
        raw += dec.decompress(d, max_length=n - len(raw))
    i = raw.find(b"data"); ch, sr = struct.unpack("<HI", raw[22:28]); bits = struct.unpack("<H", raw[34:36])[0]
    assert raw[:4] == b"RIFF" and (ch, sr, bits) == (1, SR, 16) and 0 < i < 60
    raw = raw[i + 8:]
    return np.frombuffer(raw[:len(raw) // 2 * 2], "<i2").astype(np.float32)


def mfcc(x, starts):
    if not len(starts): return np.zeros((0, 64), np.float32)
    F = np.stack([x[s:s + WIN] for s in starts]); F = F - F.mean(1, keepdims=True)
    P = np.abs(np.fft.rfft(F * HANN, NFFT, axis=1)) ** 2
    return (np.log(P @ BANK.T + 1.0) @ DCT.T).astype(np.float32)


def one(i):
    r = rows[i]; v = list(map(int, r["voice"].split())); by = int(r["bytes"]); en = entry[(r["folder"], r["name"])]
    want = (int(r["need"]) - 64) // 2
    x = samples(r, by)
    st, s = [], 0
    for q in range(0, len(v) - 1, 2):
        g = min(v[q + 1] - v[q], VOICE - s); a, b = v[q], min(v[q] + g, len(x)); s += g
        w = list(range(a, b - WIN + 1, HOP)) or [max(0, min((a + b) // 2 - WIN // 2, len(x) - WIN))]
        st += w
        if s >= VOICE: break
    bg = list(range(max(0, v[0] - MARGIN - VOICE), v[0] - MARGIN - WIN + 1, HOP))[-len(st):]
    return mfcc(x, st), mfcc(x, bg), len(x) >= want


res = [None] * len(rows); bad = []; t0 = time.time()
def job(i):
    try: res[i] = one(i)
    except Exception as e: bad.append((rows[i]["file_id"], repr(e)[:100]))
    if i % 200 == 0: print(i, round(total[0] / 1e6, 1), "MB", round(time.time() - t0), "s", len(bad), "failed", flush=True)
with ThreadPoolExecutor(4) as p: list(p.map(job, range(len(rows))))
got = [i for i in range(len(rows)) if res[i] is not None]
np.savez_compressed(out, file_id=np.array([int(rows[i]["file_id"]) for i in got]),
    nv=np.array([len(res[i][0]) for i in got]), nb=np.array([len(res[i][1]) for i in got]),
    V=np.concatenate([res[i][0] for i in got]), B=np.concatenate([res[i][1] for i in got]))
print("read", len(got), "of", len(rows), "failed", bad[:5], "short", sum(not res[i][2] for i in got), "MB", round(total[0] / 1e6, 1))
