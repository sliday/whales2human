"""Second count of step two, written from phone-plan.md. Shares no code with control.py, phone.py or closing_word.py.
phone_check.py APPTEK : decisions, silences and shares by kind in the 12 scoring accents, and how often a plain test without
forecast model finds the four broad kinds of F in samples of the whale shape
"""
import bisect
import json
import pathlib
import random
import re
import sys

WHALE = [[177], [19, 1], [84], [32, 6], [10, 10], [9], [10, 11], [18], [13, 16], [14], [6], [7, 4], [5], [8]]
good = "good great nice lovely wonderful fantastic pleasant blessed".split()
when = "day one evening night afternoon morning weekend week".split()
farewell = ["bye", "goodbye", "see you", "see ya", "take care", "cheers"] + [
    f"have a {v}{g} {r}{w}" for v in ("", "very ", "really ") for g in good for r in ("", "rest of the ", "rest of your ") for w in when]


def has(text, phrases):
    return any(f" {p} " in f" {text.replace(chr(39), ' ')} " for p in phrases)


def clean(t):
    out, depth = "", 0
    for ch in t.lower():
        depth += ch == "("
        if not depth:
            out += ch
        elif ch == ")":
            depth, out = 0, out + " "
    words = "".join(ch if ch in "abcdefghijklmnopqrstuvwxyz'" else " " for ch in out).split()
    return " ".join(w for w in words if w.strip("'"))


def kinds(t):
    w = t.split()
    size = "short" if len(w) <= 5 else "long"
    f = "yes" if w[0] in "yeah yep yes mm-hmm mm-hm mm uh-huh hmm right".split() else "link" if w[0] in "okay 'kay alright so well and but".split() else size
    g = "bye" if has(t, farewell) else "thanks" if has(t, ["thank you", "thanks", "thank"]) else size
    return {"F": f, "G": g, "S": "1-2" if len(w) <= 2 else "3-5" if len(w) <= 5 else "6-13" if len(w) <= 13 else "14+"}


people = {}
for f in sorted(pathlib.Path(sys.argv[1]).glob("*.jsonl")):
    if f.stem in ("en-AU", "en-CA"):
        continue
    for line in f.read_text(encoding="utf-8").splitlines():
        runs = {}
        for s in sorted(json.loads(line)["segments"], key=lambda s: (s["start"], s["end"])):
            t, r = clean(s["text"]), runs.setdefault(s["speaker_id"], [])
            if t:
                if r and s["start"] - r[-1][1] < .5:
                    r[-1] = (r[-1][0], max(r[-1][1], s["end"]), r[-1][2] + " " + t)
                else:
                    r.append((s["start"], s["end"], t))
        for p in runs:
            q = next(x for x in runs if x != p)
            people.setdefault((f.stem, p), []).append((q, runs[p], runs[q]))

rows = {}
for (accent, p), calls in people.items():
    clock, own, heard = 0., [], []
    for q, a, b in calls:
        own += [(s + clock, e + clock, t) for s, e, t in a]
        heard += [(s + clock, e + clock, t) for s, e, t in b]
        clock += max(x[1] for x in a + b) + 300
    starts, hs, everyone = [x[0] for x in own], [x[0] for x in heard], sorted(x[0] for x in own + heard)
    got = rows.setdefault((accent, p), [])
    for i, (s, e, t) in enumerate(own):
        j = bisect.bisect_right(hs, s)
        if j == len(hs) or hs[j] > e + 30:
            continue
        now = max(e, heard[j][1])
        nxt = own[i + 1][0] if i + 1 < len(own) else float("inf")
        if nxt <= now:
            continue
        m = bisect.bisect_right(everyone, now + 60)
        if m == len(everyone) or everyone[m] > now + 600:
            continue
        got.append((kinds(heard[j][2]), nxt > now + 60, kinds(t)["F"]))
every = [r for v in rows.values() for r in v]
print(len(every), "decisions,", sum(r[1] for r in every), "silences,", len(rows), "speakers")
for c in "FSG":
    for k in sorted({r[0][c] for r in every}):
        y = [r[1] for r in every if r[0][c] == k]
        print(f"   {c} {k:7s} {sum(y):4d}/{len(y):5d} {sum(y) / len(y):6.1%}")

partner = {}
for (a, p), calls in people.items():
    partner[a, p] = {(a, q[0]) for q in calls}
rng = random.Random(5)


def test(sample, c, turns=999):
    """largest |sum of (silent - mean of the date)| over kinds, in units of its spread when kinds are turned inside each tag"""
    names, dates = sorted({r[0][c] for _, v in sample for r in v}), {}
    for d, v in sample:
        dates.setdefault(d, []).extend(r[1] for r in v)
    mean = {d: sum(v) / len(v) for d, v in dates.items()}
    left = [[r[1] - mean[d] for r in v] for d, v in sample]
    table = []                                      # tag -> shift -> sum for each kind
    for (d, v), y in zip(sample, left):
        k, hot = [r[0][c] for r in v], [i for i, r in enumerate(v) if r[1]]
        cnt = {n: k.count(n) for n in names}
        table.append([[sum(k[(i + s) % len(k)] == n for i in hot) - mean[d] * cnt[n] for n in names] for s in range(len(k))])
    stat = lambda pick: [sum(t[s][i] for t, s in zip(table, pick)) for i in range(len(names))]
    real, null = stat([0] * len(table)), [stat([rng.randrange(len(t)) for t in table]) for _ in range(turns)]
    m = [sum(x) / turns for x in zip(*null)]
    sd = [(sum((v - a) ** 2 for v in x) / turns) ** .5 + 1e-9 for x, a in zip(zip(*null), m)]
    z = [(v - a) / s for v, a, s in zip(real, m, sd)]
    top = max(range(len(z)), key=lambda i: abs(z[i]))
    p = (1 + sum(max(abs(v - a) / s for v, a, s in zip(x, m, sd)) >= abs(z[top]) - 1e-9 for x in null)) / (turns + 1)
    return p, names[top], z[top] > 0


for times in (1, 3):
    found = {c: [] for c in "GFS"}
    for _ in range(100):
        used, sample = set(), []
        for d, need in enumerate(sorted(WHALE * times, key=max, reverse=True)):
            while True:
                a, pick, u = rng.choice(sorted({x[0] for x in rows})), [], set(used)
                for n in sorted(need, reverse=True):
                    fit = [x for x in sorted(rows) if x[0] == a and x not in u and len(rows[x]) >= n]
                    if fit:
                        x = rng.choice(fit)
                        i = rng.randrange(len(rows[x]) - n + 1)
                        pick.append((d, rows[x][i:i + n]))
                        u |= {x} | partner[x]
                if len(pick) == len(need):
                    sample, used = sample + pick, u
                    break
        for c in found:
            found[c].append(test(sample, c))
    print(f"x{times}:", "; ".join(f"{c} p <= .05 in {sum(p <= .05 for p, _, _ in v)}/100, on top " + ", ".join(
        f"{k}{'+' if u else '-'} {n}" for (k, u), n in sorted({(k, u): sum(p <= .05 and (k, u) == (a, b) for p, a, b in v) for _, k, u in v}.items()) if n) for c, v in found.items()), flush=True)
