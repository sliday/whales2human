"""Independent recount for the post-review onset/completion report."""
import csv
import hashlib
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as Q
from pathlib import Path

HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
T = Q("0.0001")
M = {"01":1,"1":1,"jan":1,"january":1,"02":2,"2":2,"feb":2,"february":2,
     "03":3,"3":3,"mar":3,"march":3,"מרץ":3,"04":4,"4":4,"apr":4,"april":4,"אפריל":4,
     "05":5,"5":5,"may":5,"מאי":5,"06":6,"6":6,"jun":6,"june":6,
     "07":7,"7":7,"jul":7,"july":7,"08":8,"8":8,"aug":8,"august":8,
     "09":9,"9":9,"sep":9,"sept":9,"september":9,"10":10,"oct":10,"october":10,
     "11":11,"nov":11,"november":11,"12":12,"dec":12,"december":12}
ONE_VIEW = {"sw106a","sw114b","sw119a","sw061b","sw078a","sw085a","sw090a","sw091a",
            "sw097a","sw100a","sw103a","sw115b","sw133a","sw134a"}
DATE_FOR_TAG = {"sw106a":"2014-04-16","sw114b":"2014-04-24","sw119a":"2014-04-29",
                "sw061b":"2015-03-02","sw078a":"2015-03-19","sw085a":"2015-03-26",
                "sw090a":"2015-03-31","sw091a":"2015-04-01","sw097a":"2015-04-07",
                "sw100a":"2015-04-10","sw103a":"2016-04-12","sw115b":"2016-04-24",
                "sw133a":"2016-05-12","sw134a":"2016-05-13"}


def dt(s):
    p = str(s or "").strip().lower().split("-")
    try:
        return date(int(p[2]), M[p[1]], int(p[0])).isoformat()
    except (ValueError, KeyError, IndexError):
        return None


def percentile(a, p):
    a = sorted(a); x = (len(a)-1)*p; i = int(x); j = min(i+1,len(a)-1)
    return a[i] + (a[j]-a[i])*(x-i)


def main(path):
    b = Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == HASH
    rows = list(csv.DictReader(b.decode("utf-8-sig").splitlines()))
    pairs, reject, seen = [], Counter(), set()
    for i, x in enumerate(rows):
        mode = x.get("pair_category", "")
        if mode not in ("overlap_pair", "reverse_overlap_pair"):
            continue
        try:
            j = int(Q(x[mode]))
        except Exception:
            reject["pointer"] += 1; continue
        if not 0 <= j < len(rows) or j == i:
            reject["index"] += 1; continue
        k = tuple(sorted((i,j)))
        if k in seen:
            reject["duplicate"] += 1; continue
        seen.add(k)
        y = rows[j]
        if j != i+1 or x["Tag"] != y["Tag"] or x["REC"] != y["REC"]:
            reject["row/tag/REC"] += 1; continue
        if {x["Focal"],y["Focal"]} != {"0.0","1.0"} or dt(x["Date"]) != dt(y["Date"]):
            reject["role/date"] += 1; continue
        a, c = Q(x["TsTo"]), Q(y["TsTo"])
        da, dc = Q(x["Duration"]), Q(y["Duration"])
        e, f = a+da, c+dc
        if da <= 0 or dc <= 0 or min(e,f)-max(a,c) <= T or abs(a-c) <= T or abs(e-f) <= T:
            reject["interval/tie"] += 1; continue
        pairs.append((x["Date"],x["Tag"],i,a,c,da,dc,(a-c)*(e-f)<0))

    # All rates are reconstructed with date and Tag-date containers, not shared code.
    def rates(sample):
        flips = [int(p[-1]) for p in sample]
        td = defaultdict(list)
        for p in sample: td[(dt(p[0]),p[1])].append(int(p[-1]))
        days = defaultdict(list)
        for (d,tag), vals in td.items(): days[d].append(statistics.mean(vals))
        return len(sample), sum(flips), statistics.mean(flips), statistics.mean(statistics.mean(v) for v in days.values()), td, days

    main = rates(pairs)
    assert main[:2] == (641,84)
    simple = [abs(p[5]-p[6])/(p[5]+p[6]) for p in pairs]
    null_td = defaultdict(list)
    for p,q in zip(pairs,simple): null_td[(dt(p[0]),p[1])].append(float(q))
    null_days = defaultdict(list)
    for (d,tag), vals in null_td.items(): null_days[d].append(statistics.mean(vals))
    null_pool = statistics.mean(simple)
    null_equal = statistics.mean(statistics.mean(v) for v in null_days.values())
    assert abs(float(null_pool)-0.1040381898) < 1e-9 and abs(float(null_equal)-0.1362990863) < 1e-9

    chosen = rates([p for p in pairs if p[1] in ONE_VIEW])
    assert chosen[:2] == (556,70)
    all_n = Counter((dt(p[0]),p[1]) for p in pairs)
    big = [p for p in pairs if all_n[(dt(p[0]),p[1])] >= 10]
    large = rates(big)
    assert large[:2] == (611,77)

    # Independent T-1886 reconstruction, common members for all three orderings.
    blocks = defaultdict(list)
    for i,r in enumerate(rows):
        if r.get("Tag") not in DATE_FOR_TAG: continue
        try:
            start, key, dur = Q(r["TsTo"]), Q(r["codaNUM2018"]), Q(r["Duration"])
            role = int(Q(r["Focal"]))
        except Exception: continue
        if role not in (0,1) or key <= 0 or key % 1 or dur <= 0: continue
        blocks[DATE_FOR_TAG[r["Tag"]]].append((start,key,role,dur,i))
    totals = Counter(); by_date = {}
    for day, items in blocks.items():
        items.sort(key=lambda z:(z[0],z[4])); chains=[]
        for item in items:
            if not chains or item[0]-chains[-1][-1][0] > Q(10): chains.append([])
            chains[-1].append(item)
        out=Counter()
        for chain in chains:
            n=len(chain)
            if len({v[0] for v in chain})<n or len({v[1] for v in chain})<n: continue
            if n<3 or len({v[2] for v in chain})<2: continue
            orders=[sorted(chain,key=lambda z:(z[0],z[4])),
                    sorted(chain,key=lambda z:(z[0]+z[3],z[0],z[4])),
                    sorted(chain,key=lambda z:(z[1],z[4]))]
            for lab,ordered in zip(("start","end","key"),orders):
                out[lab]+=sum(a[2]!=c[2] for a,c in zip(ordered,ordered[1:]))
            out["n"]+=n-1
        if out["n"]: by_date[day]=out
    totals["n"] = sum(v["n"] for v in by_date.values())
    for lab in ("start","end","key"): totals[lab]=sum(v[lab] for v in by_date.values())
    assert (totals["n"],totals["start"],totals["end"],totals["key"]) == (1965,1215,1220,104)
    date_rate={lab:statistics.mean(v[lab]/v["n"] for v in by_date.values()) for lab in ("start","end","key")}
    assert round(date_rate["end"]*100,2)==65.18

    print(f"independent check: primary={main[1]}/{main[0]} pooled={main[2]:.8%} equal_date={main[3]:.8%}")
    print(f"geometric epsilon=0 baseline: pooled={null_pool:.8%} equal_date={null_equal:.8%}")
    print(f"one-view/no size filter={chosen[1]}/{chosen[0]} equal_date={chosen[3]:.8%}; all-view Tag-date n>=10={large[1]}/{large[0]} Tag-date-balanced={large[3]:.8%}")
    print(f"T-1886 bridge start/end/key={totals['start']}/{totals['end']}/{totals['key']} over {totals['n']}; date fractions={date_rate}")
    print(f"pointer exclusions={dict(reject)}")


if __name__ == "__main__":
    main(sys.argv[1])
