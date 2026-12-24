"""Second count for the type-change turn point. Shares no code with score.py.

Rebuilds the cases from plan.md with plain dictionaries and float seconds, then asks a
question with no fitted model: inside a date, does B start next more often after A
changed type than after A repeated its type?
"""

import csv
import random
import sys
from collections import defaultdict

DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091a 097a 100b 103a 115b 133a 134a".split()
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
         "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
EPS = 5e-7  # half a microsecond, for comparing float seconds


def load(path):
    recs = defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            role = int(r["Whale"])
            if r["Tag"] == "sw133b" and r["Focal"] == "" and role > 1 and r["IDN"] == "0":
                continue
            gaps = []
            for j in range(1, int(r["nClicks"])):
                g = float(r.get(f"ICI{j}") or 0)
                if g <= 0:
                    break
                gaps.append(g)
            clicks = [float(r["TsTo"])]
            for g in gaps:
                clicks.append(clicks[-1] + g)
            recs[r["REC"]].append(dict(line=line, tag=r["REC"][2:6], role=role, n=int(r["nClicks"]),
                                       gaps=gaps, clicks=clicks, t0=clicks[0], t1=clicks[-1],
                                       kind=r["guy_coda_type"]))
    return recs


def twins(recs):
    """Wearer calls that another tag of the same date also credits to its wearer."""
    out = set()
    own = [c for seq in recs.values() for c in seq if c["role"] == 1 and c["gaps"]]
    for i, a in enumerate(own):
        for b in own[i + 1:]:
            if (a["tag"] != b["tag"] and a["tag"][:3] == b["tag"][:3]
                    and len(a["gaps"]) == len(b["gaps"])
                    and all(abs(x - y) <= 0.002 + EPS for x, y in zip(a["gaps"], b["gaps"]))):
                out.update((a["line"], b["line"]))
    return out


def late(c):
    return c["tag"] in FLAGS and c["t1"] >= FLAGS[c["tag"]] - 30 - EPS


def cases(recs):
    bad = twins(recs)
    out = []
    for seq in recs.values():
        for a in seq:
            if a["role"] == 1 or a["tag"] not in DEV + LATER:
                continue
            if len(a["gaps"]) != a["n"] - 1 or len(a["gaps"]) < 3:
                continue
            if not all(0.015 - EPS <= g <= 0.6 + EPS for g in a["gaps"]):
                continue
            mine = [c for c in seq if c["role"] == a["role"] and c["t0"] < a["t0"] - EPS]
            if not mine:
                continue
            p = max(mine, key=lambda c: (c["t0"], c["line"]))
            if a["t0"] - p["t0"] > 10 + EPS:
                continue
            if any(a["t0"] - EPS <= k <= a["t1"] + EPS
                   for c in seq if c["role"] == 1 for k in c["clicks"]):
                continue
            rest = [c for c in seq if c is not a]
            if any(a["t0"] + EPS < c["t0"] <= a["t1"] + EPS for c in rest):
                continue
            b = sorted((c for c in seq if c["role"] == 1
                        and a["t0"] - 10 - EPS <= c["t0"] < a["t0"] - EPS), key=lambda c: c["t0"])
            if not b or (len(b) > 1 and abs(b[-1]["t0"] - b[-2]["t0"]) < EPS):
                continue
            nxt = sorted((c for c in rest if c["t0"] > a["t1"] + EPS), key=lambda c: c["t0"])
            if not nxt or nxt[0]["t0"] > a["t1"] + 5 + EPS or nxt[0]["t0"] <= a["t1"] + 0.1 + EPS:
                continue
            if len(nxt) > 1 and abs(nxt[0]["t0"] - nxt[1]["t0"]) < EPS:
                continue
            if b[-1]["line"] in bad or nxt[0]["line"] in bad:
                continue
            if late(a) or late(b[-1]) or late(nxt[0]):
                continue
            out.append(dict(tag=a["tag"], line=a["line"], change=a["kind"] != p["kind"],
                            wearer=nxt[0]["role"] == 1, a=a, p=p, seq=seq))
    return out


def contrast(rows):
    """Mean over dates of rate(B next | change) - rate(B next | repeat). Dates with both."""
    diffs = []
    for tag in sorted({r["tag"] for r in rows}):
        part = [r for r in rows if r["tag"] == tag]
        yes = [r["wearer"] for r in part if r["change"]]
        no = [r["wearer"] for r in part if not r["change"]]
        if yes and no:
            diffs.append(sum(yes) / len(yes) - sum(no) / len(no))
    return (sum(diffs) / len(diffs) if diffs else None), len(diffs)


def permute(rows, tries=10000, seed=1223):
    rng = random.Random(seed)
    seen, _ = contrast(rows)
    by = defaultdict(list)
    for r in rows:
        by[r["tag"]].append(r)
    hits = 0
    for _ in range(tries):
        fake = []
        for part in by.values():
            marks = [r["change"] for r in part]
            rng.shuffle(marks)
            fake.extend(dict(r, change=m) for r, m in zip(part, marks))
        hits += abs(contrast(fake)[0]) >= abs(seen) - 1e-12
    return hits / tries


def main():
    rows = cases(load(sys.argv[1]))
    for title, tags in (("development", DEV), ("later", LATER)):
        part = [r for r in rows if r["tag"] in tags]
        print(f"{title}: cases {len(part)}, B next {sum(r['wearer'] for r in part)}")
        print("date n B_next change change&B")
        for tag in tags:
            d = [r for r in part if r["tag"] == tag]
            print(tag, len(d), sum(r["wearer"] for r in d), sum(r["change"] for r in d),
                  sum(r["change"] and r["wearer"] for r in d))
        ch = [r for r in part if r["change"]]
        rp = [r for r in part if not r["change"]]
        diff, dates = contrast(part)
        print(f"pooled: B next after a change {sum(r['wearer'] for r in ch)}/{len(ch)}, "
              f"after a repeat {sum(r['wearer'] for r in rp)}/{len(rp)}")
        print(f"mean within-date difference {diff:+.3f} on {dates} dates, "
              f"two-sided permutation p {permute(part):.3f}\n")


if __name__ == "__main__":
    main()
