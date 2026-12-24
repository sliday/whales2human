#!/usr/bin/env python3
"""Tables from the JSON files of scan.py. Prints how much there is to score, never which way a
caller went.

    python3 -I collect.py SCAN_DIRECTORY LEFT_OUT_LIST BEAT_TABLE OUTPUT_DIRECTORY
"""
import csv, glob, json, os, sys

NEAR = 120.0      # s: another call this close makes a bout


def write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)


def main(scan, left_out, beats, out):
    check = {(r["file"], r["at_s"]): r for r in csv.DictReader(open(beats))}
    seen = {q.split()[0] for q in open(left_out) if q.strip() and q[0] != "#"}
    calls, minutes, effort = [], [], []
    for dep in sorted(os.listdir(scan)):
        A, hours, read, files, left, depth, ordinary = [], 0.0, 0.0, 0, 0, set(), 0
        for f in sorted(glob.glob(os.path.join(scan, dep, "*.json"))):
            J = json.load(open(f)); name = os.path.basename(J["file"]).split(".")[0]
            if name in seen or dep in seen: left += 1; continue
            files += 1; hours += J["hours"]; read += J.get("read", J["hours"]); depth.add(J["depth"]); ordinary += len(J["minutes"])
            A += [(c["utc"], name, c) for c in J["calls"]]
            for m in J["minutes"]:
                e, n = m["echo"], m["null"]
                if e.get("z", 0) >= 7 or n.get("z", 0) >= 7:
                    minutes.append(dict(recorder=dep, utc=m["utc"], clicks=e.get("n", ""), delay_ms=e.get("d", ""), v=e.get("v", ""), z=e.get("z", ""),
                                        null_v=n.get("v", ""), null_z=n.get("z", "")))
        if not files: continue
        A.sort(key=lambda a: a[0]); kept = bouts = 0
        for i, (t, name, c) in enumerate(A):
            near = 0
            for step in (-1, 1):
                k = i + step
                while 0 <= k < len(A) and abs(A[k][0] - t) <= NEAR: near += 1; k += step
            bouts += near > 0; g = c["gaps"]; w = {}
            for side in ("after", "before"):
                e, n = c["echo"].get(side, {}), c["null"].get(side, {}); sp, rg = e.get("span", ["", ""]), e.get("range", ["", ""])
                w.update({f"{side}_n": e.get("n", 0), f"{side}_from_s": sp[0], f"{side}_to_s": sp[1], f"{side}_delay_ms": e.get("d", ""), f"{side}_v": e.get("v", ""),
                          f"{side}_low": rg[0], f"{side}_high": rg[1], f"{side}_z": e.get("z", ""), f"{side}_null_z": n.get("z", "")})
            if max(w[k] or 0 for k in w if k.endswith("_z")) >= 5:
                kept += 1
                calls.append(dict(recorder=dep, file=name, at_s=c["at"], utc=c["utc"], clicks=len(g) + 1, opening_ms=round(sum(g[:4]), 1),
                                  gap_ms=sorted(g)[len(g) // 2], snr_db=c["snr"], near=near, own_z=c["echo"].get("z0", ""),
                                  **{k: check.get((name, f"{c['at']:.2f}"), {}).get(k, "") for k in ("beat", "clean", "low_db", "mid_db", "high_db", "song")}, **w))
        effort.append(dict(recorder=dep, files=files, left_out=left, hours=round(hours, 1), hours_read=round(read, 1), recorder_m=" ".join(str(d) for d in sorted({d for d in depth if d})),
                           calls=len(A), in_bouts=bouts, listed=kept, minutes=ordinary))
    strong = [max(c["after_z"] or 0, c["after_null_z"] or 0) >= 6 for c in calls]      # score.py can use only these, and one file would be too large
    write(os.path.join(out, "calls.csv"), [c for c, s in zip(calls, strong) if s]); write(os.path.join(out, "calls_weak.csv"), [c for c, s in zip(calls, strong) if not s])
    write(os.path.join(out, "effort.csv"), effort); write(os.path.join(out, "minutes.csv"), minutes)
    print(f"{len(effort)} deployments, {sum(e['hours'] for e in effort):.0f} hours, {sum(e['calls'] for e in effort)} calls, {sum(e['in_bouts'] for e in effort)} in bouts, {len(calls)} listed")


if __name__ == "__main__":
    main(*sys.argv[1:5])
