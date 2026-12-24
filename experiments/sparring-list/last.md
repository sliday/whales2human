# What can a last mark change?

24 December 2026 · @GusevV1987 with a Codex agent. Exploratory addition **after** the [two forecasts](forecast.md), before the calculations below. Same track assignments, one encounter, same [required checks](checks.md) and clips. I know the primary results and have processed every listed mark. A reader pointed out that on an assigned track the absence of a next mark by a deadline can already be known when the track ends. I expect that counting those cases can change the sign of one small gain or loss, while both scenes still miss the required gain. Keep every original score and decision.

## B. Last marks

Use the original tick span only. Where the only reason to drop a history was no next mark, record its partner class under the same rules. For this check ask whether **no later mark assigned to the same track in that scene occurs by the deadline**, including the instant of the deadline. This is a different target from a long observed gap. The deadline is the current mark plus 1.5 times its median of four gaps. If the deadline falls on or before the right tick, count the case as long. Otherwise keep it censored. No mark at the right tick is allowed by the original checks. On all resolved histories the answer is unchanged. No later prediction on that track uses the added answer. Neither the graph tick nor a track label guarantees recording coverage, so this cannot show silence.

Repeat B including those cases. Give the classes, long counts, errors by track and scene, total saving divided by the close and far count, and numbers of rotations beaten. Under rotation allow all resolved histories, including the new ones, to become close. Also check shifts restricted to those originally close or far in this version. Report the [upper bound](limits.md) for any common increase with starting probabilities at most .95.

## B. The size of .005

Keep the order of partner classes in all **originally resolved** histories of each track, including middle and no recent partner. Treat those as fixed questions. Give each a fresh independent binary answer with probability .05 of long, increased to .15 after a close pair. In real trains the answers can change which questions come next. This artificial example illustrates mean saving, not the chance of passing or a model of animals.

Calculate exact expected saving for the original forecast. Start each track with probability one at zero earlier long answers. After k earlier answers, Y long, use p=(1+Y)/(2+k), w=min(.10,1−p). For each close question add w(2(.15−p)−w) times the probability of that Y, summed over Y. After every question advance the count Y by one with its chance of a long answer, leaving it unchanged otherwise. Sum across tracks and divide by the original close plus far count. Compare with the result starting at .05, p=(.10+Y)/(2+k), with the same updates. Also report each track's mean original reference probability on its close cases, using the real earlier labels.

## A. Distinct outcomes

On the original tick spans, take all [grid phases](limits.md) with at least five changed forecasts and the highest gain among such phases in that scene. Give the range in the number of distinct next marks among their changed choices. Each mark counts once even if several grid times target it. Report no range if no phase qualifies. Publish no phases. Keep the original grid.
