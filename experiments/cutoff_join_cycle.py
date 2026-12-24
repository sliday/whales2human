"""T-548's real input builder under tools/cutoff_check.py, on made-up calls.

    python3 -I experiments/cutoff_join_cycle.py          both windows, and the file as it stands

The last input of join_cycle.design(own=True) counts the voice's own starts in the last 60 s. Its
window once ended at t, the moment that the model predicts (found in #1961). No recording is read.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
from cutoff_check import check, report  # noqa: E402

WINDOWS = {"up to and including t": "t - HORIZON, t)),)", "before t": "t - HORIZON, t - 1)),)"}
WEIGHTS = (0.5, 0.2, 0.1, -0.1, 0.3, 0.7)  # any fixed model will do


def load(window=None):
    """The module join_cycle, as it stands or with one of the two windows for the own starts."""
    path = HERE / "join_cycle.py"
    text = path.read_text(encoding="utf-8")
    present = [w for w in WINDOWS.values() if w in text]
    if len(present) != 1 or text.count(present[0]) != 1:
        raise SystemExit("join_cycle.py has changed: the window of the own starts was not found")
    if window:
        text = text.replace(present[0], WINDOWS[window])
    spec = importlib.util.spec_from_loader("join_cycle_under_test", loader=None)
    module = importlib.util.module_from_spec(spec)
    module.__file__ = str(path)
    exec(compile(text, str(path), "exec"), module.__dict__)
    return module


def builder(m):
    """events, query -> the six inputs and the model's score, through the module's own functions."""
    def build(events, query):
        rows = [dict(e, line=i, complete=True) for i, e in enumerate(events)]
        interval = {"tag": "x", "date": "d", "E": query["since"], "voice": query["voice"]}
        [(_, _, values)] = m.design([interval], [(0, [0], query["time"] - query["since"])],
                                    {"x": m.wearer_index(rows, set())}, {"x": m.other_index(rows, set())}, own=True)
        out = dict(zip(("z", "c", "w", "o", "q", "own"), values))
        out["score"] = sum(a * b for a, b in zip(WEIGHTS, values))
        return out
    return build


def example(m):
    """Forecast at 100 s for voice B, which called at 50 and 75 s."""
    s = m.U

    def call(start, voice="B", focal=0):
        return {"start": round(start * s), "end": round((start + 1) * s), "voice": voice, "focal": focal}
    return dict(events=[call(50), call(75), call(90, "C"), call(60, "A", 1)], target=call(100),
                query={"voice": "B", "since": 76 * s, "time": 100 * s}, tick=1, history=("own", "score"),
                cues={"z": call(100, "A", 1), "q": call(100, "C")}, later=[call(101), call(130, "A", 1)])


def main():
    for window in (*WINDOWS, None):
        m = load(window)
        print(f"own starts {window}:" if window else "join_cycle.py as it stands:")
        print("  " + report(check(builder(m), **example(m))).replace("\n", "\n  "))


if __name__ == "__main__":
    main()
