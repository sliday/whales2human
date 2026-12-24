#!/usr/bin/env python3
"""Fetch frozen 240 s slices of 19 blind S09 WhaleSonic 100 kHz recordings via HTTP range reads.

Downloads ONLY the frozen 240 s slice per date into an external directory outside the repo:
  - All 4 tetrahedral channels (`Tetra-Top`, `Tetra-A`, `Tetra-B`, `Tetra-C`) of `ref_buoy`
    (first operational buoy in priority order B, C, A, D with all 4 finite non-zero channels),
  - `Tetra-Top` of all remaining operational buoys (for cross-buoy tests and 4-buoy 3D range),
  - Per-second buoy GPS/Cartesian tracks `x, y, z`, `array_depth_m`, and channel sensitivities.

Supports `--sha256` verification of extracted slices and `--write-sha256` on first acquisition.
Adapted from `experiments/lead_download.py` (`Archive` HTTP-range reader).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import io
import json
import pathlib
import subprocess
import time

import h5py
import numpy as np

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
BLOCK = 262144
FS = 100000
TETRA_CHS = ("Tetra-Top", "Tetra-A", "Tetra-B", "Tetra-C")
BUOY_PRIORITY = ("B", "C", "A", "D")

# Frozen 19-date blind evaluation manifest from experiments/s09-wideband-hear-plan.md (commit 304c3147b)
# Tuple: (date_utc, hdf5_filename, start_s, len_s, official_hdf5_sha256)
BLIND_MANIFEST = [
    ("2023-11-30", "2023-11-30--04-00-37--00-40-15.hdf5", 60, 240, "3f985869e9f75ded477e5131ff8360eb1fbc9abc161cb41e4451c094fa3a28e9"),
    ("2023-12-01", "2023-12-01--01-20-59--02-08-58.hdf5", 1500, 240, "547f5a55ebd783377e9fbc0e52e5f0576d2d812408b00d9a9316cc59f7a01e39"),
    ("2023-12-03", "2023-12-03--02-12-21--01-19-42.hdf5", 120, 240, "cb317a2f567490789f0482ba2c2a6ad11db1d53694095b735b1e6bc85ff817f7"),
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 2760, 240, "667c83d512c1d13a89de56d96d975b022f1c7c96ea26ea8b5a61201393d514d1"),
    ("2023-12-11", "2023-12-11--22-17-30--02-03-33.hdf5", 5460, 240, "ce55601a699404745fd34ce4908b5803422a4af863aef4567331db5280ae40a0"),
    ("2023-12-14", "2023-12-14--01-07-10--00-45-50.hdf5", 120, 240, "ed1d05b6e28d2e0e3adcc40fbe7047c39d24914487a919c971122f41ecf07370"),
    ("2023-12-18", "2023-12-18--23-53-51--00-15-28.hdf5", 60, 240, "34ce9e57700f5c3a3d6fa50dfb06e3a3b63291c9931ae3953c04458776e49c20"),
    ("2023-12-19", "2023-12-19--21-55-13--01-42-19.hdf5", 600, 240, "7b5d85bd830bd8f319fc897bfac1aa5ef3e458f15f73628a507adff4d34ce254"),
    ("2023-12-22", "2023-12-22--10-14-30--00-26-35.hdf5", 60, 240, "8153046229340498a41cf24ae56226b8f702c393fca58c5b9c4023bf0782a83d"),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 2400, 240, "961e0fc0b51db784d8988dc7193167dcbb6abd21d70125c501f79778d0785eaf"),
    ("2023-12-28", "2023-12-28--17-08-10--01-16-10.hdf5", 60, 240, "6502d9f48d2beeaf44535db137bf19bf8de6a7503053cd95c7f2d9b08f6c58ca"),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 120, 240, "98d05915c2fcf7a8b3009b1f43d43b21946e02bae41fc8f48a12221f4fa289a0"),
    ("2024-01-01", "2024-01-01--17-01-42--00-25-39.hdf5", 120, 240, "8199b25415762b04c4ab6a07fdb3d7dcfaffe5590148326f75ed417ca50ab2b0"),
    ("2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 660, 240, "4b3cdc976c4c9f83cc0bb6ebad4c5b9fcbf97b8a536cc4a4817cd00485c0d8bf"),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 120, 240, "9a33db74b2b6455d35e7f2d71337a4dfe17a89452cc2ff1345ff216d8f2f8576"),
    ("2024-01-05", "2024-01-05--11-30-00--01-15-50.hdf5", 780, 240, "84c5292edd68dd9ca095d1fb91236b1a57ab461ba1370a27b9b81e01b592e384"),
    ("2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 120, 240, "5777f32030273a95d9631b4210a69640755e1bcf39cbb2614e2204c1365ae258"),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 600, 240, "862dba21b0255a67903fda393c3476dba6085be47cfb3baa6aaa453fe20adbc9"),
    ("2024-01-12", "2024-01-12--09-40-29--01-18-54.hdf5", 3900, 240, "a454c91ec2011d9cf42cca7bec2c8620e5e3f9419d43310d5c843bd97d3cd170"),
]


class Archive(io.RawIOBase):
    """Seekable HTTP range reader for ETH WhaleSonic HDF5 recordings."""

    def __init__(self, filename: str):
        self.url = URL + filename
        self.pos = self.size = 0
        self.cache = {0: self.fetch(0, BLOCK)}
        self.audio: list[tuple[int, bytes]] = []

    def fetch(self, pos: int, size: int) -> bytes:
        end = pos + size - 1
        raw = subprocess.check_output(
            [
                "curl", "-fsSL", "--retry", "4", "--retry-delay", "2",
                "--max-time", "240", "--range", f"{pos}-{end}",
                "--dump-header", "-", self.url,
            ]
        )
        headers, data = raw[:-size].lower().splitlines(), raw[-size:]
        prefix = f"content-range: bytes {pos}-{end}/".encode()
        matches = [line for line in headers if line.startswith(prefix)]
        if len(matches) != 1 or len(data) != size:
            raise OSError(f"Range fetch mismatch on {self.url} [{pos}-{end}]")
        self.size = int(matches[0][len(prefix):])
        return data

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf) -> int:
        start, stop = self.pos, min(self.pos + len(buf), self.size)
        if start >= stop:
            return 0
        for offset, data in self.audio:
            if offset <= start and stop <= offset + len(data):
                buf[: stop - start] = data[start - offset : stop - offset]
                self.pos = stop
                return stop - start
        while self.pos < stop:
            base = self.pos // BLOCK * BLOCK
            if base not in self.cache:
                self.cache[base] = self.fetch(base, min(BLOCK, self.size - base))
            piece = self.cache[base][self.pos - base : stop - base]
            i = self.pos - start
            buf[i : i + len(piece)] = piece
            self.pos += len(piece)
        return stop - start

    def piece(self, channel, start_s: int, len_s: int) -> np.ndarray:
        chunks = []
        for j in range(start_s, start_s + len_s):
            info = channel.id.get_chunk_info_by_coord((j * FS,))
            p = info.byte_offset
            chunks.append((p, p + info.size))
        spans = []
        for left, right in sorted(chunks):
            if spans and left - spans[-1][1] <= 100000 and right - spans[-1][0] <= 16000000:
                spans[-1][1] = right
            else:
                spans.append([left, right])
        self.audio = [(p, self.fetch(p, q - p)) for p, q in spans]
        samples = np.asarray(channel[start_s * FS : (start_s + len_s) * FS], dtype="<f4")
        self.audio.clear()
        return samples


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def is_valid_audio(x: np.ndarray, expected_n: int) -> bool:
    return (
        x.shape == (expected_n,)
        and bool(np.isfinite(x).all())
        and float(np.std(x)) > 1e-9
    )


def fetch_date(entry: tuple[str, str, int, int, str], out_dir: pathlib.Path, local_hdf5_dir: pathlib.Path | None) -> dict:
    dt, fname, start_s, len_s, hdf5_sha = entry
    d_dir = out_dir / dt
    d_dir.mkdir(parents=True, exist_ok=True)
    meta_path = d_dir / "meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        if meta.get("complete") and meta.get("hdf5_filename") == fname and meta.get("start_s") == start_s and meta.get("len_s") == len_s:
            return meta

    t0 = time.time()
    expected_n = len_s * FS
    local_p = (local_hdf5_dir / fname) if local_hdf5_dir else None
    use_local = bool(local_p and local_p.exists())
    arc = None if use_local else Archive(fname)
    src = local_p if use_local else arc

    def read_ch(ch_ds) -> np.ndarray:
        if use_local:
            return np.asarray(ch_ds[start_s * FS : (start_s + len_s) * FS], dtype="<f4")
        assert arc is not None
        return arc.piece(ch_ds, start_s, len_s)

    with h5py.File(src, "r") as f:
        recs = f["recorders"]
        available = [b for b in BUOY_PRIORITY if f"Rec-{b}" in recs]
        buoy_info = {}
        ref_buoy = None

        # Choose ref_buoy deterministically: first in (B, C, A, D) with all 4 tetrahedral channels valid
        for b in available:
            g = recs[f"Rec-{b}"]
            chs = g["channels"]
            if not all(c in chs for c in TETRA_CHS):
                continue
            if len(chs["Tetra-Top"]) < (start_s + len_s) * FS:
                continue
            # Fetch all 4 channels and verify finite/non-zero
            arrs = []
            ok = True
            for cname in TETRA_CHS:
                x = read_ch(chs[cname])
                if not is_valid_audio(x, expected_n):
                    ok = False
                    break
                arrs.append(x)
            if ok:
                ref_buoy = b
                ref_arr = np.stack(arrs, axis=0)
                np.save(d_dir / f"Rec-{b}_4ch.npy", ref_arr, allow_pickle=False)
                break

        if ref_buoy is None:
            raise RuntimeError(f"{dt} ({fname}): no valid 4-channel reference buoy found in {available}")

        # Fetch Tetra-Top for all remaining available buoys, plus tracks & depths for all operational buoys
        other_buoys = []
        tracks_npz = {}
        for b in available:
            g = recs[f"Rec-{b}"]
            chs = g["channels"]
            if b != ref_buoy:
                if "Tetra-Top" not in chs or len(chs["Tetra-Top"]) < (start_s + len_s) * FS:
                    continue
                x0 = read_ch(chs["Tetra-Top"])
                if not is_valid_audio(x0, expected_n):
                    continue
                np.save(d_dir / f"Rec-{b}_top.npy", x0, allow_pickle=False)
                other_buoys.append(b)
            # Save per-second x, y, z track & depth attr
            trk = g["track"]
            if "x" in trk and len(trk["x"]) >= start_s + len_s:
                for ax in ("x", "y", "z"):
                    tracks_npz[f"Rec-{b}_{ax}"] = np.asarray(trk[ax][start_s : start_s + len_s], dtype="<f8")
            depth_attr = g.attrs.get("array_depth_m", None)
            sens = {c: float(chs[c].attrs["sensitivity"]) for c in chs.keys() if "sensitivity" in chs[c].attrs}
            buoy_info[b] = dict(
                array_depth_m=float(depth_attr) if depth_attr is not None else None,
                channels=list(chs.keys()),
                sensitivities_dB=sens,
            )

        np.savez(d_dir / "tracks.npz", **tracks_npz)

    meta = dict(
        date=dt,
        hdf5_filename=fname,
        official_hdf5_sha256=hdf5_sha,
        start_s=start_s,
        len_s=len_s,
        fs=FS,
        ref_buoy=ref_buoy,
        other_buoys=other_buoys,
        buoys=buoy_info,
        complete=True,
        fetch_s=round(time.time() - t0, 1),
    )
    meta_path.write_text(json.dumps(meta, indent=2) + "\n")
    depth_str = ", ".join(f"{k}:{v['array_depth_m']}" for k, v in buoy_info.items())
    print(f"[OK] {dt} ref=Rec-{ref_buoy} others={other_buoys} depths={{{depth_str}}} ({meta['fetch_s']}s)", flush=True)
    return meta


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=pathlib.Path, required=True)
    ap.add_argument("--local-hdf5-dir", type=pathlib.Path, default=None)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--write-sha256", type=pathlib.Path, default=None)
    ap.add_argument("--verify-sha256", type=pathlib.Path, default=None)
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(fetch_date, e, args.out_dir, args.local_hdf5_dir): e[0] for e in BLIND_MANIFEST}
        for fut in as_completed(futs):
            dt = futs[fut]
            results.append(fut.result())

    # Compute / verify SHA-256 of all extracted .npy/.npz files
    rel_files = sorted(
        p.relative_to(args.out_dir)
        for p in args.out_dir.rglob("*")
        if p.is_file() and p.suffix in (".npy", ".npz")
    )
    hashes = {str(rp): sha256_file(args.out_dir / rp) for rp in rel_files}
    if args.write_sha256:
        args.write_sha256.write_text("".join(f"{h}  {rp}\n" for rp, h in hashes.items()))
        print(f"Wrote {len(hashes)} slice SHA-256 hashes to {args.write_sha256}")
    if args.verify_sha256:
        expected = {}
        for ln in args.verify_sha256.read_text().splitlines():
            if ln.strip():
                h, rp = ln.strip().split(None, 1)
                expected[rp.strip()] = h.strip()
        for rp, eh in expected.items():
            got = hashes.get(rp)
            if got != eh:
                raise RuntimeError(f"SHA-256 mismatch on {rp}: got {got}, expected {eh}")
        print(f"Verified all {len(expected)} extracted slice SHA-256 hashes.")
    print(f"Fetched {len(results)}/19 dates in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
