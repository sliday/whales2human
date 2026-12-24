"""Separate review of T-2555, written from the text of plan.md. No code shared with score.py, posthoc.py or check.py.

python3 -I experiments/who-calls/check_review.py FILE.xlsx      standard library only

Part A follows the plan. Part B was chosen by the reviewer after the results were known.
"""
import hashlib
import itertools
import random
import statistics as st
import sys
import xml.dom.minidom as dom
import zipfile

GROUPS = {"KS-1": {"CEB", "PAS", "PON"}, "KS-2": {"DEE", "MOG", "DNG"},
          "PD": {"FRE", "RID", "BIG", "NAT", "WAB"}, "SMO": {"SMO"}, "COO": {"COO"}, "URC": {"URC"}}
T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262}


def table(path):
    print("SHA-256", hashlib.sha256(open(path, "rb").read()).hexdigest())
    z = zipfile.ZipFile(path)
    grab = lambda node: "".join(t.firstChild.data for t in node.getElementsByTagName("t") if t.firstChild)
    shared = [grab(s) for s in dom.parseString(z.read("xl/sharedStrings.xml")).getElementsByTagName("si")]
    lines = []
    for r in dom.parseString(z.read("xl/worksheets/sheet1.xml")).getElementsByTagName("row"):
        d = {}
        for c in r.getElementsByTagName("c"):
            v = c.getElementsByTagName("v")
            if v:
                raw = v[0].firstChild.data
                d[c.getAttribute("r").rstrip("0123456789")] = (shared[int(raw)] if c.getAttribute("t") == "s" else raw).strip()
        lines.append(d)
    num = lambda s: None if s == "NA" else float(s)
    rows = []
    for d in lines[1:]:
        heard = set(d["D"].split())
        home = [g for g, m in GROUPS.items() if heard & m]
        rows.append(dict(id=d["A"], who=d["B"], sound=(d["B"], round(float(d["H"]), 2)), males=len(heard),
                         group=home[0] if len(home) == 1 else None, mate=d["P"] == "second", first=d["G"] == "1",
                         fem="female" in d["E"], femnote="female" in d["T"].lower(), sri=float(d["Q"]),
                         sec=num(d["L"]), delay=num(d.get("K", "NA")), dur=float(d["H"]),
                         any=d["I"] == "1" or d["J"] == "1", turn=d["O"] == "1",
                         crowd="other" in d["E"], hunt="forag" in d["T"].lower()))
    return rows


def pairs(rows, key):
    out = {}
    for k in sorted({r[key] for r in rows if r[key] is not None}):
        side = [[r["sec"] for r in rows if r[key] == k and r["mate"] is m and r["sec"] is not None] for m in (True, False)]
        if all(side):
            out[k] = st.fmean(side[0]) - st.fmean(side[1])
    return out


def chance(d):
    v = list(d.values()); goal = sum(v) - 1e-9
    n = [sum(x if k >> i & 1 else -x for i, x in enumerate(v)) for k in range(2 ** len(v))]
    return sum(x >= goal for x in n) / len(n), sum(abs(x) >= abs(goal) for x in n) / len(n)


def line(name, d):
    v = list(d.values())
    if len(v) < 2:
        print(f"  {name}: too few ({d})"); return
    m = st.fmean(v); h = T975[len(v) - 1] * st.stdev(v) / len(v) ** .5; p = chance(d)
    print(f"  {name}: n {len(v)}, {m:+.2f} s, 95% {m - h:+.1f} to {m + h:+.1f}, positive {sum(x > 0 for x in v)}, p one-sided {p[0]:.4f}, two-sided {p[1]:.4f}")


def three(rows):
    return pairs(rows, "who"), pairs(rows, "group"), pairs([r for r in rows if r["first"]], "who")


def yes(rows):
    return all(d and sum(d.values()) > 0 and chance(d)[0] <= .05 for d in three(rows))


def report(title, rows):
    print(title)
    for n, d in zip(("G1 same caller", "G2 same listener group", "G3 first of the day"), three(rows)):
        line(n, d)
    print("  rule:", "YES" if yes(rows) else "not YES")


R = table(sys.argv[1])
print("\nA. FROM THE PLAN")
for m in (True, False):
    s = [r for r in R if r["mate"] is m]; q = [r["sec"] for r in s if r["sec"] is not None]
    print(f"  {'team mate' if m else 'other ally'}: {len(s)} trials, any {sum(r['any'] for r in s)}, turned {sum(r['turn'] for r in s)}, seconds {st.fmean(q):.2f} (n {len(q)}), first of day {sum(r['first'] for r in s)}, female {sum(r['fem'] for r in s)}")
report("as planned", R)
known = {m: [r["sec"] for r in R if r["mate"] is m and r["sec"] is not None] for m in (True, False)}
report("missing filled against the claim", [{**r, "sec": r["sec"] if r["sec"] is not None else (min(known[True]) if r["mate"] else max(known[False]))} for r in R])
report("no female in column E", [r for r in R if not r["fem"]])
report("one male", [r for r in R if r["males"] == 1])
print("pairs with an other ally at least as close:", sum(b["sri"] >= a["sri"] for a in R if a["mate"] for b in R if not b["mate"]))

print("\nB. CHOSEN BY THE REVIEWER, AFTER THE RESULTS")
sounds = {}
for r in R:
    sounds.setdefault(r["who"], {}).setdefault(r["dur"], []).append(("mate " if r["mate"] else "other ") + r["id"])
print("whistle lengths by caller; the article says 27 different recordings in 40 playbacks, 1 to 3 per caller")
for w, d in sorted(sounds.items()):
    print("  ", w, "; ".join(f"{k} s: {', '.join(v)}" for k, v in sorted(d.items())))
print("   caller and length combinations:", sum(len(d) for d in sounds.values()))
both = {k for k in {r["sound"] for r in R} if len({r["mate"] for r in R if r["sound"] == k and r["sec"] is not None}) == 2}
print("   callers in G1 with at least one length used for both kinds:", sorted({k[0] for k in both}))
line("same caller AND same length, one value per caller", pairs([r for r in R if r["sound"] in both], "who"))
line("the same, first of the day", pairs([r for r in R if r["sound"] in {k for k in both if len({q['mate'] for q in R if q['sound'] == k and q['first'] and q['sec'] is not None}) == 2} and r["first"]], "who"))
print("notes that name a female, column E does not:", [(r["id"], "mate" if r["mate"] else "other", r["sec"]) for r in R if r["femnote"] and not r["fem"]])
report("no female in column E or in the notes", [r for r in R if not r["fem"] and not r["femnote"]])
print("  (PB33: female near before the sound; PB20 and PB26: the note places her after the sound, so dropping them may itself lower the difference)")
report("no female in column E, and without PB33", [r for r in R if not r["fem"] and r["id"] != "PB33"])
report("no female in column E, and without PB26", [r for r in R if not r["fem"] and r["id"] != "PB26"])
print("one male tested, column E names other males present:", [(r["id"], "mate" if r["mate"] else "other", r["sec"]) for r in R if r["males"] == 1 and r["crowd"]])
report("one male tested and no other males present", [r for r in R if r["males"] == 1 and not r["crowd"]])
for f in (True, False):
    print("  " + ("female" if f else "no female") + " in column E:", {("mate" if m else "other"): sorted(r["sec"] for r in R if r["fem"] is f and r["mate"] is m and r["sec"] is not None) for m in (True, False)})
print("notes with 'forag':", " ".join(r["id"] for r in R if r["hunt"]))
d = [[r["delay"] for r in R if r["mate"] is m and r["delay"] is not None] for m in (True, False)]
gap = st.fmean(d[0]) - st.fmean(d[1]); se = (st.variance(d[0]) / len(d[0]) + st.variance(d[1]) / len(d[1])) ** .5
print(f"delay: means {st.fmean(d[0]):.2f} and {st.fmean(d[1]):.2f}, medians {st.median(d[0])} and {st.median(d[1])}; difference {gap:+.2f} s, 95% about {gap - 2.04 * se:+.1f} to {gap + 2.04 * se:+.1f}")
s2 = (st.variance(known[True]) + st.variance(known[False])) / 2; g = st.fmean(known[True]) - st.fmean(known[False])
print(f"trials of each kind for 80% power, seconds as scored: {2 * 2.8016 ** 2 * s2 / g ** 2:.1f} at the seen size {g:.1f} s; {2 * 2.8016 ** 2 * s2 / 19.4 ** 2:.1f} at 19.4 s (no female, G1)")

print("made-up trials without any effect of the caller, 2,000 each: share of YES")


def world(rng, female, second, recording=0.0, base=40, noise=22):
    L = {g: rng.gauss(0, 8) for g in GROUPS}; W = {r["who"]: rng.gauss(0, 8) for r in R}
    S = {k: rng.gauss(0, recording) for k in sorted({r["sound"] for r in R})}
    out = []
    for r in R:
        v = base + W[r["who"]] + S[r["sound"]] + L.get(r["group"], 0) + (0 if r["first"] else second) + rng.gauss(0, noise)
        out.append({**r, "sec": None if r["sec"] is None else max(0, v * (female if r["fem"] else 1))})
    return out


for name, kw in (("females halve the reaction", dict(female=.5, second=0)), ("females stop it", dict(female=0, second=0)),
                 ("females halve it and second playback -20 s", dict(female=.5, second=-20)),
                 ("females stop it and second playback -20 s", dict(female=0, second=-20)),
                 ("recordings differ, spread 25 s", dict(female=1, second=0, recording=25))):
    rng = random.Random("review " + name)
    print(f"  {name}: {sum(yes(world(rng, **kw)) for _ in range(2000)) / 2000:.1%}")
