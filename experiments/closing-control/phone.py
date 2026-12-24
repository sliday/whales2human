"""Step two: does the closing-word test (T-1661) notice real goodbyes on the telephone? The test is imported unchanged.
Rules and constants: phone-plan.md. Inputs: AppTek Call-Center Dialogues, diarization/<accent>/metadata.jsonl saved as <accent>.jsonl; S19A.

phone.py APPTEK retag.csv counts   build accents: decisions, silences, heard kinds, never set against each other
phone.py APPTEK retag.csv gate     planted answers among strangers
phone.py APPTEK retag.csv truth    is there a link at all? all scoring calls, no forecast model
phone.py APPTEK retag.csv score    samples of the shape of the whale table
phone.py APPTEK retag.csv need     how much data the test needs
phone.py APPTEK retag.csv more     planned variants
"""
import collections
import json
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")            # one thread a process, several times faster
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import control as C  # noqa: E402

cw = C.cw
BUILD = "en-AU", "en-CA"
BYE = re.compile(r"\b(bye|goodbye|see you|see ya|take care|cheers|have a (very |really )?(good|great|nice|lovely|wonderful|fantastic|pleasant|blessed) (rest of (the|your) )?(day|one|evening|night|afternoon|morning|weekend|week))\b")
SHORT = re.compile(BYE.pattern.replace("take care|cheers|", ""))
THANK = re.compile(r"\b(thank you|thanks|thank)\b")
HELLO = re.compile(r"^(hello|hi|hey|good (morning|afternoon|evening|day))\b|\b(thank you|thanks) for (calling|contacting)\b|\bhow (can|may) i (help|assist)\b")
C.NAMES.update(G=("leave-taking", "thanks", "other, up to 5 words", "other, 6 words or more"),
               O=("greeting", "thanks", "other, up to 5 words", "other, 6 words or more"))
C.NAMES["H"] = C.NAMES["G"]
C.NAMES["M"] = ("leave-taking or thanks", "-", "other, up to 5 words", "other, 6 words or more")
PAUSE, LONG = 300.0, 1000.0


def code(run, how):
    text, n = run[2], len(run[2].split())
    if how in "FS":
        return C.code([0, 0, n, text.split()[0], None], how)
    word = dict(G=BYE, H=SHORT, M=BYE, O=HELLO)[how]
    return 0 if word.search(text) else (0 if how == "M" else 1) if THANK.search(text) else 2 if n <= 5 else 3


def read(path, join=C.PAUSE):
    """calls: accent, role -> speaker, speaker -> runs (start, end, text)"""
    out = []
    for f in sorted(path.glob("*.jsonl")):
        for line in open(f, encoding="utf-8"):
            talk, role = {}, {}
            for s in sorted(json.loads(line)["segments"], key=lambda s: (s["start"], s["end"])):
                text = " ".join(re.findall(r"[a-z']*[a-z][a-z']*", re.sub(r"\([^)]*\)", " ", s["text"].lower())))
                role[s["role"]] = s["speaker_id"]
                v = talk.setdefault(s["speaker_id"], [])
                if not text:
                    continue
                if v and s["start"] - v[-1][1] < join:
                    v[-1][1], v[-1][2] = max(v[-1][1], s["end"]), v[-1][2] + " " + text
                else:
                    v.append([s["start"], s["end"], text])
            assert len(role) == len(talk) == 2
            out.append(dict(accent=f.stem, role=role, talk=talk, end=max(v[-1][1] for v in talk.values() if v)))
    return out


def circles(calls):
    """speaker -> number of the circle of people who talk with each other, nearly always a pair"""
    up = {}
    def top(s):
        while up.setdefault(s, s) != s:
            s = up[s]
        return s
    for c in calls:
        a, b = c["role"].values()
        up[top(a)] = top(b)
    names = sorted({(c["accent"], top(s)) for c in calls for s in c["talk"]})
    return {s: [n for _, n in names].index(top(s)) for s in list(up)}, [a for a, _ in names]


def stranger(calls, by, accent, c, role):
    """the same role in the first call of the next circle of the accent that ends 120 s or more before or after this one"""
    same = [i for i, a in enumerate(accent) if a == c["accent"]]
    k = same.index(c["circle"])
    for i in same[k + 1:] + same[:k]:
        for o in by[i]:
            if abs(o["end"] - c["end"]) >= 120:
                return o["talk"][o["role"][role]], o["end"]
    raise SystemExit("no stranger")


def tables(calls, how, others="own", lost=0.0, seed=0, pause=PAUSE, role=None):
    """tag -> rows as closing_word.load gives them. others: own, 'start' or 'end' (a stranger, aligned there)
    lost: share of the pauses between calls that last LONG and not `pause`"""
    who, accent = circles(calls)
    by, D, rng = collections.defaultdict(list), {}, np.random.default_rng([31, seed])
    for c in calls:
        c["circle"] = who[next(iter(c["talk"]))]
        by[c["circle"]].append(c)
    for s in sorted(who):
        rows, off = [], 0.0
        for c in by[who[s]]:
            if s not in c["talk"]:
                continue
            mine = next(r for r, q in c["role"].items() if q == s)
            if role and mine != role:
                continue
            other = next(r for r in c["role"] if r != mine)
            if others == "own":
                rest = c["talk"][c["role"][other]]
            else:
                v, end = stranger(calls, by, accent, c, other)
                move = c["end"] - end if others == "end" else 0.0
                rest = [[a + move, b + move, t] for a, b, t in v if a + move >= 0 and b + move <= c["end"] + 1e-6]
            rows += [[a + off, b + off, w, code((a, b, t), how), 1, 0] for w, v in ((1, c["talk"][s]), (0, rest)) for a, b, t in v]
            off += c["end"] + (LONG if rng.random() < lost else pause)
        if rows:
            D[f"ph{who[s]:03d}{s}"] = np.array(sorted(rows))
    return D


def world(calls, pool, how, others="own", back=True, opt={}, **kw):
    D = tables(calls, how, others, **kw)
    return C.decided(D, pool, **opt), C.decided({t: cw.mirror({t: v})[t] for t, v in D.items()}, pool, **opt) if back else None


def draw(rng, have, accent, whales):
    """[(tag, first, how many, date)]: a date is one accent, no circle of people twice in a draw"""
    used, out = set(), []
    for date, need in enumerate(sorted(whales, key=max, reverse=True)):
        for _ in range(500):
            a, pick = rng.choice(sorted(set(accent))), []
            for n in sorted(need, reverse=True):
                fit = [t for t in sorted(have) if accent[int(t[2:5])] == a and len(have[t]) >= n and t[2:5] not in used | {p[0][2:5] for p in pick}]
                if fit:
                    t = fit[rng.integers(len(fit))]
                    pick.append((t, int(rng.integers(0, len(have[t]) - n + 1)), n, date))
            if len(pick) == len(need):
                out += pick
                used |= {p[0][2:5] for p in pick}
                break
        else:
            raise SystemExit("no accent fits")
    return out


def dated(pick, f):
    """rows with the date of the draw written into the name of the tag, where the scorer reads it"""
    return [(f"ph{d:03d}{t[2:]}", *r[1:]) for t, i, n, d in pick for r in f([(t, i, n)])]


def batch(pool, have, back, accent, whales, seed, draws=100, n=cw.DRAWS):
    rng, jobs = np.random.default_rng(seed), []
    for i in range(draws):
        pick = draw(rng, have, accent, whales)
        jobs.append((dated(pick, lambda p: C.rows_of(have, p)), dated(pick, lambda p: C.back_of(back, have, p)) if back else None, [seed, i], n))
    return pool.map(C.verdict, jobs, chunksize=1)


def truth(calls, pool, how, say=False, mirror=False):
    """kinds that pass the gate: kind -> direction. mirror: the question is asked of the talk read backwards"""
    rng, H, good = np.random.default_rng(20261225), {}, {}
    for q, o in (("people", "own"), ("start", "start"), ("end", "end")):
        have, back = world(calls, pool, how, o)
        if mirror:
            have, back = back, have
        H[q] = C.contrasts(have)
        if q == "people":
            H["back"], rows = C.contrasts(back), [r for v in have.values() for r in v]
    groups = sorted(H["people"])
    full, halves = {q: C.spread(H[q], groups, rng) for q in H}, [C.spread(H["people"], groups[i::2], rng)[0] for i in (0, 1)]
    y, k = np.array([r[4] for r in rows]), np.array([r[2] for r in rows])
    if say:
        print(f"\n{how}{', backwards' if mirror else ''}: {len(rows)} decisions, {y.sum()} silences, {len(groups)} circles. Points: silences after this kind minus after the others, same person and own kind")
    for c in range(4):
        if not (k == c).any():
            continue
        v = {q: (100 * full[q][0][c], 100 * full[q][1][:, c]) for q in full}
        (d, ci), (s, si), h = v["people"], v["start"], [100 * x[c] for x in halves]
        if abs(d) >= 2 and ci[0] * ci[1] > 0 and h[0] * d > 0 and h[1] * d > 0 and abs(s) <= 1 and si[0] <= 0 <= si[1]:
            good[c] = int(np.sign(d))
        if say:
            print(f"   {C.NAMES[how][c]:24s} silent {y[k == c].sum():4d}/{(k == c).sum():5d} ({y[k == c].mean():5.1%})  halves {h[0]:+.1f} {h[1]:+.1f}  "
                  + "  ".join(f"{q} {a:+.1f} ({b[0]:+.1f} to {b[1]:+.1f})" for q, (a, b) in v.items()) + f"  {'PASSES' if c in good else '-'}", flush=True)
    return good


def main():
    path, whale, what = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    every = read(path)
    calls = [c for c in every if (c["accent"] in BUILD) == (what == "counts")]
    accent, whales, rng = circles(calls)[1], C.shape(whale), np.random.default_rng(20261226)
    with Pool(os.cpu_count()) as pool:
        if what == "counts":
            print(len(calls), "calls,", len(circles(calls)[0]), "speakers; all", len(every))
            for how in "FSGO":
                for o in ("own", "start", "end"):
                    have, back = world(calls, pool, how, o)
                    R, B = ([r for v in h.values() for r in v] for h in (have, back))
                    print(how, o, len(R), "decisions", sum(r[4] for r in R), "silences; backward", len(B), sum(r[4] for r in B), "; heard", np.bincount([r[2] for r in R], minlength=4))
            for p in (120.0, 590.0, 1000.0):
                have, _ = world(calls, pool, "F", back=False, pause=p)
                print("pause", p, sum(map(len, have.values())), "decisions", sum(r[4] for v in have.values() for r in v), "silences")
        if what == "gate":
            for how in "FSG":
                have, _ = world(calls, pool, how, "start", False)
                for c in range(4):
                    jobs = [(dated(draw(rng, have, accent, whales), lambda p: C.rows_of(have, p)), c, .2, False, [9, c, i]) for i in range(40)]
                    print(f"{how}: +20% after {C.NAMES[how][c]:24s} found {sum(b for a, b in pool.map(C.planted, jobs))}/40", flush=True)
                jobs = [(dated(draw(rng, have, accent, whales), lambda p: C.rows_of(have, p)), 0, 0, False, [10, i]) for i in range(40)]
                print(f"{how}: nothing planted, p <= .05 in {sum(a for a, b in pool.map(C.planted, jobs))}/40", flush=True)
        if what == "truth":
            for how, m in (("F", False), ("S", False), ("G", False), ("O", True)):
                print("   ->", truth(calls, pool, how, True, m) or "VOID")
        if what == "score":
            for how in "GFS":
                good = truth(calls, pool, how)
                print(f"\n{how}, kinds people follow: {({C.NAMES[how][c]: s for c, s in good.items()}) or 'none, VOID'}")
                for o in ("own", "start", "end"):
                    have, back = world(calls, pool, how, o)
                    for times in (1, 3):
                        C.tell(f"{dict(own='people', start='strangers from the start', end='strangers, same end')[o]}, x{times}", batch(pool, have, back, accent, whales * times, 1), good)
                for name, share in (("30% of the pauses too long", .3), ("all pauses too long", 1.0)):
                    R = []
                    for w in range(4):
                        have, back = world(calls, pool, how, lost=share, seed=w)
                        R += batch(pool, have, back, accent, whales, 20 + w, 25)
                    C.tell(name, R, good)
            good, (have, back) = truth(calls, pool, "O", mirror=True), world(calls, pool, "O")
            print(f"\nO, read backwards, kinds: {({C.NAMES['O'][c]: s for c, s in good.items()}) or 'none, VOID'}")
            C.tell("people backwards, x1", batch(pool, back, have, accent, whales, 1), good)
        if what == "need":
            for how in "FSG":
                good = truth(calls, pool, how)
                print(f"\n{how}")
                for o in ("own", "start"):
                    n = "people" if o == "own" else "strangers"
                    have, back = world(calls, pool, how, o)
                    C.tell(f"{n}, x2", batch(pool, have, back, accent, whales * 2, 4, 40, 999), good)
                    whole = sum(map(len, have.values()))
                    for size in (2300, 4600, 9200, whole):
                        jobs = []
                        for i in range(40 if size < whole else 1):
                            pick = [(t, int(rng.integers(0, len(v) - m + 1)), m) for t, v in have.items() for m in [max(1, round(len(v) * size / whole))]]
                            jobs.append((C.rows_of(have, pick), C.back_of(back, have, pick), [5, size, i], 999))
                        C.tell(f"{n}, {size} from all speakers", pool.map(C.verdict, jobs, chunksize=1), good)
        if what == "more":
            G = {how: truth(calls, pool, how) for how in "FSG"}
            raw = [c for c in read(path, 0.0) if c["accent"] not in BUILD]
            for how in "FSG":
                print()
                for name, use, opt, kw in (("silence of 30 s", calls, dict(quiet=30.0), {}), ("silence of 120 s", calls, dict(quiet=120.0), {}), ("wait of 10 s", calls, dict(wait=10.0), {}),
                                           ("segments as they are", raw, {}, {})):
                    have, back = world(use, pool, how, opt=opt, **kw)
                    C.tell(f"{how} {name}", batch(pool, have, back, accent, whales, 2), G[how])
            print()
            for how in "HM":
                good, (have, back) = truth(calls, pool, how, True), world(calls, pool, how)
                C.tell({"H": "without cheers, take care", "M": "leave-taking and thanks as one"}[how], batch(pool, have, back, accent, whales, 2), good)
            for r in ("agent", "customer"):
                D = tables(calls, "G", role=r)
                H = C.contrasts(C.decided(D, pool))
                d, ci = C.spread(H, sorted(H), rng)
                print(f"listener is the {r}: after leave-taking {100 * d[0]:+.1f} points ({100 * ci[0, 0]:+.1f} to {100 * ci[1, 0]:+.1f}), after thanks {100 * d[1]:+.1f} ({100 * ci[0, 1]:+.1f} to {100 * ci[1, 1]:+.1f})")
            H = C.contrasts(world(calls, pool, "G", back=False)[0])
            for a in sorted(set(accent)):
                d, _ = C.spread(H, [g for g in sorted(H) if accent[int(g)] != a], rng)
                print(f"without {a}: after leave-taking {100 * d[0]:+.1f}, after thanks {100 * d[1]:+.1f}")


if __name__ == "__main__":
    main()
