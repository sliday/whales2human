"""Locate #28's W04 cases on the museum's Watkins master tapes and cut sealed blind clips.

Plan: experiments/w04-master-recount-plan.md. This applies the frozen identification rule of
#63 (experiments/w04-blind-recount-plan.md and experiments/w04_recount_locate.py) to whole-tape
master files instead of the public cuts. Reading A uses the annotated gaps as given (frozen).
Reading B scales them by one factor per tape, chosen on that tape's ordinary codas only.
This script never counts clicks of a located coda and prints no clip ID.

  --vachon   S28V rsos211737_si_002.xlsx (sheet FULL)
  --cases    experiments/w04-transfer-cases.csv (#28, SHA-256 71aa89c7...ac60)
  --masters  directory with one sub-directory per tape (e.g. 90009/) holding that tape's
             mono channel files (*.wav) as downloaded from the museum catalogue
  --manifest experiments/w04-master-recount.sha256: the run stops unless the tape folders hold
             exactly the listed files with the listed SHA-256 values (added 2026-12-23, after review)
  --check-only     stop after that check
  --cache    optional directory for detected peak times (speeds up reruns)
  --clips, --key   optional: write blind clips and the sealed key
  --tapes          optional: search only these tapes. Every tape is scored on its own, so its
                   lines equal those of the full run, and tapes can run side by side
  --peaks          read detected peaks from text files (experiments/w04-master-recount-peaks/)
                   instead of audio; replaces --masters. No clip can be cut
  --write-peaks    write the peaks of the searched tapes as such text files, and stop
(--tapes, --peaks and --write-peaks were added on 2026-12-23 after the maintainer's second review;
the detector, the fit, the gate and the calibration are unchanged.)

Needs numpy and scipy. Run with python3 -I. Takes about 80 minutes for the 39 files of 11 tapes
on one laptop core (about 20 for peaks, which --cache keeps for reruns).
"""
import argparse
import csv
import hashlib
import json
import random
import secrets
import struct
import sys
import wave
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w04_recount_locate import xlsx_rows, opening  # noqa: E402  (frozen #63 helpers)

TOL = 0.003           # frozen tolerance for 1981-1990 tapes
SAME_EVENT = 0.1      # s, channel views of one event
BLOCK = 10.0          # s, threshold block (frozen detector)
PAD = 0.05            # s, filter padding around each block (implementation detail)
MIN_SEP = 0.015       # s, minimum peak separation (frozen detector)
FALSE_MAX = 0.05      # frozen decoy gate
PRE, LEN = 1.5, 6.0   # frozen clip window
GRID = [round(0.900 + 0.0025 * i, 4) for i in range(89)]   # 0.900 .. 1.120
MIN_OWN = 0.60        # reading B is used only if >= 60 % of ordinary own codas fit
N_FOREIGN5 = 400      # foreign 5-click codas used to choose the scale
EXTRA = 8             # extension: further long and short ordinary codas per recording


def pcm(path):
    """Mono 16-bit PCM as a read-only memmap, and the sample rate. A data chunk whose
    declared size is 0 or runs past the end of the file is read to the end of the file."""
    with open(path, "rb") as f:
        head = f.read(12)
        assert head[:4] == b"RIFF" and head[8:12] == b"WAVE", path
        sr = ch = bits = None
        while True:
            hdr = f.read(8)
            assert len(hdr) == 8, f"{path}: no data chunk"
            cid, size = hdr[:4], struct.unpack("<I", hdr[4:])[0]
            if cid == b"fmt ":
                fmt = f.read(size)
                ch, sr = struct.unpack("<HI", fmt[2:8])
                bits = struct.unpack("<H", fmt[14:16])[0]
                f.seek(size % 2, 1)
            elif cid == b"data":
                start = f.tell()
                break
            else:
                f.seek(size + size % 2, 1)
    assert sr is not None and ch == 1 and bits == 16, f"{path}: {ch} channels, {bits} bits"
    end = Path(path).stat().st_size
    n = (end - start) // 2 if size == 0 or start + size > end else size // 2
    return sr, np.memmap(path, dtype="<i2", mode="r", offset=start, shape=(n,))


def peaks(path):
    """Frozen #63 detector, run block by block: 2-20 kHz band-pass, Hilbert envelope smoothed
    over 1 ms, peaks >= 15 ms apart above max(median + 6 MAD, 0.15 x max) per 10 s block.
    Each block is filtered with 50 ms of padding on both sides; its threshold uses the block only."""
    sr, x = pcm(path)
    sos = butter(4, [2000, min(20000, sr * 0.45)], btype="band", fs=sr, output="sos")
    k, b, p = int(sr * 0.001), int(BLOCK * sr), int(PAD * sr)
    times, heights = [], []
    for a in range(0, len(x), b):
        lo, hi = max(a - p, 0), min(a + b + p, len(x))
        e = np.abs(hilbert(sosfiltfilt(sos, np.asarray(x[lo:hi], dtype=float))))
        e = np.convolve(e, np.ones(k) / k, "same")
        core = e[a - lo:min(a + b, len(x)) - lo]
        med = np.median(core)
        mad = np.median(np.abs(core - med)) + 1e-9
        thr = max(med + 6 * mad, 0.15 * core.max())
        pk, _ = find_peaks(e, height=thr, distance=int(sr * MIN_SEP))
        pk = pk[(pk + lo >= a) & (pk + lo < a + b)]
        times.append((pk + lo) / sr)
        heights.append(e[pk])
    t, h = np.concatenate(times), np.concatenate(heights)
    keep = []                     # enforce 15 ms separation across block edges, keep the larger
    for i in range(len(t)):
        if keep and t[i] - t[keep[-1]] < MIN_SEP:
            if h[i] > h[keep[-1]]:
                keep[-1] = i
        else:
            keep.append(i)
    return sr, len(x) / sr, t[keep]


def write_peaks(path, name, sr, n, t):
    """Peak times as whole sample positions, which reproduce the times exactly."""
    pos = np.round(t * sr).astype(np.int64)
    assert np.array_equal(pos / sr, t), name
    with path.open("w") as f:
        f.write(f"# {name} | {sr} Hz | {n} samples | {len(pos)} peaks\n")
        f.write("# sample position of each detected peak (0 = first sample); one line per 10 s of tape\n")
        block = pos // int(BLOCK * sr)
        for b in np.unique(block):
            f.write(" ".join(map(str, pos[block == b])) + "\n")


def read_peaks(path):
    lines = path.read_text().splitlines()
    name, sr, n, count = [x.strip() for x in lines[0].lstrip("# ").split("|")]
    sr = int(sr.split()[0])
    pos = np.array([int(v) for line in lines if not line.startswith("#") for v in line.split()], dtype=np.int64)
    assert len(pos) == int(count.split()[0]), path
    return name, sr, int(n.split()[0]), pos / sr


def fits(t, gaps):
    """Start times and max gap errors of every chain reproducing all gaps within TOL (as #63)."""
    if len(t) < len(gaps) + 1:
        return []
    ok, cur, worst = np.ones(len(t), bool), t.copy(), np.zeros(len(t))
    for g in gaps:
        tgt = cur + g
        j = np.clip(np.searchsorted(t, tgt), 1, len(t) - 1)
        near = np.where(np.abs(t[j] - tgt) < np.abs(t[j - 1] - tgt), t[j], t[j - 1])
        err = np.abs(near - tgt)
        ok &= err <= TOL
        worst = np.maximum(worst, err)
        cur = near
    return [(float(t[i]), float(worst[i])) for i in np.flatnonzero(ok)]


def events(chans, gaps):
    """Distinct events across the channel files of one tape: (channel index, start, max error)."""
    found = sorted((s, e, ci) for ci, t in enumerate(chans) for s, e in fits(t, gaps))
    groups = []
    for s, e, ci in found:
        if groups and s - groups[-1][-1][0] <= SAME_EVENT:
            groups[-1].append((s, e, ci))
        else:
            groups.append([(s, e, ci)])
    out = []
    for g in groups:
        s, e, ci = min(g, key=lambda f: (f[1], f[2]))
        out.append((ci, s, e))
    return out


def locate(chans, gaps):
    ev = events(chans, gaps)
    if len(ev) == 1:
        return "LOCATED", ev
    return ("NOT LOCATED (no fit)" if not ev else f"NOT LOCATED (ambiguous, {len(ev)} events)"), ev


def ncat(n):
    return min(n, 9)              # click counts 9-12 pooled for the decoy gate


def check_manifest(masters, manifest):
    """Stop unless masters/ holds exactly the files listed in the manifest, with those SHA-256 values."""
    want = {}
    for line in manifest.read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            want[name.strip().lstrip("*")] = digest
    have = {str(p.relative_to(masters)) for p in masters.glob("*/*.wav")}
    extra, missing = sorted(have - set(want)), sorted(set(want) - have)
    bad = []
    for name in sorted(set(want) & have):
        h = hashlib.sha256()
        with (masters / name).open("rb") as f:
            for block in iter(lambda: f.read(1 << 22), b""):
                h.update(block)
        if h.hexdigest() != want[name]:
            bad.append(name)
    if extra or missing or bad:
        sys.exit(f"Manifest check failed. Not listed: {extra}. Missing: {missing}. Hash differs: {bad}")
    print(f"Manifest check: {len(want)} files, all SHA-256 values match, no other WAV file present.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vachon", type=Path, required=True)
    ap.add_argument("--cases", type=Path, required=True)
    ap.add_argument("--masters", type=Path)
    ap.add_argument("--tapes", nargs="+")
    ap.add_argument("--peaks", type=Path)
    ap.add_argument("--write-peaks", type=Path)
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--clips", type=Path)
    ap.add_argument("--key", type=Path)
    args = ap.parse_args()
    if bool(args.masters) == bool(args.peaks):
        ap.error("give either --masters or --peaks")
    if args.peaks and (args.clips or args.manifest or args.write_peaks):
        ap.error("--clips, --manifest and --write-peaks need the audio (--masters)")
    if args.manifest:
        check_manifest(args.masters, args.manifest)
    if args.check_only:
        return

    rows = []
    for r in xlsx_rows(args.vachon, "FULL"):
        n = int(float(r["NumClicks"]))
        rows.append(dict(coda=r["coda#"], rec=r["REC"], year=int(r["Year"]), n=n,
                         gaps=[float(r[f"ICI{i}"]) for i in range(1, n)]))
    by_id = {r["coda"]: r for r in rows}
    with args.cases.open(newline="") as f:
        cases = list(csv.DictReader(f))
    matched = [c for c in cases if c["peer_codas"]]
    unmatched = [c for c in cases if not c["peer_codas"]]
    peers = sorted({p for c in matched for p in c["peer_codas"].split()})
    case_ids = {c["coda"] for c in cases} | set(peers)

    if args.peaks:
        source = {}
        for path in sorted(args.peaks.glob("*.txt")):
            source.setdefault(path.name[:5], []).append(path)
    else:
        source = {d.name: sorted(d.glob("*.wav")) for d in args.masters.iterdir()
                  if d.is_dir() and any(d.glob("*.wav"))}
    if args.tapes:
        assert set(args.tapes) <= set(source), f"no input for {set(args.tapes) - set(source)}"
    tapes = sorted(args.tapes or source)
    print("Master files: tape: channel file (rate Hz, minutes, peaks)")
    tp, files, rates = {}, {}, {}
    for tape in tapes:
        tp[tape], files[tape], rates[tape] = [], [], []
        if args.peaks:
            got = [read_peaks(path) for path in source[tape]]
            tp[tape], rates[tape] = [g[3] for g in got], [g[1] for g in got]
            print(f"  {tape}: " + "; ".join(f"{name} ({sr}, {n / sr / 60:.2f}, {len(t)})" for name, sr, n, t in got))
            continue
        for path in source[tape]:
            cache = args.cache / f"{path.stem}.npz" if args.cache else None
            if cache and cache.exists():
                z = np.load(cache)
                sr, dur, t = int(z["sr"]), float(z["dur"]), z["t"]
            else:
                sr, dur, t = peaks(path)
                if cache:
                    cache.parent.mkdir(parents=True, exist_ok=True)
                    np.savez(cache, sr=sr, dur=dur, t=t)
            tp[tape].append(t)
            files[tape].append(path)
            rates[tape].append(sr)
        print(f"  {tape}: " + "; ".join(f"{p.name} ({sr}, {len(pcm(p)[1]) / sr / 60:.2f}, {len(t)})"
                                        for p, sr, t in zip(files[tape], rates[tape], tp[tape])))

    if args.write_peaks:
        args.write_peaks.mkdir(parents=True, exist_ok=True)
        for tape in tapes:
            for path, sr, t in zip(files[tape], rates[tape], tp[tape]):
                write_peaks(args.write_peaks / f"{path.stem}.txt", path.name, sr, len(pcm(path)[1]), t)
        return

    years = {tape: Counter(r["year"] for r in rows if r["rec"] == tape).most_common(1)[0][0] for tape in tapes}
    foreign = {tape: [r for r in rows if r["year"] != years[tape]] for tape in tapes}

    # Reading B: one scale per tape, chosen on ordinary own codas only.
    scale = {}
    print("\nTime-base calibration on ordinary own codas (not a case or peer, no W04 opening)")
    print("  tape: scale chosen | own codas with any fit | foreign 5-click with any fit | at scale 1 | used")
    for tape in tapes:
        own = [r for r in rows if r["rec"] == tape and r["coda"] not in case_ids and opening(r["gaps"]) is None]
        f5 = [r for r in foreign[tape] if r["n"] == 5]
        f5 = random.Random(1).sample(f5, min(N_FOREIGN5, len(f5)))

        def rate(lst, sc):
            return sum(bool(events(tp[tape], [g * sc for g in r["gaps"]])) for r in lst) / max(len(lst), 1)
        sc_rates = {sc: (rate(own, sc), rate(f5, sc)) for sc in GRID}
        best = max(GRID, key=lambda sc: (sc_rates[sc][0] - sc_rates[sc][1], -abs(sc - 1)))
        o, f = sc_rates[best]
        used = o >= MIN_OWN
        scale[tape] = best if used else None
        print(f"  {tape}: {best:.4f} | {round(o * len(own))}/{len(own)} | {round(f * len(f5))}/{len(f5)} | "
              f"{round(sc_rates[1.0][0] * len(own))}/{len(own)}, {round(sc_rates[1.0][1] * len(f5))}/{len(f5)} | "
              f"{'yes' if used else 'no (below 60 %)'}")

    status = {}
    for reading in ("A", "B"):
        print(f"\nReading {reading}: decoy gate (foreign codas located / searched, by click count; 9 = 9-12)")
        false = {}
        for tape in tapes:
            sc = 1.0 if reading == "A" else scale[tape]
            if sc is None:
                print(f"  {tape}: reading B not used")
                continue
            tot, loc = Counter(), Counter()
            for r in foreign[tape]:
                tot[ncat(r["n"])] += 1
                loc[ncat(r["n"])] += locate(tp[tape], [g * sc for g in r["gaps"]])[0] == "LOCATED"
            false[tape] = {n: loc[n] / tot[n] for n in tot}
            print(f"  {tape} (scale {sc:.4f}): " + ", ".join(f"{n}c {loc[n]}/{tot[n]}" for n in sorted(tot)))
            own_st = Counter()
            for r in rows:
                if r["rec"] != tape:
                    continue
                s, ev = locate(tp[tape], [g * sc for g in r["gaps"]])
                if s == "LOCATED" and false[tape].get(ncat(r["n"]), 1.0) >= FALSE_MAX:
                    s = "LOCATED, UNRELIABLE"
                status[(reading, r["coda"])] = (s, ev, sc)
                own_st[s.split(" (")[0]] += 1
            print(f"    own codas: " + ", ".join(f"{k} {v}" for k, v in sorted(own_st.items())))

    def st(reading, cid):
        r = by_id[cid]
        if r["rec"] not in tapes:
            return ("NOT IN THIS RUN" if args.tapes or args.peaks else "NO MASTER"), [], None
        return status.get((reading, cid), ("READING NOT USED", [], None))

    print("\n19 matched cases (hits marked *): reading A | reading B")
    for c in matched:
        print(f"  {'*' if c['seven'] == '1' else ' '} {c['coda']} {c['rec'][:34]:34s} "
              f"{st('A', c['coda'])[0]} | {st('B', c['coda'])[0]}")
    hits = [c for c in matched if c["seven"] == "1"]
    for reading in ("A", "B"):
        print(f"Reading {reading}: hits located {sum(st(reading, c['coda'])[0] == 'LOCATED' for c in hits)}/7 "
              f"(frozen guard: 5), matched cases located "
              f"{sum(st(reading, c['coda'])[0] == 'LOCATED' for c in matched)}/19")
    for c in unmatched:
        print(f"    {c['coda']} unmatched sharp {c['rec'][:34]}: {st('A', c['coda'])[0]} | {st('B', c['coda'])[0]}")
    for p in peers:
        if by_id[p]["rec"] in tapes:
            print(f"    {p} peer {by_id[p]['rec']}: {st('A', p)[0]} | {st('B', p)[0]}")

    def clip_reading(cid):
        return "B" if scale.get(by_id[cid]["rec"]) is not None else "A"

    def final(cid):
        return st(clip_reading(cid), cid)

    used_targets = [c for c in matched if final(c["coda"])[0] == "LOCATED"]
    recs = [rec for rec in dict.fromkeys(r["rec"] for r in rows) if rec in {c["rec"] for c in used_targets}]
    plan = [(c["coda"], "target") for c in used_targets]
    plan += [(p, "peer") for c in used_targets for p in c["peer_codas"].split()]
    plan += [(c["coda"], "unmatched sharp") for c in unmatched if final(c["coda"])[0] == "LOCATED"]
    for rec in recs:
        rng = random.Random(63)
        pool = [r for r in rows if r["rec"] == rec and r["coda"] not in case_ids and opening(r["gaps"]) is None]
        long_ = [r["coda"] for r in pool if r["n"] >= 7]
        short = [r["coda"] for r in pool if r["n"] in (5, 6)]
        l2 = rng.sample(long_, min(2, len(long_)))
        s2 = rng.sample(short, min(2, len(short)))
        plan += [(cid, "ordinary long") for cid in l2] + [(cid, "ordinary short") for cid in s2]
        rest_l = [c for c in long_ if c not in l2]
        rest_s = [c for c in short if c not in s2]
        plan += [(cid, "ordinary long (extension)") for cid in rng.sample(rest_l, min(EXTRA, len(rest_l)))]
        plan += [(cid, "ordinary short (extension)") for cid in rng.sample(rest_s, min(EXTRA, len(rest_s)))]
    plan = list(dict.fromkeys(plan))
    print(f"\nClip plan: {len(plan)} codas from {len(recs)} recordings")
    for role in ("target", "peer", "unmatched sharp", "ordinary long", "ordinary short",
                 "ordinary long (extension)", "ordinary short (extension)"):
        c = Counter(final(cid)[0] for cid, rl in plan if rl == role)
        if c:
            print(f"  {role}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))

    if not args.clips:
        return
    assert args.key, "--clips needs --key"
    args.clips.mkdir(parents=True, exist_ok=True)
    assert not any(args.clips.iterdir()), "clip directory must be empty"
    key = []
    todo = [(cid, role) for cid, role in plan if final(cid)[0] == "LOCATED"]
    random.SystemRandom().shuffle(todo)
    for cid, role in todo:
        _, ev, sc = final(cid)
        ci, start, err = ev[0]
        tape = by_id[cid]["rec"]
        sr, x = pcm(files[tape][ci])
        a, n = int(round((start - PRE) * sr)), int(round(LEN * sr))
        y = np.zeros(n)
        lo, hi = max(a, 0), min(a + n, len(x))
        y[lo - a:hi - a] = x[lo:hi]
        y = np.round(y / (np.abs(y).max() or 1) * 32767).astype(np.int16)
        cid_hex = secrets.token_hex(4)
        out = args.clips / f"{cid_hex}.wav"
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(y.tobytes())
        key.append(dict(clip=cid_hex, coda=cid, role=role, rec=tape, file=files[tape][ci].name,
                        reading=clip_reading(cid), scale=sc, first_click_s=round(start, 4),
                        max_gap_error_ms=round(err * 1000, 2), padded=bool(a < 0 or a + n > len(x)),
                        annotated_clicks=by_id[cid]["n"],
                        sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
    args.key.write_text(json.dumps(dict(plan="experiments/w04-master-recount-plan.md",
                                        clips=sorted(key, key=lambda k: k["clip"])), indent=1))
    print(f"\nWrote {len(key)} clips and a sealed key. Clip IDs are not printed.")


if __name__ == "__main__":
    main()
