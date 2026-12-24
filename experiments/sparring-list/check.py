"""Boundary cases with invented marks. Does not open a source file."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import Clock, Gap, classify, histories, next_track, predict_next, shifts
from limits import Interval, count, fixed, opportunities, phase_report
from reading import linked, times


def check_a():
    a = (1200, 1300, 1400, 1500)
    b = (440, 740, 1040, 1340)
    c = Clock(1, 2000)
    assert predict_next((a, b), c, 1500) == (0, 1)
    assert predict_next((a, b), Clock(1, 2000, 60), 1500) == "order"
    assert predict_next((a, tuple(x+10 for x in b)), c, 1500) == (0, 0)  # exactly 50
    assert predict_next((a, tuple(x-40 for x in b)), c, 1500) == "projection"
    tracks = a + (1660,), b + (1570,)
    _, rows, result = next_track(tracks, c)
    assert len(rows) == result["issued_changes"] == 1 and result["gain"] == 1
    assert not result["support"] and not result["meets"]
    assert next_track((a, b), c)[0]["censored"] == 1
    assert next_track((a+(1570,), tracks[1]), c)[0]["tie"] == 1
    cells, info = opportunities(tracks, c)
    assert cells == [Interval(1500, 1500, True, 1)] and info["switch_targets"] == 1
    assert phase_report([(cells, 1)], [result])["scenes"][0]["max_changes"] == 1
    assert count([Interval(1500, 1750, False, 1)], 1, F(0)) == (1, 1, 1)
    assert count([Interval(1500, 1750, True, 1)], 1, F(0)) == (2, 2, 1)


def check_b():
    c = Clock(1, 2000)
    lost, rows = histories(0, (0, 100, 200, 300, 400, 550, 800), c)
    assert lost["history"] == 4 and lost["censored"] == 1
    assert [(r.p, r.y) for r in rows] == [(F(1, 2), 0), (F(1, 3), 1)]
    trial = Gap(0, 4, 500, 400, F(19, 20), 1)
    assert classify(trial, (360, 440, 500), c) == ("near", 0)
    assert classify(trial, (500, 510), c) == ("no recent", None)
    assert classify(trial, (359,), c)[0] == "middle"
    assert classify(trial, (320,), c)[0] == "far"
    assert trial.saving() == F(1, 400)
    assert fixed([trial]) == (F(1, 400), F(1, 20))
    grid = list(shifts((10, 50, 110), 10, 110))
    assert len(grid) == 100 and grid[0] == (10, 50, 110) and grid[1] == (11, 11, 51)
    assert grid[60] == (10, 70, 70)
    # Wrap at the first and last marks, using the longer original step.
    for span in (100, 139, 200):
        xs = (10, 50, 110)
        rotated = list(shifts(xs, 10, 110, span))
        assert rotated[0] == xs
        for j in range(1, 100):
            expected = sorted(10 + (t-10+F(j*span, 100)) % 100 for t in xs)
            assert list(rotated[j]) == expected


def check_input():
    key = (1, 400)
    row = dict(scene_id="scene3", track="3", final_ID="Ali", optical_subset="1",
               T_H0_loc=".401", acoustic_x_fov="7", ref_anat_x_fov="17")
    args = ("Ali", 3, 3)
    assert linked(key, {key: [row]}, [400], *args) == ("linked", 401, True)
    assert linked(key, {key: [row]}, [400, 403], *args)[0] == "isolation"
    assert linked(key, {key: [row, row]}, [400], *args)[0] == "key"
    assert times(((3, 4, 7), (6, 8)), (4, 7))[0] == ((0, 300), (200,))


def check_end():
    from fractions import Fraction as F
    from itertools import product
    from ending import deadline, sheet

    assert deadline((0, 600, 1200, 1800, 2400), 3300) == 1
    assert deadline((0, 600, 1200, 1800, 2400), 3299) is None
    # Compare the count recursion with all possible answers, including a capped case.
    for labels in (["near"]*10, ["near", "no recent", "near", "far", "middle", "near"]):
        for start in (F(1, 2), F(1, 20)):
            total = F(0)
            for answers in product((0, 1), repeat=len(labels)):
                weight, saving = F(1), F(0)
                for k, (label, y) in enumerate(zip(labels, answers)):
                    p = (sum(answers[:k])+2*start)/(k+2)
                    q = F(3 if label == "near" else 1, 20)
                    weight *= q if y else 1-q
                    if label == "near":
                        saving += (y-p)**2 - (y-min(p+F(1, 10), 1))**2
                total += weight*saving
            assert sheet(labels, start) == total


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    check_a()
    check_b()
    check_input()
    check_end()
    print("Invented checks passed")
