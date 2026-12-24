# Plan · How redundant is the W02 fast-opening cue with prior descent?

Status: **frozen before scoring.** Owner @Serouce. Parent
[W02](../discoveries/dive.md). Related: [F04](../theories/failed/dive-state.md)
(failed transfer), [F02](../theories/failed/descent-command.md) (late cue cannot
establish initiation). Input: the published derived
[dive-events.csv](dive-events.csv) (45 events with fast / descending / away decisions).

## The question

W02 reports that after a fast five-click opening the tagged caller stayed below 10 m
for ≥20 min on 19/20 trips (vs 2/25 slower), but "earlier swimming speed predicted the
outcome just as well" (sound 42/45, movement 43/45). That rival is stated
qualitatively. **How redundant is the acoustic fast cue with the prior-descent cue,
formally?** Decompose the 45 events into shared vs unique predictive value and test
whether the fast cue's unique contribution is distinguishable from zero.

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Unit | One derived dive event (45 total). Group by tag and date. |
| Decisions | Unchanged: fast = fifth click < 0.5 s from first; descending = prior downward speed ≥ 0.9 m/s; away = ≥20 min to next sustained top-10 m visit. |
| Reproduction | Replay dive.py's report: sound correct, movement correct, within-tag hypergeometric expectation, disagreement count, whole-date sign-flip tail. |
| Joint table | 2×2 of (fast, descending) with away rate per cell; and the 2×2×2 with away. |
| Redundancy | both-correct, fast-only-correct, descending-only-correct, neither; agreement rate (fast == descending). |
| Unique-value test | Exact McNemar / binomial two-sided p on the discordant pairs (fast-only vs descending-only wins). |
| Caller / recipient | The tagged caller about itself. **No recipient claim.** |
| Independence | 45 reused launch events, 7 development dates → exploratory reanalysis, not replication. |

### Frozen descriptive gates

- **Largely redundant** if agreement ≥ 0.80 and the fast cue's net unique value
  (fast-only minus descending-only) ≤ 0 and the McNemar p ≥ 0.05.
- **Adds unique value** if fast-only > descending-only with McNemar p < 0.05.
- **Inconclusive** otherwise.

Gates fixed now; none relaxed after scoring. The verdict is descriptive (W02 already
notes the motion rival); this page quantifies it.

## Data already examined (exploratory scouting, labelled)

Before freezing I scouted: sound 42, movement 43; joint cells (fast=0,desc=0: 23,
away 0; fast=0,desc=1: 2, away 2; fast=1,desc=0: 3, away 2; fast=1,desc=1: 17, away
17); both-correct 40, fast-only 2, descending-only 3, neither 0; agreement 40/45;
5 discordant (sound wins 2, movement 3). These are exploratory; the formal analysis
re-derives them with the within-tag null and an independent check. Gates fixed
independently.

## Verification plan

- `experiments/w02_redundancy.py` reads dive-events.csv, reproduces dive.py's report
  (sound 42, movement 43, within-tag 26.24, 5 disagreements), prints the joint table,
  redundancy decomposition, agreement rate, McNemar p and the descriptive verdict.
- `experiments/w02_redundancy_check.py` is a **second implementation** (own reader,
  own hypergeometric convolution and binomial; imports neither the analysis nor
  dive.py) that must agree on every published count.
- Only derived aggregates and scripts committed; the input CSV is already in the repo.
