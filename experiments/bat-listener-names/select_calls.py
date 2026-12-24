"""Choose the recordings from labels and times alone. No sound is opened.

usage: python3 -I select_calls.py DATA_DIR ZIPDIR.json OUT.csv
"""
import collections, csv, json, sys
from datetime import datetime, timedelta
import random

TREAT = {"16", "17", "18", "19", "20"}   # colonies of young bats, Dec 2012 to Feb 2014
SKIP = {0, 6, 9}                          # unknown, isolation of pups, mating protest
GAP, SPAN = 600, 3600                     # a block: gaps up to 10 min, at most 60 min long
MIN_RUNS = 10                             # a partner needs this many runs from the caller
PER_RUN = 2                               # recordings taken from the start of a run
VOICE = 50000                             # 200 ms of voice at 250 kHz
BIG, BIG_NIGHTS = 215, 45                 # bat 215 has far the most calls: 45 nights drawn
SEED = 20261224


def blocks_of(rows):
    """rows: (time, partner, ...) of one caller, context, night, microphone."""
    rows = sorted(rows, key=lambda x: (x[0], x[2]))
    out = []
    for x in rows:
        if out and (x[0] - out[-1][-1][0]).total_seconds() <= GAP and (x[0] - out[-1][0][0]).total_seconds() <= SPAN:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def runs_of(block):
    out = []
    for x in block:
        if out and out[-1][-1][1] == x[1]:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def main(data, zipdir, out):
    z = json.load(open(zipdir))
    entry = {(k, e[0]): e for k, v in z.items() for e in v["entries"]}
    info = {r[0]: r for r in csv.reader(open(data + "/FileInfo.csv"))}
    ann = list(csv.DictReader(open(data + "/Annotations.csv")))
    per = collections.Counter(a["FileID"] for a in ann)
    ex, good = collections.Counter(), []
    for a in ann:
        e, d, c = int(a["Emitter"]), int(a["Addressee"]), int(a["Context"])
        r = info[a["FileID"]]
        if r[1] not in TREAT:
            continue
        ex["0 labelled in treatments 16-20"] += 1
        if e <= 0 or d <= 0 or e == d:
            ex["1 caller or partner not sure"] += 1; continue
        if c in SKIP:
            ex["2 situation unknown, isolation or mating protest"] += 1; continue
        if per[a["FileID"]] > 1:
            ex["3 more than one label in the recording"] += 1; continue
        v = [int(x) for x in r[6:] if x.strip()]
        if len(v) < 2:
            ex["4 no voice times"] += 1; continue
        t = datetime.fromisoformat(r[5]); n = (t - timedelta(hours=12)).date().isoformat()
        good.append(((e, r[1], c, n, r[4]), (t, d, a["FileID"], r[3], r[2], v)))
    drop = set()
    while True:                           # drop rare partners until nothing changes
        cells = collections.defaultdict(list)
        for k, x in good:
            if (k[0], x[1]) not in drop:
                cells[k].append(x)
        bl = [(k, b) for k, v in cells.items() for b in blocks_of(v) if len({x[1] for x in b}) > 1]
        cnt = collections.Counter((k[0], r[0][1]) for k, b in bl for r in runs_of(b))
        have = {(k[0], x[1]) for k, x in good} - drop
        new = {p for p in have if cnt[p] < MIN_RUNS}
        if not new:
            break
        drop |= new
    ex["5 calls to partners with fewer than 10 runs"] = sum((k[0], x[1]) in drop for k, x in good)
    ex["6 calls left before blocks"] = sum((k[0], x[1]) not in drop for k, x in good)
    ex["7 calls in blocks with two partners or more"] = sum(len(b) for k, b in bl)
    nights = sorted({k[3] for k, b in bl if k[0] == BIG})
    keep = set(random.Random(SEED).sample(nights, min(BIG_NIGHTS, len(nights))))
    bl = [(k, b) for k, b in bl if k[0] != BIG or k[3] in keep]
    ex["8 calls after drawing 45 nights of bat 215"] = sum(len(b) for k, b in bl)
    bl.sort(key=lambda q: (q[0], q[1][0][0]))
    w = csv.writer(open(out, "w")); tot = n = 0
    w.writerow("file_id caller partner treatment context night channel time block run folder name bytes need voice".split())
    tab = collections.defaultdict(collections.Counter); pn = collections.defaultdict(collections.Counter); nn = collections.defaultdict(set)
    for i, (k, b) in enumerate(bl):
        tab[k[0]]["blocks"] += 1; nn[k[0]].add(k[3])
        for j, r in enumerate(runs_of(b)):
            tab[k[0]]["runs"] += 1; pn[k[0]][r[0][1]] += 1
            for x in r[:PER_RUN]:
                en = entry[(x[3], x[4])]; s = 0; v = x[5]
                for q in range(0, len(v) - 1, 2):
                    g = min(v[q + 1] - v[q], VOICE - s); s += g; end = v[q] + g
                    if s >= VOICE:
                        break
                need = min(en[3], 64 + 2 * end)
                by = min(en[2], int(en[2] * need / en[3] * 1.1) + 2000)
                w.writerow([x[2], k[0], x[1], k[1], k[2], k[3], k[4], x[0].isoformat(), i, j, x[3], x[4], by, need, " ".join(map(str, v))])
                tot += by; n += 1; tab[k[0]]["taken"] += 1; tab[k[0]]["context %d" % k[2]] += 1
    for a in sorted(ex): print(a, ex[a])
    print("recordings to read", n, "MB", round(tot / 1e6, 1))
    for c in sorted(tab): print(c, "nights", len(nn[c]), dict(tab[c]), "runs by partner", dict(sorted(pn[c].items())))
    print("sums", dict(sum(tab.values(), collections.Counter())), "caller-nights", sum(map(len, nn.values())), "nights", len(set().union(*nn.values())))


main(*sys.argv[1:])
