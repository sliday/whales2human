"""T02 #2545. Replay #563 on validated H0 arrivals, in exact milliseconds."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

# Session, Ali track, Daren track, seconds per plot column.
SCENES = {3: (81356, 3, 4, F(14, 743)), 8: (85452, 8, 9, F(44, 1523)),
          4: (81356, 6, 5, F(36, 1455)), 9: (85452, 11, 10, F(14, 743))}


def read(root):
    tracks, all_marks, optical = defaultdict(list), defaultdict(list), defaultdict(list)
    pins = Path(__file__).with_name("sparring-raw.sha256").read_text().splitlines()
    for header in pins:
        digest, name = header.split()
        path = root/name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check version of {name}")
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        kept = 0
        for line, r in enumerate(rows, 2):
            s = int(r["session_id"])
            if "T_H0_clust" in r:
                if r["T_H0_clust"]:
                    optical[s, F(r["T_H0_clust"])*1000].append(r)
                    kept += 1
                continue
            t = F(r["T_H0"])*1000
            all_marks[s].append(t)
            if not r["track"] or r["scene_id"] == "no_scene":
                continue
            scene = int(r["scene_id"].removeprefix("scene"))
            if scene in SCENES:
                session, ali, daren, _ = SCENES[scene]
                track = F(r["track"])
                if s == session and track in (ali, daren):
                    tracks[scene, track].append((t, line))
                    kept += 1
        print(path.name, "rows, in pairs or optical keyed, other", len(rows), kept, len(rows)-kept)
    for times in all_marks.values():
        times.sort()
    data = {}
    for (scene, track), entries in sorted(tracks.items()):
        s, ali, _, _ = SCENES[scene]
        who = "Ali" if ali == track else "Daren"
        marks = all_marks[s]
        lost = Counter()
        times, linked, strict = [], [], []
        for t, _ in sorted(entries):
            rows = optical[s, t]
            r = rows[0] if len(rows) == 1 else None
            loc = None
            if r is None:
                lost["key"] += 1
            elif (r["scene_id"] != f"scene{scene}" or not r["track"] or F(r["track"]) != track
                  or r["final_ID"] != who or r["optical_subset"] != "1"):
                lost["label"] += 1
            elif abs(F(r["T_H0_loc"])*1000-t) > 1:
                lost["offset"] += 1
            else:
                loc = F(r["T_H0_loc"])*1000
            times.append(t)
            linked.append(loc is not None)
            clear = bisect_right(marks, t+3)-bisect_left(marks, t-3) == 1
            strict.append(loc if clear else None)
        print(scene, who, "optical exclusions", dict(lost))
        print(scene, who, "marks linked clean-linked", len(times), sum(linked),
              sum(x is not None for x in strict))
        data[scene, who] = times, linked, strict
    return data


def valid(times, left, right):
    return left >= 0 and all(50 <= times[k]-times[k-1] <= 600 for k in range(left+1, right+1))


def change(times, j):
    return times[j]-2*times[j-3]+times[j-6]


def forecast(a, b, j, w):
    if not valid(b, j-6, j):
        return "B history", None
    i = bisect_right(a, b[j]-100-w)-1
    if i < 0 or b[j]-a[i] > 600-w:
        return "A age", None
    if not valid(a, i-6, i):
        return "A history", None
    own, cue = change(b, j), change(a, i)
    if abs(own) <= 2*w:
        return "B unclear", None
    if abs(cue) <= 2*w:
        return "A unclear", None
    return "issue", (i, cue, own)


def score(data, scene, who, w):
    other = "Daren" if who == "Ali" else "Ali"
    a, la, ca = data[scene, other]
    b, lb, cb = data[scene, who]
    lost, rows = Counter(), []
    for j, t in enumerate(b):
        decision = forecast(a, b, j, w)
        assert decision == forecast(a[:bisect_left(a, t)], b[:j+1], j, w)
        why, pred = decision
        if pred is None:
            lost[why] += 1
            continue
        i, cue, own = pred
        if j+3 >= len(b):
            lost["short"] += 1
        elif not valid(b, j, j+3):
            lost["target gap"] += 1
        elif abs(change(b, j+3)) <= 2*w:
            lost["target unclear"] += 1
        else:
            y = change(b, j+3)
            link = la[i] and lb[j]
            safe = ca[i] is not None and cb[j] is not None
            rows.append((j, i, cue, own, y, link, safe))
    assert sum(lost.values())+len(rows) == len(b)
    print(scene, who, "losses", dict(lost), "A endpoints", len({r[1] for r in rows}))
    print("copy misses by B rank", [j+1 for j, _, c, _, y, *_ in rows if c*y < 0])
    return rows


def counts(rows):
    copy = sum(c*y > 0 for _, _, c, _, y, *_ in rows)
    rev = sum(o*y < 0 for _, _, _, o, y, *_ in rows)
    disagree = sum(c*o > 0 for _, _, c, o, *_ in rows)
    return len(rows), copy, rev, len(rows)-rev, disagree


def rotated(rows):
    n = len(rows)
    if n < 2:
        return None
    # Each cue visits every target except its own once.
    npos = sum(r[2] > 0 for r in rows)
    ypos = sum(r[4] > 0 for r in rows)
    return F(npos*ypos+(n-npos)*(n-ypos)-counts(rows)[1], n-1)


def redetect(data, scene, who, rows):
    a = data[scene, "Daren" if who == "Ali" else "Ali"][2]
    b = data[scene, who][2]
    kept, changed = [], []
    na = nb = both = seven = 0
    for row in rows:
        j, i = row[:2]
        x = None not in a[i-6:i+1:3]
        y = None not in b[j-6:j+1:3]
        na += x
        nb += y
        both += x and y
        if not x or not y or b[j+3] is None:
            continue
        seven += 1
        values = change(a, i), change(b, j), change(b, j+3)
        if 0 not in values:
            kept.append(row)
            changed.append((j, i, *values))
    flips = [sum(p[k]*q[k] < 0 for p, q in zip(kept, changed)) for k in range(2, 5)]
    print(scene, who, "A B both seven ties", na, nb, both, seven, seven-len(kept),
          "flips", flips, "original", counts(kept), "strict", counts(changed))
    for j, i, cue, own, y, *_ in kept:
        if cue*y < 0:
            print("first linked miss B A rank", j+1, i+1, "changes ms", *map(float, (cue, own, y)))
            break


def run(data, screen):
    print("plot screen" if screen else "table", "counts N copy reverse continue disagree")
    outcomes = []
    scores = []
    for scene, (_, _, _, step) in SCENES.items():
        w = step*1000 if screen else 0
        rows, disjoint, shifts = [], [], []
        for who in ("Ali", "Daren"):
            group = score(data, scene, who, w)
            shifts.append(rotated(group))
            print(scene, who, counts(group))
            if not screen:
                redetect(data, scene, who, group)
            rows.extend(group)
            last = -3
            for row in group:
                if row[0] >= last+3:
                    disjoint.append(row)
                    last = row[0]
        shift = None if None in shifts else sum(shifts)
        guarded = [r for r in rows if r[-1]]
        n, hits, rev, cont, diff = counts(rows)
        print(scene, counts(rows), "rotation", str(shift), "forced",
              sum(abs(o+y) <= 2*w for _, _, _, o, y, *_ in rows))
        print("disjoint", counts(disjoint), "linked", sum(r[-2] for r in rows),
              "after 3 ms", counts(guarded))
        if n and shift is not None:
            scores.append([F(x, n) for x in (hits, rev, cont, shift)])
        else:
            scores.append(None)
        if n < 10 or shift is None or diff < 5:
            verdict = "insufficient"
        elif 20*(hits-max(rev, cont, shift)) < n:
            verdict = "failed"
        elif any(counts(s)[4] == 0 for s in (disjoint, guarded)):
            verdict = "insufficient check"
        elif any(counts(s)[1] <= counts(s)[2] for s in (disjoint, guarded)):
            verdict = "failed check"
        else:
            verdict = "held here"
        outcomes.append(verdict)
    for name, pair in (("primary", scores[:2]), ("weaker", scores[2:])):
        if None not in pair:
            print(name, "equal scenes", [round(float((x+y)/2), 6) for x, y in zip(*pair)])
    print("scene verdicts 3 8 4 9", outcomes)


if __name__ == "__main__":
    data = read(Path(sys.argv[1]))
    run(data, False)
    run(data, True)
