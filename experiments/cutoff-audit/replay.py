"""One cohort of T-1085, evaluated at the original forecast times. See README."""
import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np


def pinned(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected bytes in {path.name}")
    return path


def module(path, digest):
    spec = importlib.util.spec_from_file_location(path.stem, pinned(path, digest))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def audit(folder):
    cc = module(folder / "tools/cutoff_check.py",
                "49164778a278c9340c706ae5df4ed1c812c1ae34c9336da889e71a69161e10cc")
    end = module(folder / "experiments/coda_end.py",
                 "f31a81b3557387b7375e5cd374f627c7ebc8d6cc0a47fe4bcd0980a6bff3cc4c")
    jc = end.module(folder, "t548/join_cycle.py")
    pinned(folder / "t548/join-cycle.sha256",
           "1e3a875c92f66419e6ab5e8367f34caae6c06287693031a4783c97415cd917aa")
    rows = jc.load(folder, jc.manifest())
    dates = jc.tag_dates(rows)
    excluded = jc.flag_duplicates(rows, dates)
    intervals, _, context, _ = jc.build(rows, dates, excluded)
    data = end.Data(end.other_views(jc, intervals, context, excluded))
    fixed = end.risk_rows(data)
    if (len(fixed["own"]), sum(fixed["is_start"])) != (103716, 1617):
        raise ValueError("Unexpected cohort")

    # Recover the exact target from integer ticks, not the floating-point query.
    cases = []
    pos = 0
    for v in data.views:
        for record in (r for r in intervals if r["tag"] == v["tag"]):
            if record["event"]:
                target = (record["E"] + record["L"]) / jc.U
                if rows[record["target"] - 2]["start"] != record["E"] + record["L"]:
                    raise ValueError("Target and end plus lag disagree in exact ticks")
                history = list(v["own"][data.listener[pos]])
                history.remove(target)
                cases.append(([{"start": t} for t in history], {"start": target},
                              data.E[pos] + data.L[pos]))
            pos += 1
    if len(cases) != 1617:
        raise ValueError("Unexpected number of insertions")

    def build(events, query):
        own = np.array(sorted(e["start"] for e in events))
        return {"own": float(np.log1p(end.recent(own, query, end.HISTORY, end.JUST)))}

    alerts = []
    for guard in (0, 1e-6):
        end.JUST = guard
        n, found = cc.sweep(build, cases, tick=0.001, history=("own",))
        print("guard", guard, "starts", n, "alerts", dict(found))
        leaks = found.pop(("the predicted event at the forecast time", "own"), 0)
        if found:
            raise ValueError("Unexpected control result")
        alerts.append(leaks)
    end.JUST = 0
    old = end.risk_rows(data)
    moved = fixed["own"] != old["own"]
    hit = int(np.sum(moved & fixed["is_start"]))
    controls = int(np.sum(moved & ~fixed["is_start"]))
    print("changed inputs on starts / comparisons", hit, controls)
    print("would leak with a strict float inequality", sum(t["start"] < q for _, t, q in cases))
    if alerts != [hit, 0] or not hit or controls:
        raise ValueError("Recheck guard or risk sets")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
