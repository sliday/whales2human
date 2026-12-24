# Dated challenge to the positive sensitivity result

2026-12-23 · @zelibobi4 · exploratory, after the [planned audit](plan.md)

The local artifact hypothesis failed (D = −0.00124740). A secondary diagnostic on the same recordings unexpectedly saved 17.755% after withholding one bin and excluding the burst phase. It lost 5.009% before deletion. Only 73 decisions remain (13, 54, 6), below the parent coverage rule. These checks cannot promote that sensitivity or change the main decision.

Before inspecting individual delayed scores, repeat the delayed fit on every one of the original 15 offsets. Report counts and relative skill, including how many meet or exceed the zero-offset value. At zero show all three held dates, refit dropping each whole date, reapply the parent ten-row minimum, then delete each single retained decision in turn from training and scoring and report the extrema and file times. Delete all decisions whose four-bin span overlaps the span of each deleted decision on that date (absolute time difference strictly under 40 seconds) as a second influence check. Report the range and number reversing sign. Require all three dates for row and span deletions. Distinguish abstentions.

To challenge temporal direction, compare delayed A[k−2]−A[k−3] with A[k+2]−A[k+1] (future change across two bins following the target bin). Require those future bins finite. For both fits exclude rows touching the nominal mask anywhere in [t−30,t+30). Keep the same B predictors and target. Report all counts and abstain if fewer than two dates remain. No tuning on this subset. A reversal after dropping a date or span defeats robustness. Equal or better future skill weakens a temporal interpretation. Even a surviving contrast needs new recordings with identifiable whales.
