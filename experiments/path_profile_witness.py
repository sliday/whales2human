"""T-834. Check long development gaps on C and B1-B3. Keep target times out of alignment."""
import argparse
from collections import Counter
from itertools import pairwise
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from path_profile import DEV, MS, bp, buoy, tags


def offsets(peaks, history, later, span):
    """Find B's four reference pulses and original return, omitting the disputed peak."""
    result = []
    for center in buoy.window(peaks, history[-1], span*MS):
        shift = center-history[-1]
        if all(len(buoy.window(peaks, t+shift, 4*MS)) == 1 for t in [*history, later]):
            result.append(shift)
    return result


def continuations(channels, r):
    """Keep the two histories fixed and read their very next extensions."""
    a, b = r["ids"]
    after = {}
    seen = False
    for t, k, active in bp.tracks(channels, Counter()):
        if t == r["t"]:
            assert k == b
            history = [p.times for j in (a, b) for p in active[j][-4:]]
            assert history == list(zip(*r["ticks"]))
            seen = True
        elif t > r["t"]+2*bp.RATE:
            break
        elif seen and k in (a, b):
            after.setdefault(k, active[k][-1].times)
    assert seen
    return after.get(a), after.get(b)


def competition(root, trials, lines, hashes):
    """Post hoc detector check. Reinsert just one displaced peak, without deleting any."""
    candidates = {(int(v[1]), int(v[3])): tuple(map(int, v[3:6])) for v in map(str.split, lines)
                  if v[:1] == ["supported"] and v[2] == "0"}
    for name, start in DEV.items():
        original = bp.peaks(root/name, hashes[name], start)
        loose = bp.peaks(root/name, hashes[name], start, audit=True)
        for r in trials:
            if r["file"] != name or r.get("alternative", r["gap"]) == r["gap"]:
                continue
            pulse = candidates[r["t"], r["t"]+r["alternative"]]
            (ch, peak), = [(i, p) for i in range(3) for p in loose[i]
                           if p.t == pulse[i] and p.stronger]
            near = peak.t+peak.stronger
            a, b = continuations(original, r)
            assert list(b) == r["follow"]
            print(name, r["t"], "A"+str(ch+1), "weaker", pulse, "ratio", round(peak.ratio, 4),
                  "stronger", near, "next A", a, "matches", bool(a and a[ch] == near))
            if a:
                old = r["a"]
                gaps = [y-x for x, y in pairwise(r["ticks"][0][:4])]
                print("A delay changes ms", [(a[i]-a[0]-old[i]+old[0])/MS for i in (1, 2)],
                      "gap / median ms", (a[0]-old[0])/MS, sorted(gaps)[1]/MS,
                      "A minus earlier B ms", [(u-v)/MS for u, v in zip(a, pulse)])
            if peak.ratio < 2.8:
                print("below primary threshold, no insertion")
                continue
            assert peak.t > r["t"]+250*MS and all(p.t != peak.t for p in original[ch])
            revised = original.copy()
            revised[ch] = sorted([*original[ch], peak], key=lambda p: p.t)
            a2, b2 = continuations(revised, r)
            print("next B after insertion", b2, "exact", b2 == pulse, "same next A", a2 == a)


def audit(root, log, collisions):
    hashes = tags.manifest("bottom-pressure.sha256")
    lines = log.read_text(encoding="utf-8-sig").splitlines()
    trials = [json.loads(s[6:]) for s in lines if s.startswith("trial ")]
    if {r["file"] for r in trials} != set(DEV):
        raise ValueError("Need --details from dev")
    if collisions:
        return competition(root, trials, lines, hashes)
    for name, start in DEV.items():
        rows = [r for r in trials if r["file"] == name and r["status"] == "ok"
                and 5*r["gap"] >= 8*r["m"]]
        for first, labels in ((1, ["A2", "A3", "C"]), (4, ["B1", "B2", "B3"])):
            channels = bp.peaks(root/name, hashes[name], start, first=first)
            aligned = []
            for j, (label, channel) in enumerate(zip(labels, channels, strict=True)):
                span = {"A2": 221, "A3": 200, "C": 1500}.get(label, 3500)
                peaks = [p.t for p in channel]
                for r in rows:
                    times = r["ticks"][0][4:]
                    later = r["follow"][0]
                    assert times[0]-span*MS-4*MS >= start*bp.RATE+1100*MS
                    assert later+span*MS+4*MS < 600*bp.RATE-100*MS
                    shifts = offsets(peaks, times, later, span)
                    print(name, r["t"], label, "offsets", shifts)
                    if len(shifts) == 1:
                        aligned.append((j, r, shifts[0]))
            if not aligned:
                continue
            weak = bp.peaks(root/name, hashes[name], start, audit=True, first=first)
            for j, r, shift in aligned:
                if r["alternative"] == r["gap"]:
                    continue
                target = r["t"] + r["alternative"] + shift
                peaks = [p.t for p in weak[j]]
                hits = [buoy.window(peaks, target+d*MS, 4*MS) for d in (0, -40, -20, 20, 40)]
                print("probe", name, r["t"], labels[j], target, hits,
                      "passes", len(hits[0]) == 1 and not any(hits[1:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--competition", action="store_true", help="replay single peak insertions")
    args = parser.parse_args()
    audit(args.root, args.log, args.competition)
