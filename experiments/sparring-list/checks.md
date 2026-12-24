# Checks before interpretation

Use the scenes, tracks, times and exact comparisons from [the rules](forecast.md), and the same units of milliseconds.

## Before any new score

**Version and labels**. Check each file in [the manifest](sources.sha256). Check all 835 and 458 validated rows of 081356 and 085452 respectively for numeric times in [0, 96541.875) ms and correct session. Check the [complete track counts](forecast.md) before clipping.

Apply the [#2545 link check](https://github.com/Shalimov04/whales2human/blob/6adb8bc24fc14cfef11a620b009b990e5ce7f5ec/experiments/sparring-raw-plan.md) to all 332 selected marks. Require exactly one optical record with matching session and `T_H0_clust` equal to `T_H0`. Then require matching literal `scene_id` of `scene3` or `scene8`, numeric `track`, `final_ID` by name and `optical_subset` exactly the text `1`. Require finite `T_H0_loc` within 1 ms inclusive, then no other validated mark within 3 ms inclusive on any track in that session. Missing fields fail that link. Require 247 linked marks, with earlier losses of 71, 3 and 11 in that order before isolation, zero at isolation. Flag a linked mark when the reported acoustic and reference horizontal positions (`acoustic_x_fov`, `ref_anat_x_fov`) are both finite and differ by at most 10° inclusive.

**Graphs**. Apply the [origin check](forecast.md) and repeat the [T-678](../sparring-clock-plan.md) comparisons at the measured column centres with its one-column separation for A. Require the following results before proceeding. Keep T-678’s half-column sensitivity as a separate published comparison. Never move the stems to match the lists.

| Scene | Between ticks | A grid | A correct, scored | A changes | Long near | Long far | Shifts beaten |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 189 | 49 | 15 of 22 | 0 | 6 of 112 | 0 of 12 | 12 |
| 8 | 129 | 81 | 4 of 7 | 0 | 2 of 28 | 0 of 25 | 82 |

Stop before scoring the new forecasts if a required check fails. Preserve any discrepancy. The tighter timing diagnostic does not decide eligibility.

## After the primary comparison

* Count A switches with all eight history marks and the winning mark linked. For B count near cases with the six receiving marks (five in history and one target) and closest A mark linked. Also report counts with every such mark flagged. This uses later information to describe the evidence only. No exclusion or reassignment. Assignment partly used timing even in the linked cases.
* Replace the linked times alone with `T_H0_loc`. Rerun both forecasts with all other times unchanged. Abstain on this diagnostic if strict order within a track, tick membership or the empty right edge fails. This checks the team's two detection thresholds on overlapping data.
* Repeat on the original lists using the authors' Table S2 windows, scene 3 at 33.13–46.05 s and scene 8 at .08–22.88 s. Move the entire grid and circular shifts to the new span. Clip inclusively. A mark at E stays there at zero and wraps for nonzero shifts. Give counts inside and outside, by track. Repeat the A opportunity check. The published scene label and the interval need not pick the same marks. Table I reports 192 and 157 respectively before the energy screen. Neither number is an exclusion rule.
* Remove each retained mark in turn and repeat both original scores with fixed tick limits and grid, rebuilding histories, probabilities, targets and shifts. Report ranges, loss of support and whether any deletion meets all thresholds of a rule in that scene. These are stress tests on one pair, not intervals for a population. No diagnostic can rescue a failed primary comparison.
