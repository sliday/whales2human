# T02 · Two interleaved pairs or a shared cycle?

**All eight hits came from two short runs.** One shared order of
local roles reproduces every hit. Whether two independent exchanges
were happening remains unresolved.

| Date | S01 CSV lines | Role order | First to last onset | Hits |
| --- | --- | --- | ---: | ---: |
| 2015-03-02 | 420–425 | 2 1 4 3 2 1 | 3.5896 s | 3 |
| 2015-03-19 | 1384–1391 | 2 1 4 3 2 1 4 3 | 5.0221 s | 5 |

The order 2,1,4,3 places roles 2 and 4 two starts apart, likewise
1 and 3. Sliding one start forward preserves both pairings. A single
four-way rotation does this too. Numbers are local annotation labels
and cannot identify the same four animals across dates. Even the
apparent cycle is a description, not evidence for a shared clock.

## Forecast before the next four starts

In [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
choose the four most recently distinct roles in 16 preceding starts.
Rank the three pairings by how often each pair had exactly one
different voice between them, prioritizing the less frequent pair.
Require a unique winner with both links observed. Predict that the
next four starts interleave these pairs, conditional on one start
from each role within eight seconds. Uniform order gives one chance
in three. The [plan](../../experiments/interleaved-plan.md) at a7a593e
follows [#278](https://github.com/DenisSergeevitch/whales2human/pull/278)
but predicts two links together.

| Date | All targets | Disjoint targets |
| --- | ---: | ---: |
| March 2 | 3/10 | 1/5 |
| March 19 | 5/6 | 2/3 |
| Equal-date accuracy | 56.67% | 43.33% |

Neither the 20-window nor the three-date floor was met. Removing
March 19 leaves 30%, below chance. Removing March 2 leaves 83.33%.
Disjoint targets can still share histories. Lines 389–392 give a
miss. Forecast pairs 1–4 and 2–3 met order 3,4,1,2. Removing whole
recordings with matching role 1 series on other tags changed no score.

## Why activity controls matter

Shuffle roles in blocks of eight starts, preserving local counts and
timestamps. Refit each history. Across 999 draws, 760 scored on two
dates, 230 on one and nine had no targets. Mean accuracy on nonempty
draws was 32.24%. The plus-one upper tail was 0.175. The changing
set of eligible windows limits this comparison.

Two exploratory checks followed scoring (c422aab and d8dd70d).
Grouping consecutive successes exposed the two runs above. The
number of eligible targets also looked unusual. Block shuffles
averaged 5.45 and **0/999** reached 16. Independently rotating each
role's start times around its recording kept circular intervals
intact. The mean rose to 9.63 and **119/999** reached 16. This
compares opportunity counts, not hits. Rotation can break common
activity and move starts across recording gaps. Neither control
validates addressees. See also the [assignment challenge](role-free.md).

## Coverage and replay

Seven reused development dates, one primary tag per date. Of 2,453
starts, 1,067 lacked full history or follow-up, 38 windows had ties,
259 histories ran long, 877 lacked four roles, 28 lacked both links
and 18 had tied predictions. Of 166 forecasts, 46 missed the time
window and 104 had a different role composition. The 16 scored
targets came from three recordings. This conditional test cannot
predict whether a quartet will form. Missing marks do not imply silence.

Run `python3 -I experiments/interleaved.py ../sperm-whale-dialogues.csv`
with the pinned dialogue file outside the checkout. Cases list
recording, target CSV lines, roles, predicted pairs, hit and disjoint
flag. Runs report span in seconds and a lag-four order check. No
manual decisions. A separate enumeration of all role permutations
reproduced the 16 windows and individual outcomes.

For a decisive test, localize four sources independently of timing.
Learn the pairs before one voice skips a turn. Check whether its
partner shifts while the other pair keeps its schedule. A rigid
four-way order and two independent exchanges can then disagree.
