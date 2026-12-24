"""Usage: python3 -I experiments/norway_beat_clicks.py DATA_DIR [--only DATE ...] [--mix] [--workers N] [--procs N]

Extract 3D tetrahedral click tables for the S09 WhaleSonic (Northern Norway, 2023-2024) replication of #1171
(side-by-side.md). Streams Rec-B (4 tetrahedral channels, 100 kHz, float32, GPS-locked <1 us UTC) directly from the
public ETH Zurich archive via HTTP byte-range reads on HDF5 chunks, keeping raw audio outside the repository.

Each output file DATA_DIR/S09K/{DATE}.npy is a float64 table with rows (time_s, d_B, d_C, d_Top) where time_s is the
sub-sample arrival time on Tetra-A (seconds from recording start) and (d_B, d_C, d_Top) are sub-sample cross-correlation
delays in samples (10 us) relative to Tetra-A.

With --mix, also writes DATA_DIR/S09K/mix/{DATE}-{LATER}.npy for LATER in (13, 17, 21, 25) minutes by summing the raw
4-channel waveforms of each minute with the same recording LATER minutes later and passing the sum through the identical
detector (the added-recording synthetic control of #1171).
"""

import argparse
import concurrent.futures
import hashlib
import http.client
import io
import multiprocessing
import ssl
import threading
import time
import zlib
from pathlib import Path

import h5py
import numpy as np
from scipy import ndimage, signal

HOST = "libdrive.ethz.ch"
PREFIX = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
CHANNELS = ("Tetra-A", "Tetra-B", "Tetra-C", "Tetra-Top")
HZ = 100_000
LATER = (13, 17, 21, 25)

# Official ETH Zurich SHA256SUMS.txt hashes for each HDF5 archive file.
ENCOUNTERS = {
    "2023-12-15": (
        "2023-12-15--21-24-43--00-50-34.hdf5",
        "B",
        "c8599ac13e059055517d1f7d2928ae7d2514a901b1b86f5c6c98ce4d0c11d9c2",
    ),
    "2023-12-01": (
        "2023-12-01--01-20-59--02-08-58.hdf5",
        "B",
        "547f5a55ebd783377e9fbc0e52e5f0576d2d812408b00d9a9316cc59f7a01e39",
    ),
    "2023-12-19": (
        "2023-12-19--21-55-13--01-42-19.hdf5",
        "B",
        "7b5d85bd830bd8f319fc897bfac1aa5ef3e458f15f73628a507adff4d34ce254",
    ),
    "2023-12-24": (
        "2023-12-24--23-05-40--01-02-52.hdf5",
        "B",
        "961e0fc0b51db784d8988dc7193167dcbb6abd21d70125c501f79778d0785eaf",
    ),
    "2023-12-29": (
        "2023-12-29--17-12-53--01-55-12.hdf5",
        "B",
        "98d05915c2fcf7a8b3009b1f43d43b21946e02bae41fc8f48a12221f4fa289a0",
    ),
    "2024-01-01": (
        "2024-01-01--19-25-53--01-14-21.hdf5",
        "B",
        "43a0bd21351d371f55c542784fa8751b903903f6f0a19852a9039049d739b671",
    ),
    "2024-01-11": (
        "2024-01-11--08-00-48--04-35-27.hdf5",
        "B",
        "862dba21b0255a67903fda393c3476dba6085be47cfb3baa6aaa453fe20adbc9",
    ),
}

# Frozen detector constants (fixed on 2023-12-15 development encounter before touching held-out audio).
SOS_BP = signal.butter(4, (3000, 18000), "bandpass", fs=HZ, output="sos")
SOS_HI = signal.butter(4, (20000, 45000), "bandpass", fs=HZ, output="sos")
SNR_THRESH = 3.5
CORR_THRESH = 0.60
HI_MAX = 0.35
NORM_RANGE = (15.5, 22.5)  # samples; physical 0.5 m tetrahedral norm is ~19.0 samples at 100 kHz

_TLS = threading.local()
_SSL_CTX = ssl.create_default_context()


def fetch_range(url_path, start, end):
    """Fetch byte range [start, end] inclusive over a thread-local keep-alive HTTPS connection."""
    for attempt in range(5):
        conn = getattr(_TLS, "conn", None)
        try:
            if conn is None:
                conn = http.client.HTTPSConnection(HOST, 443, timeout=60, context=_SSL_CTX)
                _TLS.conn = conn
            conn.request("GET", url_path, headers={"Range": f"bytes={start}-{end}", "Connection": "keep-alive"})
            resp = conn.getresponse()
            data = resp.read()
            if resp.status == 206 and len(data) == end - start + 1:
                cr = resp.getheader("Content-Range", "")
                total = int(cr.split("/")[-1]) if "/" in cr else 0
                return data, total
            conn.close()
            _TLS.conn = None
        except Exception:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
            _TLS.conn = None
            if attempt == 4:
                raise
            time.sleep(0.5 * (attempt + 1))
    raise OSError(f"Failed byte range {start}-{end} for {url_path}")


class KeepAliveArchive(io.RawIOBase):
    """Seekable read-only HTTP range view of a remote HDF5 file for h5py metadata traversal."""

    BLOCK = 262144

    def __init__(self, filename):
        self.path = PREFIX + filename
        self.pos = 0
        self.fetches = 1
        data, total = fetch_range(self.path, 0, self.BLOCK - 1)
        self.size = total
        self.cache = {0: data}

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf):
        start, stop = self.pos, min(self.pos + len(buf), self.size)
        if start >= stop:
            return 0
        while self.pos < stop:
            base = (self.pos // self.BLOCK) * self.BLOCK
            if base not in self.cache:
                end = min(base + self.BLOCK, self.size) - 1
                self.cache[base], _ = fetch_range(self.path, base, end)
                self.fetches += 1
            piece = self.cache[base][self.pos - base : stop - base]
            i = self.pos - start
            buf[i : i + len(piece)] = piece
            self.pos += len(piece)
        return stop - start


def get_chunk_plan(filename, buoy):
    """Read HDF5 chunk offsets/sizes and filter metadata once for all 4 tetrahedral channels."""
    t0 = time.time()
    arch = KeepAliveArchive(filename)
    with h5py.File(arch, "r") as f:
        g = f[f"recorders/Rec-{buoy}/channels"]
        n_sec = min(g[c].shape[0] for c in CHANNELS) // HZ
        plan = []
        for c in CHANNELS:
            ds = g[c]
            if ds.chunks != (HZ,) or ds.dtype != np.float32:
                raise ValueError(f"Unexpected HDF5 layout on {filename}/{c}: {ds.chunks}, {ds.dtype}")
            comp, shuffled = ds.compression, bool(ds.shuffle)
            n_ch = ds.id.get_num_chunks()
            ch_map = {}
            for idx in range(n_ch):
                info = ds.id.get_chunk_info(idx)
                s = info.chunk_offset[0] // HZ
                if s < n_sec:
                    ch_map[s] = (info.byte_offset, info.size, info.filter_mask)
            plan.append((c, comp, shuffled, [ch_map.get(s) for s in range(n_sec)]))
    print(f"  {filename}: {n_sec}s ({n_sec / 60:.1f} min), plan in {time.time() - t0:.1f}s ({arch.fetches} reads)", flush=True)
    return n_sec, plan


def decode_chunk(raw, comp, shuffled, fmask):
    if comp == "gzip" and fmask == 0:
        raw = zlib.decompress(raw)
    elif comp is not None and fmask == 0:
        raise ValueError(f"Unsupported HDF5 compression: {comp}")
    if shuffled:
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(4, -1).T.copy().view("<f4").ravel()
    else:
        arr = np.frombuffer(raw, dtype="<f4")
    if len(arr) != HZ:
        raise ValueError(f"Unexpected chunk length {len(arr)}")
    return arr


def fetch_seconds(url_path, plan, sec_start, sec_end):
    """Fetch raw 4-channel float32 audio for [sec_start, sec_end) in coalesced HTTP byte-range requests."""
    items = []
    for ci, (_, comp, shuffled, ch_chunks) in enumerate(plan):
        for s in range(sec_start, sec_end):
            ent = ch_chunks[s]
            if ent is not None:
                off, sz, fm = ent
                items.append((off, off + sz - 1, ci, s - sec_start, comp, shuffled, fm))
    items.sort()
    spans = []
    for it in items:
        off, end = it[0], it[1]
        if spans and off - spans[-1][1] <= 131072 and end - spans[-1][0] <= 16 * 1024 * 1024:
            spans[-1][1] = max(spans[-1][1], end)
            spans[-1][2].append(it)
        else:
            spans.append([off, end, [it]])
    out = np.zeros((4, (sec_end - sec_start) * HZ), dtype=np.float32)
    for sp_start, sp_end, sp_items in spans:
        buf, _ = fetch_range(url_path, sp_start, sp_end)
        for off, end, ci, rel_s, comp, shuffled, fm in sp_items:
            raw = buf[off - sp_start : end - sp_start + 1]
            out[ci, rel_s * HZ : (rel_s + 1) * HZ] = decode_chunk(raw, comp, shuffled, fm)
    return out


def detect_window(x, t_offset, keep_start, keep_end):
    """Detect coherent sperm whale clicks in a 4-channel 100 kHz audio block."""
    xf = signal.sosfilt(SOS_BP, x, axis=1)
    xh = signal.sosfilt(SOS_HI, x[0])
    rms = np.sqrt(np.maximum(ndimage.uniform_filter1d(xf[0] ** 2, 30), 0.0))
    step = 10000  # 0.1 s step, 1.0 s running median background
    nb = len(rms) // step
    bmed = np.median(rms[: nb * step].reshape(nb, step), axis=1)
    bg = ndimage.median_filter(bmed, size=10, mode="nearest")
    bg_idx = np.clip(np.arange(len(rms)) // step, 0, nb - 1)
    peaks = np.flatnonzero(rms == ndimage.maximum_filter1d(rms, 1001))  # 10 ms local peak
    lo_i = max(200, int(round(keep_start * HZ)))
    hi_i = min(len(rms) - 200, int(round(keep_end * HZ)))
    peaks = peaks[(peaks >= lo_i) & (peaks < hi_i)]
    snrs = rms[peaks] / np.maximum(bg[bg_idx[peaks]], 1e-12)
    peaks = peaks[snrs >= SNR_THRESH]
    rows = []
    for idx in peaks:
        i = int(idx)
        e_lo = float(np.dot(xf[0, i - 100 : i + 100], xf[0, i - 100 : i + 100]))
        e_hi = float(np.dot(xh[i - 100 : i + 100], xh[i - 100 : i + 100]))
        if e_hi / max(e_lo + e_hi, 1e-12) > HI_MAX:
            continue
        ref = xf[0, i - 120 : i + 120]
        nref = float(np.linalg.norm(ref))
        if nref <= 0.0:
            continue
        delays = [0.0]
        ok = True
        for ch in xf[1:]:
            w = ch[i - 152 : i + 152]
            cc = np.correlate(w, ref, mode="valid")
            k = int(np.argmax(cc))
            nw = float(np.linalg.norm(w[k : k + 240]))
            if float(cc[k] / max(nref * nw, 1e-12)) < CORR_THRESH:
                ok = False
                break
            if 0 < k < len(cc) - 1:
                y0, y1, y2 = float(cc[k - 1]), float(cc[k]), float(cc[k + 1])
                den = y0 - 2.0 * y1 + y2
                dk = float(np.clip(0.5 * (y0 - y2) / den, -0.5, 0.5)) if abs(den) > 1e-12 else 0.0
            else:
                dk = 0.0
            delays.append((k + dk) - 32.0)
        if not ok:
            continue
        v = np.array(delays) - np.mean(delays)
        vnorm = float(np.linalg.norm(v))
        if not (NORM_RANGE[0] <= vnorm <= NORM_RANGE[1]):
            continue
        y0 = float(np.log(max(rms[i - 1], 1e-12)))
        y1 = float(np.log(max(rms[i], 1e-12)))
        y2 = float(np.log(max(rms[i + 1], 1e-12)))
        den = y0 - 2.0 * y1 + y2
        dt = float(np.clip(0.5 * (y0 - y2) / den, -0.5, 0.5)) if abs(den) > 1e-12 else 0.0
        rows.append((t_offset + (i + dt) / HZ, delays[1], delays[2], delays[3]))
    return np.array(rows, dtype=np.float64) if rows else np.empty((0, 4), dtype=np.float64)


def _detect_job(args):
    return detect_window(*args)


def extract_encounter(data_dir, date, make_mix=False, workers=8, procs=8):
    """Stream one encounter in 60-s minutes (with 2-s pad), saving S09K/{date}.npy and optional mix tables."""
    filename, buoy, _ = ENCOUNTERS[date]
    out_dir = data_dir / "S09K"
    out_dir.mkdir(parents=True, exist_ok=True)
    mix_dir = out_dir / "mix"
    if make_mix:
        mix_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{date}.npy"
    mix_paths = {L: mix_dir / f"{date}-{L}.npy" for L in LATER}
    if out_path.exists() and (not make_mix or all(p.exists() for p in mix_paths.values())):
        print(f"Skipping {date} (already extracted)", flush=True)
        return

    t0 = time.time()
    n_sec, plan = get_chunk_plan(filename, buoy)
    n_min = n_sec // 60  # whole minutes
    url_path = PREFIX + filename
    pad = 2

    # Fetch raw minutes in parallel batches and maintain a rolling buffer of 26 minutes for --mix.
    real_parts = []
    mix_parts = {L: [] for L in LATER}
    buf = {}  # minute m -> (f0, x_array) where x covers [max(0, 60m-2), min(n_sec, 60(m+1)+2))
    batch_size = max(workers, 8)
    max_later = max(LATER) if make_mix else 0

    def fetch_min(m):
        s0, s1 = 60 * m, 60 * (m + 1)
        f0, f1 = max(0, s0 - pad), min(n_sec, s1 + pad)
        return m, f0, fetch_seconds(url_path, plan, f0, f1)

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as net_ex, multiprocessing.get_context("fork").Pool(
        procs
    ) as cpu_pool:
        for b0 in range(0, n_min, batch_size):
            b1 = min(n_min, b0 + batch_size)
            fetched = list(net_ex.map(fetch_min, range(b0, b1)))
            for m, f0, x in fetched:
                buf[m] = (f0, x)
            # Detect real clicks for this batch
            real_jobs = [(buf[m][1], buf[m][0], 60 * m - buf[m][0], 60 * (m + 1) - buf[m][0]) for m in range(b0, b1)]
            real_parts.extend(cpu_pool.map(_detect_job, real_jobs))
            # Detect mixed clicks for any earlier minute m_early whose partner m_late = m_early + L is now in buf
            if make_mix:
                mix_jobs = []
                mix_meta = []
                for L in LATER:
                    for m_late in range(b0, b1):
                        m_early = m_late - L
                        if m_early < 0:
                            continue
                        f0_e, x_e = buf[m_early]
                        f0_l, x_l = buf[m_late]
                        # Align on common padded window around [60*m_early, 60*(m_early+1))
                        s0_e, s1_e = 60 * m_early, 60 * (m_early + 1)
                        s0_l, s1_l = 60 * m_late, 60 * (m_late + 1)
                        p_lo = min(s0_e - f0_e, s0_l - f0_l)
                        p_hi = min(f0_e + x_e.shape[1] // HZ - s1_e, f0_l + x_l.shape[1] // HZ - s1_l)
                        e_i0 = (s0_e - p_lo - f0_e) * HZ
                        e_i1 = (s1_e + p_hi - f0_e) * HZ
                        l_i0 = (s0_l - p_lo - f0_l) * HZ
                        l_i1 = (s1_l + p_hi - f0_l) * HZ
                        x_sum = x_e[:, e_i0:e_i1] + x_l[:, l_i0:l_i1]
                        mix_jobs.append((x_sum, s0_e - p_lo, p_lo, 60 + p_lo))
                        mix_meta.append(L)
                if mix_jobs:
                    res = cpu_pool.map(_detect_job, mix_jobs)
                    for L, arr in zip(mix_meta, res, strict=True):
                        mix_parts[L].append(arr)
            # Evict buffer entries no longer needed
            keep_from = (b1 - 1) - max_later
            for old_m in [k for k in buf if k < keep_from]:
                del buf[old_m]
            if b1 % 24 == 0 or b1 == n_min:
                print(f"  {date}: {b1}/{n_min} min ({time.time() - t0:.1f}s)", flush=True)

    real_all = np.concatenate(real_parts, axis=0) if real_parts else np.empty((0, 4), dtype=np.float64)
    real_all = real_all[np.argsort(real_all[:, 0], kind="stable")]
    np.save(out_path, real_all)
    print(f"{hashlib.sha256(out_path.read_bytes()).hexdigest()}  {out_path.name}  {len(real_all)} clicks", flush=True)
    if make_mix:
        for L in LATER:
            arr = np.concatenate(mix_parts[L], axis=0) if mix_parts[L] else np.empty((0, 4), dtype=np.float64)
            arr = arr[np.argsort(arr[:, 0], kind="stable")]
            np.save(mix_paths[L], arr)
            print(f"{hashlib.sha256(mix_paths[L].read_bytes()).hexdigest()}  mix/{mix_paths[L].name}  {len(arr)} clicks", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--only", nargs="+", default=list(ENCOUNTERS), metavar="DATE")
    ap.add_argument("--mix", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--procs", type=int, default=8)
    args = ap.parse_args()
    for date in args.only:
        if date not in ENCOUNTERS:
            raise SystemExit(f"Unknown date {date}; choose from {', '.join(ENCOUNTERS)}")
        extract_encounter(args.data, date, make_mix=args.mix, workers=args.workers, procs=args.procs)


if __name__ == "__main__":
    main()
