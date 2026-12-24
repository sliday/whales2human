"""Challenge the age interpretation independently of the movement scores (T-353)."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pulse_inputs import DEV, REPLAY, verified
from short_pulses import read, SEC, MS

# S-T18 adults including 103a (unnamed). Later F04 dates are label checks only.
ADULTS = set(DEV + REPLAY + ("114a", "119a", "090a", "091a", "091b", "097a", "100b", "133a"))
PAIRS = ["106a 106b", "114a 114b", "119a 119b", "078a 078b 078c",
         "090a 090b", "091a 091b", "100a 100b", "133a 133b"]


def linked(a, b):
    def comparable(c):
        return len(c.gaps) >= 3 and min(c.gaps[:3]) >= 15*MS and sum(c.gaps[:2]) <= 2*SEC
    edges, decoys = [], Counter()
    for x in filter(comparable, a):
        for y in filter(comparable, b):
            offset = (y.t-x.t+SEC//2)//SEC
            if max(abs(u-v) for u, v in zip(x.gaps[:3], y.gaps[:3])) <= MS:
                edges.append((offset, x, y))
            if max(abs(u-v) for u, v in zip(x.gaps[:3], reversed(y.gaps[:3]))) <= MS:
                decoys[offset] += 1
    counts = Counter(z for z, _, _ in edges)
    top = counts.most_common(2)
    if not top or top[0][1] < 4 or (len(top) > 1 and top[0][1] == top[1][1]):
        print("unanchored", top)
        return []
    center = top[0][0]
    matches = [(x, y) for z, x, y in edges if z == center]
    degree = Counter(c.line for pair in matches for c in pair)
    pairs = sorted(((x, y) for x, y in matches if degree[x.line] == degree[y.line] == 1),
                   key=lambda p: p[0].t)
    print("bin", center, "in/off/unique", len(matches), len(edges)-len(matches), len(pairs),
          "largest other", top[1][1] if len(top)>1 else 0, "reversed in bin", decoys[center])
    print("paired flags", dict(Counter((x.short, y.short) for x, y in pairs)))
    for i, (x, y) in enumerate(pairs):
        if x.short or y.short:
            errors = [abs(u-v)/MS for u, v in zip(x.gaps[:4], y.gaps[:4])]
            print("link", x.line, y.line, (y.t-x.t)/SEC, "gap errors ms", errors)
            print("local offsets", [(u.line, v.line, (v.t-u.t)/SEC)
                                    for u, v in pairs[max(0,i-1):i+2]])
            for c in [x, y]:
                print(c.line, "wearer", c.wearer, "short", c.short, "first three range",
                      min(c.ipi[:3]), max(c.ipi[:3]))
    return pairs


def main(root, files):
    source, dialogue = verified(root, ["S19A", "S01"])
    calls = read(source, ADULTS.union(*[p.split() for p in PAIRS]))
    original = read(dialogue, DEV)
    links = {}
    for group in PAIRS:
        for a, b in combinations(group.split(), 2):
            print(a, b, end=" ")
            for x, y in linked(calls[a], calls[b]):
                for local, remote, tag in [(x, y, b), (y, x, a)]:
                    if remote.wearer and (tag in ADULTS or tag == "078c"):
                        links.setdefault(local.line, []).append((tag, remote.line))
    print("adult role 1", dict(Counter(c.short for t in sorted(ADULTS) for c in calls[t] if c.wearer)))
    for tag in sorted(ADULTS | {"078c"}):
        focal = [x for x in calls[tag] if x.wearer]
        print(tag, "role 1", dict(Counter(x.short for x in focal)), [x.line for x in focal if x.short])
    for file in files:
        rows = {int(s[2]): int(s[4]) for s in map(str.split, file.read_text(encoding="utf-8-sig").splitlines())
                if s[:1] == ["case"] and s[1] != "tag"}
        selected = {n for n in rows if rows[n]}
        print(file.name, "other tag wearer links by tag, flag", dict(Counter(
            (t, rows[n]) for n in rows for t, _ in links.get(n, []))))
        print("juvenile or flagged", [(n, links[n]) for n in rows if n in links and
              (rows[n] or any(t == "078c" for t, _ in links[n]))])
        audit = Counter()
        echoes = []
        for tag in DEV + REPLAY:
            wearer = [x for x in calls[tag] + original[tag] if x.wearer and len(x.gaps) >= 2]
            for c in calls[tag]:
                if c.line in rows and any(
                    0 < c.t - x.t <= SEC and abs(c.gaps[0] - x.gaps[0]) <= 2*MS
                    and abs(c.gaps[1] - x.gaps[1]) <= 2*MS for x in wearer
                ):
                    echoes.append(c.line)
                if c.line in selected:
                    later = [v for v in c.ipi[3:] if 1 <= v <= 5]
                    label = "unavailable" if not later else "crosses" if max(later) >= 2 else "stays short"
                    audit[label] += 1
                    if label == "crosses":
                        print("crosses", tag, c.line, len(later), max(later))
        if sum(audit.values()) != len(selected):
            raise ValueError("Unmatched row")
        print(file.name, "later fields", dict(audit), "possible wearer copies", echoes)


if __name__ == "__main__":
    main(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
