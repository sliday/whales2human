#!/usr/bin/env python3
"""The calls that vote, and a SHA-256 of every recording behind them, so that others can check them against NOAA's sound.

    python3 -I votes.py DIRECTORY_WITH_TABLES          streams about 35 GB and keeps none of it. Needs no packages

Writes votes.csv and recordings.sha256 into the directory. First test: every vote. Second test: the 30 calls that its counts
rest on, the 15 callers that move and the 15 others whose pictures were looked at. at_s is the second of sound from the start
of the file, without the recorder's pauses. echo_ms is the delay at the moment of the call and change is in ms per s, so t seconds
later the echo is at echo_ms + change * t. A checksum is written only if size and MD5 are those of recordings.csv.
"""
import csv, hashlib, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as one
import surface_score as two

BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FIELDS = ["test", "start", "way", "looks_like_a_call", "recorder", "recording", "at_s", "opening_ms", "echo_ms", "change", "score", "sha256"]


def path(r): return f"pifsc/audio/pipan_10/{r['recorder'].rsplit('_', 1)[0]}/pipan_{r['recorder']}/audio/{r['recording']}"


def pin(r):
    """SHA-256 of a recording, read as a stream."""
    for k in range(6):
        s, m, n = hashlib.sha256(), hashlib.md5(), 0
        try:
            with urllib.request.urlopen(BUCKET + urllib.parse.quote(path(r)), timeout=120) as f:
                while b := f.read(1 << 20): s.update(b); m.update(b); n += len(b)
            if n == int(r["bytes"]) and m.hexdigest() == r["md5"]: return s.hexdigest()
            print("size or MD5 differs, once more:", r["recording"], n, flush=True)
        except OSError as e: print("once more:", r["recording"], e, flush=True)
        time.sleep(2 + 4 * k)
    raise SystemExit("cannot read " + r["recording"])


def votes(d):
    """Rows of votes.csv without the checksum."""
    read = lambda f: list(csv.DictReader(open(os.path.join(d, f)))); S = [r for r in read("calls.csv") if one.readable(r) and int(r["near"]) >= one.BOUT]
    eye = {(r["file"], r["at_s"]): r["call"] for r in read("looks.csv")}; F = one.firsts(one.encounters(S)); W = []; name = {True: "fast", False: "slower"}
    for k in (True, False):
        for r in F[k]:
            v = float(r["after_v"]); W.append(dict(test=1, start=name[k], way="down" if v >= one.DEEPER else "up" if v <= -one.DEEPER else "level", looks_like_a_call=eye.get((r["file"], r["at_s"]), ""), recorder=r["recorder"], recording=r["file"], at_s=r["at_s"], opening_ms=r["opening_ms"], echo_ms=r["after_delay_ms"], change=r["after_v"], score=r["after_z"]))
    V, seen = two.votes(two.encounters(d)[0]), two.looked(d)
    for k in (True, False):
        for r in V[k]:
            if (r["file"], r["at_s"]) not in seen: continue
            w = two.way(r); q = {1: "down", -1: "up"}.get(w); W.append(dict(test=2, start=name[k], way=q or "no movement seen", looks_like_a_call=seen[r["file"], r["at_s"]], recorder=r["recorder"], recording=r["file"], at_s=r["at_s"], opening_ms=r["opening_ms"], echo_ms=r[q + "_ms"] if q else "", change=r[q + "_v"] if q else "", score=r[q + "_z"] if q else ""))
    return sorted(W, key=lambda w: (w["test"], ["down", "up", "level", "no movement seen"].index(w["way"]), w["start"]))


def main(d):
    W = votes(d); R = {(r["recorder"], r["recording"].split(".")[0]): r for r in csv.DictReader(open(os.path.join(d, "recordings.csv")))}; need = sorted({(w["recorder"], w["recording"]) for w in W}); S = {}
    print(len(W), "calls in", len(need), "recordings,", round(sum(int(R[k]["bytes"]) for k in need) / 1e9, 1), "GB", flush=True)
    with ThreadPoolExecutor(6) as p:
        for i, (k, h) in enumerate(zip(need, p.map(lambda k: pin(R[k]), need))): S[k] = h; print(i + 1, h, path(R[k]), flush=True)
    with open(os.path.join(d, "recordings.sha256"), "w") as f: f.writelines(f"{S[k]}  {path(R[k])}\n" for k in sorted(need, key=lambda k: path(R[k])))
    for w in W: k = w["recorder"], w["recording"]; w.update(recording=R[k]["recording"], sha256=S[k])
    with open(os.path.join(d, "votes.csv"), "w", newline="") as f: w = csv.DictWriter(f, FIELDS, lineterminator="\n"); w.writeheader(); w.writerows(W)


if __name__ == "__main__":
    main(sys.argv[1])
