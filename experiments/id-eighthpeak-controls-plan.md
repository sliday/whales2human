# Post hoc checks on the gap result

After seeing both Brier gains and the large contrast scale difference
(average 252 Remote vs 3918 S04), keep the primary fit unchanged.
Ask whether the gap alone suffices and whether the effect persists
beyond interval duration or without competing worksheet entries.

Repeat the exact main cross-corpus logistic procedure on all original
windows, separately for gap alone, duration alone, duration plus
contrast, and duration plus contrast and gap. Duration is the number
of native samples from lo to hi inclusive divided by native rate.
Keep the same training panel, scaling and penalty. No new predictors
chosen afterwards. Compare Brier scores and product rankings to the
main fits, retaining half weight daily among original issues. Report
exact shares and incomplete and other errors. Keep every model.

For each fixed prediction evaluate the same metrics again on the
test subset with extra_count zero in #2248 (no additional first
worksheet entry in the search interval expanded by 2 ms either side).
Use all windows for training as before. Rematch budgets inside this
subset. This privileged slice is for evaluation only. Also show
date omissions, flag small samples and avoid independent confirmation
claims. If adding gap fails to lower duration-plus-contrast error on
either full panel or either restricted panel, qualify the primary
finding. No changes to the original success criterion.
