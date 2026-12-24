"""Second count of the main numbers from bouts.csv and dives.csv alone, written apart from budget.py: no arrays, exact seconds.

    python3 recount.py BOUTS_CSV"""
import collections, csv, pathlib, statistics as st, sys

here = pathlib.Path(__file__).parent
name = {r["tag"]: r["whale"] or r["tag"] for r in csv.DictReader(open(here / "clock.csv"))}
sec, tot, every, whole = (collections.Counter() for _ in range(4))
runs, last = collections.defaultdict(list), {}
for r in csv.DictReader(open(sys.argv[1])):
    w, n = name[r["tag"]], int(r["end_s"]) - int(r["start_s"])
    group = "deep" if r["phase"] in ("descent", "bottom", "ascent") else r["phase"]
    every[w, group] += n
    whole[w] += n
    if r["tag_position"] == "ok":
        tot[w] += n
        sec[w, "rest" if r["behaviour"] == "drift_rest" else "deep" if group == "deep" else "level" if r["behaviour"] == "level_at_surface" else "other"] += n
    q = runs[r["tag"]]                      # deep dives again, from the phases this time
    if q and q[-1][2] == group:
        q[-1][1] = int(r["end_s"])
    else:
        q.append([int(r["start_s"]), int(r["end_s"]), group])
for k in ("rest", "level", "other", "deep"):
    print(f"{k:6s} {st.mean(100 * sec[w, k] / tot[w] for w in tot if tot[w] >= 7200):.1f}% of valid time, {sum(tot[w] >= 7200 for w in tot)} whales")
for k in ("surface", "shallow", "deep"):
    print(f"{k:8s} {st.mean(100 * every[w, k] / whole[w] for w in whole if whole[w] >= 7200):.1f}% of all time on the whale, {sum(whole[w] >= 7200 for w in whole)} whales")
length, depth = collections.defaultdict(list), collections.defaultdict(list)
deepest = {(r["tag"], int(r["start_s"])): int(r["max_depth_m"]) for r in csv.DictReader(open(here / "dives.csv"))}
for tag, q in runs.items():
    for i, (a, b, g) in enumerate(q):
        if g == "deep" and 0 < i < len(q) - 1:
            length[name[tag]].append((b - a) / 60)
            depth[name[tag]].append(deepest[tag, a])
print(f"deep dives {sum(map(len, length.values()))}, {len(length)} whales, {st.mean(map(st.mean, length.values())):.1f} min, {st.mean(map(st.mean, depth.values())):.1f} m")
