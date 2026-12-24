"""Regression checks for the table replay, including isolation from later outcomes."""
from pathlib import Path
import runpy

import numpy as np

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
rows = score["read_rows"]()
measure = score["measure"]


def replay(records):
    v = np.array([measure(r) for r in records], float)
    x = score["design"](np.clip(v[:, :5], -2.5, 2.5))
    block = np.array([r["block"] for r in records])
    fit = np.array([r["split"] == "fit" for r in records])
    assert set(block[fit]).isdisjoint(block[~fit])
    weights = score["weights"](len(v), score["groups"](block, fit))
    pred, _ = score["forecast"](x, v[:, -1], weights)
    return pred[~fit], x[~fit, -1], v[~fit, -1]


pred, flag, y = replay(rows)
assert (len(rows), len(y), sum(flag), flag @ y, sum(y)) == (1297, 865, 342, 151, 279)
np.testing.assert_array_equal(((pred >= .5) != y[:, None]).sum(0), [291, 261, 265])
for outcome in ("-1", "0", "1"):
    changed = [dict(r, next=outcome) if r["split"] != "fit" else r for r in rows]
    other, cue, switches = replay(changed)
    np.testing.assert_array_equal(other, pred)
    np.testing.assert_array_equal(cue, flag)
    if outcome == "0":
        assert not switches.any()
assert measure(dict(rows[0], own_last="0")) is None
tie = dict(rows[0], neighbours_x="0.3", neighbours_y="-0.1", axis_x="0.1", axis_y="0.3")
assert measure(tie)[4] == 0
print("OK. 865 later forecasts unchanged under all three outcome replacements.")
