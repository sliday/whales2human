"""When two sperm whales dive together again, does the same one go first?

Rules: plan.md in this folder. Standard library only.

  python3 -I dive_lead.py PHOTOS.xlsx --design     counts, no order of any dive
  python3 -I dive_lead.py PHOTOS.xlsx --simulate   made-up orders on the real clusters (numbers pick worlds)
  python3 -I dive_lead.py PHOTOS.xlsx --score      the frozen test
"""
import collections
import datetime
import hashlib
import itertools
import math
import random
import re
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
KNIFE = "5562"
LOW, HIGH = 1, 300                     # s between two dives of one cluster to be a joint dive
RECENT = 90 * 60                       # s since the last joint dive of the same two whales
FREE = 0.30                            # NEITHER: the range lies inside 0.30 to 0.70
DAY0 = datetime.date(1899, 12, 30)
TAIL = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF")          # adult's tail, alone or beside a calf
ALONE = {"F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE", "F - DORSAL SIDE", "F- LOB",
         "F - LOB", "F - NOPIC"}


def table(path):
    with open(path, "rb") as handle:
        assert hashlib.sha256(handle.read()).hexdigest() == SHA, "file differs from the plan"
    with zipfile.ZipFile(path) as z:
        shared = ["".join(t.text or "" for t in si.iter(NS + "t"))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        head = None
        for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
            out = {}
            for cell in row:
                v = cell.find(NS + "v")
                text = "" if v is None or v.text is None else v.text
                if cell.get("t") == "s" and text:
                    text = shared[int(text)]
                out[re.match(r"[A-Z]+", cell.get("r")).group()] = text.strip()
            if head is None:
                head = out
            else:
                yield {head[c]: t for c, t in out.items() if c in head}


def number(text):
    return str(int(float(text))) if re.fullmatch(r"\d+(\.0+)?", text) else text


def load(path):
    rows = []
    for r in table(path):
        t = round(float(r["DateTime"]) * 86400)
        rows.append(dict(t=t, day=t // 86400, cluster=number(r.get("Cluster", "")), who=number(r.get("IDN", "")),
                         part=r.get("Part", "").upper(), cls=r.get("Class", "").upper(),
                         calves=number(r.get("Calves", ""))))
    return rows


def tail(r):
    """Rule 1: this row is the dive of an adult."""
    return r["cls"] in ("A", "AA", "AC", "CA") and (r["part"] in ALONE or bool(TAIL.search(r["part"])))


def groups(rows, dive=tail, one_m=False):
    """Rules 1 to 4: {(day, cluster): {whale: second of its dive}}.
    one_m=True and dive = code begins with F gives the set of T-2023."""
    ever, that_day = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for r in rows:
        ever[r["who"]][r["cls"][:1]] += 1
        ever[r["who"]]["=M"] += r["cls"] == "M"
        that_day[r["who"], r["day"]][r["cls"][:1]] += 1
    male = lambda w: ever[w]["=M"] > 0 if one_m else ever[w]["M"] > ever[w]["A"] + ever[w]["C"]
    out, last = collections.defaultdict(dict), {}
    for r in sorted(rows, key=lambda r: (r["t"], r["who"])):
        w, d = r["who"], r["day"]
        if w in ("", "0") or not dive(r):
            continue
        new = r["t"] - last.get((w, d), -10 ** 6) >= 120     # else the same dive photographed again
        last[w, d] = r["t"]
        if new and r["cluster"] and not male(w) and that_day[w, d]["C"] <= that_day[w, d]["A"]:
            out[d, r["cluster"]].setdefault(w, r["t"])
    return dict(out)


def date(day):
    return DAY0 + datetime.timedelta(day)


def two_cameras(day):
    return date(day).year == 2015 and date(day).month in (2, 3)


def main_groups(g, knife=False, cameras=False):
    """Rule 5: without Knife and without the two months of two cameras."""
    out = {}
    for (d, c), v in g.items():
        v = {w: t for w, t in v.items() if knife or w != KNIFE}
        if len(v) > 1 and (cameras or not two_cameras(d)):
            out[d, c] = v
    return out


def joint(g, low=LOW, high=HIGH):
    """Joint dives: dicts with a < b, sign = +1 if a went first."""
    out = []
    for (d, c), v in g.items():
        for a, b in itertools.combinations(sorted(v), 2):
            gap = v[b] - v[a]
            if low <= abs(gap) <= high:
                out.append(dict(a=a, b=b, day=d, cluster=c, t=min(v[a], v[b]), gap=abs(gap), sign=1 if gap > 0 else -1))
    return out


def again(js):
    """Rule 6: each joint dive with the last joint dive of the same two whales that day."""
    by = collections.defaultdict(list)
    for j in js:
        by[j["day"], j["a"], j["b"]].append(j)
    out = []
    for seq in by.values():
        seq.sort(key=lambda j: j["t"])
        out += [(p, q) for p, q in zip(seq, seq[1:])]
    return out


def share(marks):
    """marks: (day, value 0, .5 or 1). Share, 95% range with whole days as units."""
    n = len(marks)
    k = len({d for d, _ in marks})
    if k < 3:
        return dict(n=n, days=k, est=float("nan"), low=float("nan"), high=float("nan"))
    m = sum(v for _, v in marks) / n
    day = collections.defaultdict(float)
    for d, v in marks:
        day[d] += v - m
    eff = n * n / sum(c * c for c in collections.Counter(d for d, _ in marks).values())      # days that count
    se = math.sqrt(sum(x * x for x in day.values()) * k / (k - 1)) / n
    q = student(max(2.0, eff - 1))
    return dict(n=n, days=k, est=m, low=m - q * se, high=m + q * se)


def student(df):
    """97.5% point of Student's t (Cornish-Fisher series)."""
    z = 1.959964
    return (z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df ** 2)
            + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * df ** 3))


def record(js, targets=None):
    """Rule 7: the whale with the better record on all OTHER days is forecast to go first.
    Record = (firsts - seconds) / (joint dives + 2), over all partners."""
    total, per = collections.Counter(), collections.Counter()
    n, nd = collections.Counter(), collections.Counter()
    for j in js:
        for w, s in ((j["a"], j["sign"]), (j["b"], -j["sign"])):
            total[w] += s; per[w, j["day"]] += s; n[w] += 1; nd[w, j["day"]] += 1
    out = []
    for j in (js if targets is None else [j for j in js if targets(j)]):
        r = [(total[w] - per[w, j["day"]]) / (n[w] - nd[w, j["day"]] + 2) for w in (j["a"], j["b"])]
        out.append((j["day"], 0.5 if abs(r[0] - r[1]) < 1e-12 else float((r[0] > r[1]) == (j["sign"] > 0))))
    return out


def other_day(js):
    """Agreement of the order of a pair between two different days, for the pairs and in the weights of rule 6."""
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for j in js:
        by[j["a"], j["b"]][j["day"]].append(j["sign"])
    out = []
    for p, q in main_pairs(js):
        rest = [statistics.mean(s) for d, s in by[p["a"], p["b"]].items() if d != q["day"]]
        if rest:
            out.append((q["day"], (float(p["sign"] == q["sign"]), (1 + q["sign"] * statistics.mean(rest)) / 2)))
    return out


def chance_again(pairs, rng, draws):
    """Rule 8: the order of every cluster is reversed or not by a coin. Two-sided p for the share of rule 6."""
    index, items, seen = {}, [], 0
    for p, q in pairs:
        i = index.setdefault((p["day"], p["cluster"]), len(index))
        j = index.setdefault((q["day"], q["cluster"]), len(index))
        same = int(p["sign"] == q["sign"])
        seen += same
        items.append((i, j, same))
    half, hit = len(items) / 2, 0
    for _ in range(draws):
        coin = rng.getrandbits(max(1, len(index)))
        hit += abs(sum((same + (coin >> i) + (coin >> j)) & 1 for i, j, same in items) - half) >= abs(seen - half)
    return (1 + hit) / (1 + draws)


def chance_record(js, targets, rng, draws):
    """The order of every whole day is reversed or not by a coin. Two-sided p for the share of rule 7."""
    size = sum(1 for j in js if targets(j))
    seen, hit = abs(sum(v for _, v in record(js, targets)) - size / 2), 0
    days = sorted({j["day"] for j in js})
    for _ in range(draws):
        coin = {d: rng.choice((1, -1)) for d in days}
        turned = [dict(j, sign=j["sign"] * coin[j["day"]]) for j in js]
        hit += abs(sum(v for _, v in record(turned, targets)) - size / 2) >= seen - 1e-9
    return (1 + hit) / (1 + draws)


def verdict(r, p):
    if p <= 0.05:
        return "SAME" if r["est"] > 0.5 else "TURNS"
    return "NEITHER" if r["low"] > FREE and r["high"] < 1 - FREE else "UNDECIDED"


def main_pairs(js):
    return [(p, q) for p, q in again(js) if q["t"] - p["t"] <= RECENT]


def marks(pairs):
    return [(q["day"], float(p["sign"] == q["sign"])) for p, q in pairs]


def old_set(rows):
    """Joint dives whose order T-2023 has already read."""
    g = groups(rows, dive=lambda r: r["part"].startswith("F"), one_m=True)
    return {(j["day"], j["cluster"], j["a"], j["b"]) for j in joint(g)}


# ---- made-up orders ---------------------------------------------------------------------------------------------

def invent(g, rng, habit=0.0, state=0.0, swap=None, side=0):
    """Keep every cluster, whale and second; hand the seconds out anew.
    habit: spread of a whale's lasting lead, state: spread of a lead that lasts one day (log-odds of a pair);
    swap: chance that a pair changes its order from one joint dive to the next, one dive an hour, unseen dives count;
    side: dives less than so many seconds apart are photographed in the order of a side that lasts the day.
    In every world the order of dives less than 3 s apart is a coin."""
    lasting, today, place, before, out = {}, {}, {}, {}, {}
    half = math.sqrt(0.5)
    for (d, c), v in sorted(g.items(), key=lambda kv: min(kv[1].values())):
        whales, start, u = sorted(v), min(v.values()), {}
        for w in whales:
            push = []
            for x in whales:
                if swap is not None and (d, w, x) in before:
                    sign, t = before[d, w, x]
                    dives = max(1, round((start - t) / 3600))
                    push.append(sign * 2 * math.atanh(max(-0.98, min(0.98, (1 - 2 * swap) ** dives))))
            u[w] = (lasting.setdefault(w, rng.gauss(0, 1)) * habit * half
                    + today.setdefault((d, w), rng.gauss(0, 1)) * state * half
                    + (sum(push) / len(push) / 2 if push else 0) - math.log(-math.log(rng.random())))
        order, times = sorted(whales, key=lambda w: -u[w]), sorted(v.values())
        for i in range(len(order) - 1):
            a, b = order[i], order[i + 1]
            if times[i + 1] - times[i] < side:
                if place.setdefault((d, b), rng.random()) > place.setdefault((d, a), rng.random()):
                    order[i], order[i + 1] = b, a
            elif times[i + 1] - times[i] < 3 and rng.random() < 0.5:
                order[i], order[i + 1] = b, a
        new = dict(zip(order, times))
        for a, b in itertools.permutations(whales, 2):
            if new[a] != new[b]:
                before[d, a, b] = (1 if new[a] < new[b] else -1, start)
        out[d, c] = new
    return out


WORLDS = [("no link at all", {}),
          ("pairs change order in 2 of 3 dives", dict(swap=2 / 3)),
          ("pairs change order in 3 of 4 dives", dict(swap=0.75)),
          ("pairs keep order in 3 of 4 dives", dict(swap=0.25)),
          ("a lead that lasts the day, spread 2", dict(state=2.0)),
          ("a lasting lead, spread 1", dict(habit=1.0)),
          ("a lasting lead, spread 1.5", dict(habit=1.5)),
          ("camera takes one side first under 5 s", dict(side=5)),
          ("camera takes one side first under 10 s", dict(side=10))]


def fresh(old):
    return lambda j: (j["day"], j["cluster"], j["a"], j["b"]) not in old


def simulate(rows, rounds=600, draws=199, some=None):
    g, new = main_groups(groups(rows)), fresh(old_set(rows))
    print("made-up world                              share |  SAME TURNS NEITH UNDEC | both>=5s SAME  today>other"
          " | record  LAST  OPPO")
    for k, (name, world) in enumerate(WORLDS):
        if some is not None and k not in some:
            continue
        rng = random.Random(100 + k)
        count, mean, rec, nrec = collections.Counter(), 0.0, 0.0, rounds // 3
        for i in range(rounds):
            js = joint(invent(g, rng, **world))
            pairs = main_pairs(js)
            r = share(marks(pairs))
            mean += r["est"] / rounds
            count[verdict(r, chance_again(pairs, rng, draws))] += 1
            far = [(p, q) for p, q in pairs if p["gap"] >= 5 and q["gap"] >= 5]
            s = share(marks(far))
            count["far"] += s["est"] > 0.5 and chance_again(far, rng, draws) <= 0.05
            count["today"] += share([(d, x - y) for d, (x, y) in other_day(js)])["low"] > 0
            if i < nrec:
                s = share(record(js, new))
                rec += s["est"] / nrec
                if chance_record(js, new, rng, 99) <= 0.05:
                    count["last" if s["est"] > 0.5 else "oppo"] += 1
        f = lambda key, n=rounds: 100 * count[key] / n
        print("%-42s %.3f | %5.1f %5.1f %5.1f %5.1f | %8.1f %16.1f | %.3f  %5.1f %5.1f" % (
            name, mean, f("SAME"), f("TURNS"), f("NEITHER"), f("UNDECIDED"), f("far"), f("today"), rec,
            f("last", nrec), f("oppo", nrec)), flush=True)


# ---- counts and score -------------------------------------------------------------------------------------------

def design(rows):
    everyone = groups(rows)
    g = main_groups(everyone)
    js, old = joint(g), old_set(rows)
    pairs = main_pairs(js)
    size = lambda x: "%d on %d days" % (len(x), len({j["day"] for j in x}))
    print("dives of named adults, one a cluster:", sum(map(len, everyone.values())), "on", len({d for d, _ in everyone}), "days")
    print("joint dives, everybody:", size(joint(main_groups(everyone, True, True))))
    print("  without Knife:", size(joint(main_groups(everyone, False, True))))
    print("  and without February and March 2015, main set:", size(js), "|", len({(j["a"], j["b"]) for j in js}), "pairs")
    print("  of these not read by T-2023:", size([j for j in js if fresh(old)(j)]), "| T-2023 read", len(old))
    print("  gaps under 3, 3 to 4, 5 to 9, 10 to 59, 60 to 300 s:",
          [sum(a <= j["gap"] <= b for j in js) for a, b in ((1, 2), (3, 4), (5, 9), (10, 59), (60, 300))])
    print("same two whales again the same day:", size([q for _, q in again(js)]))
    print("  within 90 minutes, the test:", size([q for _, q in pairs]), "|", len({(q["a"], q["b"]) for _, q in pairs}), "pairs",
          "|", len({w for _, q in pairs for w in (q["a"], q["b"])}), "whales")
    print("  minutes between:", sorted(collections.Counter(round((q["t"] - p["t"]) / 60) // 10 * 10 for p, q in pairs).items()))
    print("  most on one day:", [(date(d).isoformat(), n) for d, n in collections.Counter(q["day"] for _, q in pairs).most_common(4)])
    print("  by year:", sorted(collections.Counter(date(q["day"]).year for _, q in pairs).items()))
    print("  also seen on another day:", len(other_day(js)), "| both gaps 5 s or more:",
          size([q for p, q in pairs if p["gap"] >= 5 and q["gap"] >= 5]))


def line(name, pairs, rng, draws=20000):
    r = share(marks(pairs))
    p = chance_again(pairs, rng, draws) if pairs else float("nan")
    print("%-58s %3d of %3d = %5.1f%%  (%5.1f to %5.1f)  p %.4f  %d days" % (
        name, round(sum(v for _, v in marks(pairs))), r["n"], 100 * r["est"], 100 * r["low"], 100 * r["high"], p, r["days"]))
    return r, p


def score(rows):
    rng = random.Random(20261224)
    everyone = groups(rows)
    g = main_groups(everyone)
    js = joint(g)
    pairs = main_pairs(js)
    r, p = line("THE TEST: same whale first again, within 90 minutes", pairs, rng)
    print("VERDICT:", verdict(r, p))
    print("\nPlanned rows")
    both = share([(d, x - y) for d, (x, y) in other_day(js)])
    print("same day less other days, same pairs: %+.3f (%+.3f to %+.3f), %d cases, %d days; agreement with other days %.3f" % (
        both["est"], both["low"], both["high"], both["n"], both["days"], statistics.mean(y for _, (_, y) in other_day(js))))
    cut = lambda f: [(a, b) for a, b in pairs if f(a, b)]
    line("both gaps 5 s or more", cut(lambda a, b: min(a["gap"], b["gap"]) >= 5), rng)
    line("one gap under 5 s", cut(lambda a, b: min(a["gap"], b["gap"]) < 5), rng)
    line("both gaps 3 s or more", main_pairs([j for j in js if j["gap"] >= 3]), rng)
    line("last gap 10 s or more", cut(lambda a, b: a["gap"] >= 10), rng)
    line("last gap under 10 s", cut(lambda a, b: a["gap"] < 10), rng)
    line("30 to 90 minutes since the last", cut(lambda a, b: b["t"] - a["t"] >= 1800), rng)
    line("more than 90 minutes since the last", [(a, b) for a, b in again(js) if b["t"] - a["t"] > RECENT], rng)
    line("clusters of two divers, both times", cut(lambda a, b: len(g[a["day"], a["cluster"]]) == len(g[b["day"], b["cluster"]]) == 2), rng)
    calves = collections.defaultdict(set)
    for x in rows:
        calves[x["day"], x["cluster"]].add(x["calves"])
    calf = lambda j: any(re.fullmatch(r"[1-9]\d*", x) for x in calves[j["day"], j["cluster"]])
    line("a calf beside them this time", cut(lambda a, b: calf(b)), rng)
    line("no calf beside them", cut(lambda a, b: not calf(b)), rng)
    line("without 5 February 2010", cut(lambda a, b: date(b["day"]) != datetime.date(2010, 2, 5)), rng)
    line("with Knife", main_pairs(joint(main_groups(everyone, True))), rng)
    line("with February and March 2015, gaps to 60 s", main_pairs(joint(main_groups(everyone, False, True), 1, 60)), rng)
    line("code F only", main_pairs(joint(main_groups(groups(rows, lambda x: tail(x) and x["part"] == "F")))), rng)
    out = []
    for w in sorted({w for _, q in pairs for w in (q["a"], q["b"])}):
        s = share(marks(cut(lambda a, b: w not in (b["a"], b["b"]))))
        out.append((s["est"], w))
    print("without each whale in turn: %.3f (without %s) to %.3f (without %s)" % (min(out) + max(out)))
    print("\nSecond planned test: does the whale with the better record on other days go first?")
    new = fresh(old_set(rows))
    for name, use, target in (("joint dives T-2023 did not read, THE SECOND TEST", js, new),
                              ("all of the main set", js, lambda j: True),
                              ("the same with Knife", joint(main_groups(everyone, True)), lambda j: True)):
        s = share(record(use, target))
        print("%-52s %5.1f%% of %3d  (%5.1f to %5.1f)  p %.4f  %d days" % (
            name, 100 * s["est"], s["n"], 100 * s["low"], 100 * s["high"], chance_record(use, target, rng, 5000), s["days"]))
    print("\nEvery case of the test: day, last and this cluster, whales, who went first then and now, gaps, minutes between")
    for a, b in sorted(pairs, key=lambda x: x[1]["t"]):
        lead = lambda j: j["a"] if j["sign"] > 0 else j["b"]
        print(date(b["day"]).isoformat(), a["cluster"], b["cluster"], b["a"], b["b"], lead(a), lead(b), a["gap"], b["gap"], round((b["t"] - a["t"]) / 60))


if __name__ == "__main__":
    data = load(sys.argv[1])
    if "--design" in sys.argv:
        design(data)
    elif "--simulate" in sys.argv:
        chosen = [int(x) for x in sys.argv[sys.argv.index("--simulate") + 1:]] or None
        simulate(data, some=chosen)
    elif "--score" in sys.argv:
        score(data)
