"""Independent Hopcroft–Karp checker for the private T-548 cue/event graph."""
import json
import sys
from collections import deque
from pathlib import Path


def max_matching(edge_map):
    events = sorted(edge_map, key=int)
    adjacent = {e: edge_map[e] for e in events}
    left, right, distance = {}, {}, {}

    def layer():
        q = deque()
        found = False
        for e in events:
            if e not in left:
                distance[e] = 0
                q.append(e)
            else:
                distance[e] = None
        while q:
            e = q.popleft()
            for c in adjacent[e]:
                other = right.get(c)
                if other is None:
                    found = True
                elif distance[other] is None:
                    distance[other] = distance[e] + 1
                    q.append(other)
        return found

    def augment(e):
        for c in adjacent[e]:
            other = right.get(c)
            if other is None or (distance.get(other) == distance[e] + 1 and augment(other)):
                old = left.get(e)
                if old is not None and old != c:
                    right.pop(old, None)
                left[e] = c
                right[c] = e
                return True
        distance[e] = None
        return False

    flow = 0
    while True:
        if not layer():
            return flow
        for e in events:
            if e not in left and augment(e):
                flow += 1


def verify_groups(data, observed_count, rotation_counts):
    all_events = set(data["observed"])
    graphs = [data["observed"], *data["rotations"]]
    for unit, groups in data.get("groups", {}).items():
        covered = [str(eid) for ids in groups.values() for eid in ids]
        if len(covered) != len(all_events) or set(covered) != all_events:
            raise ValueError(f"{unit} groups do not partition the eligible events")
        totals = [0] * len(graphs)
        for name, ids in sorted(groups.items()):
            keys = [str(eid) for eid in ids]
            scores = [max_matching({key: graph[key] for key in keys}) for graph in graphs]
            for i, count in enumerate(scores):
                totals[i] += count
            mean = sum(scores[1:]) / len(rotation_counts)
            print(f"{unit} {name} events={len(ids)} observed={scores[0]} rotation_mean={mean:.6f}")
        if totals != [observed_count, *rotation_counts]:
            raise ValueError(f"{unit} group counts do not sum to the full matching counts")


def main(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    obs = max_matching(data["observed"])
    vals = [max_matching(x) for x in data["rotations"]]
    p = (1 + sum(x >= obs for x in vals)) / (len(vals) + 1)
    print(f"independent Hopcroft-Karp: observed={obs}; rotations={len(vals)}; "
          f"mean={sum(vals)/len(vals):.6f}; p_upper={p:.6f}; "
          f"matches={sum(x == obs for x in vals)}")
    verify_groups(data, obs, vals)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I experiments/join_cycle_opportunity_cap_check.py PRIVATE_EDGE_GRAPH.json")
    main(sys.argv[1])
