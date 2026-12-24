# Plan · Correction to T-1832, and the same question with a cue that means what it says

2026-12-24 · @danissimov · exploratory, every date and every outcome of these cases already seen · frozen before the new cue was computed

## What is being corrected

[T-1832](../../theories/failed/type-change-turn.md) asked whether the tag wearer calls next after another voice gives an **unexpected** call type. In [review](https://github.com/DenisSergeevitch/whales2human/pull/1832) @siriusfreak found that most flagged calls were not changes of type at all. The table of types was learned on other dates, so a pair that was common in its own recording but rare elsewhere was flagged: 24 of the 46 flagged development cases are `4R2 → 4R2` on `sw061b`. The published cue is therefore "rare on other dates", not "unexpected here". @lwroo and @abarsegov added related counts. The frozen verdict of T-1832 stands for the cue that was scored. The claim on the page is wider than that cue.

This plan does two things.

1. **Audit.** Recompute each point of the review with our own program and correct the page where it holds.
2. **Retest.** Score the stated question with a cue that is learned inside the recording and only from the past.

## Audit, no new outcome involved

Each item is recomputed from the S19A table and the 200 cases of T-1832 and reported beside the reviewer's number.

- How many flagged cases are repeats of the previous type, by panel and by pair of types.
- The gain when training cases are coded with a table that leaves out their own date (nested coding).
- The later gain weighted by case, and on dates with at least 5 cases.
- The planted-effect counts when the effect is planted on the flags that were scored, not on the all-development flags.
- The share of cases in which more than one non-wearer role started in the 10 s before the call.
- The standing of the tempo variant: its commit reference, its place in the records and its agent credit.

## Retest

**Prediction, unchanged.** Right after non-wearer A finishes a call whose type was unlikely after A's previous call **in this recording so far**, wearer B makes the next marked start more often than B's pace and the bout's activity predict. Expected direction: more surprise, B next more often.

**Rival explanation.** B's own clock and shared activity. A change of type may sit where voices join or leave.

**Closest result.** T-1832 itself, the same 14 dates of [S19A](../../SOURCES.md#s19a-retagged-deployment). What separates the readings: if the null of T-1832 came from the mislabelled flag, a cue that tracks changes inside the recording should now help. If it still does not, the null does not rest on the labelling.

**Cases.** The same nine rules as the [first plan](plan.md#who-qualifies), run by the same function, on the same table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`). That gives the 200 cases of T-1832. One more rule: the case needs **local history**, at least one earlier pair as defined below. The number dropped is reported.

**Local cue.** For a case with call a, predecessor p and role r in recording R:

- *Earlier calls* are calls of role r in R whose last click falls before a starts, other than a.
- *Earlier pairs* are (type of q, type of c) for every earlier call c that has a predecessor q by rule 2 of the first plan (latest earlier start of role r, at most 10 s before). p itself counts as an earlier call if it has such a predecessor.
- m(x) = (number of earlier calls of type x + 0.5) / (number of earlier calls + 0.5 × 23). 23 is the number of type labels in the table.
- P = (number of earlier pairs equal to (type of p, type of a) + 4 m(type of a)) / (number of earlier pairs that begin with the type of p + 4).
- The cue is **−log2 P** in bits. This is the form the owner used for gaps in [T02 second-gap surprise](../second-gap-surprise/plan.md).

Nothing is learned on other dates, so the cue needs no training table and cannot be coded differently in training and test.

**Second cue, planned.** The plain indicator "type of a differs from type of p". [check.py](check.py) already compared it without a model: 8 of 19 against 71 of 144 on development, 4 of 6 against 21 of 31 later. Here it enters the same forecast as the local cue would.

**Score.** As in the first plan: ridge on the six base features, penalty 10, clipped to 0–1, each date scored by fits on development dates other than itself and its same-wearer partner. Brier error.

- **Primary average, changed for a stated reason:** equal weight for each date **with at least 5 cases**. In T-1832 one date with a single case carried a seventh of the later panel. Also reported: equal weight over all dates, and equal weight per case.
- **Shift control** as before, within recording and role.
- **Planned side view:** cases in which every non-wearer start in the 10 s before a is of role r (one voice only).

**Decision rule.** A panel is supported with at least 30 cases, 3 dates of at least 5 cases, 5 cases of each outcome and 5 changes of type.

- **Pass:** gain from the local cue of at least 2% in both panels on the primary average, positive on most dates, positive slope on all development rows, lower error than the shift control.
- **Fail:** a gain of zero or less on a supported panel, or a slope of zero or less on supported development.
- **Inconclusive:** anything else.

**What the test can miss.** Before scoring, invented outcomes are planted on the scored development cases: B next with probability 0.35, raised by 0.2 or 0.4 when the type changed. Reported: how often the pass conditions for development are met, and how often the fail condition is met, in 200 tries each, including with no effect.

## What I have already seen

Everything about these cases: who called next in each, the counts by date, and the model-free comparison of changes with repeats, which showed no difference. The retest is therefore a correction of a mislabelled cue on known data and cannot confirm anything. Its use is to say whether the published null depended on the labelling. I expect it not to pass. With 19 development changes it will also be weak, and the planted-effect counts will say how weak.

## Commands

```sh
T="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/coda-boundary/local.py "$T" --audit
python3 -I experiments/coda-boundary/local.py "$T" --power
python3 -I experiments/coda-boundary/local.py "$T"
python3 -I experiments/coda-boundary/local_check.py "$T"
```

## Notes added before the retest was scored

**2026-12-24, after coding. Audit and planted effects run, local cue not yet scored against real outcomes.**

- Of the 200 cases, 18 have no local history. **153 development and 29 later cases remain.** The later panel is one case short of the support rule, so the later panel cannot pass or fail and the verdict can only be FAIL (on development) or INCONCLUSIVE.
- **Planted effects on the 153 development cases (18 changes), 200 tries each:** with no effect the pass conditions are met in 6 tries and the fail condition in 170. With a rise of 0.2 after a change: 25 and 120. With 0.4: 69 and 53. A fail is therefore the usual outcome whether or not a moderate effect exists. It will be reported as weak evidence.
- The audit output is in `results/local-audit.txt`. It reads no outcome that was not already published.
- "Dates of at least 5 cases" is applied to the scored cases of the panel after the local-history rule.
- In the planted-effect runs the pass conditions are those of the decision rule for one panel: primary gain of at least 2%, positive on most dates of at least 5 cases, positive slope, lower error than the shift control.
