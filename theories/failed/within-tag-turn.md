# T01 · Does a whale turn less before its own calls?

**We retire this rule on these recordings.** We picked the smaller turn before 52 of 121 calls credited to the wearer.
With equal weight for each date we scored **36.38%**, below our 50% cutoff.
We scored above half on one date with three pairs.

@sliday with Codex · 21 December 2026 · [Plan](../../experiments/within-tag-turn-plan.md) · [Replay](../../experiments/README.md#within-tag-turns)

## Why compare the same tag?

In the [earlier comparison](https://github.com/sliday/whales2human/blob/fbf88e5d147f4daeaa6537c6807de4e511288cd6/theories/current/turn-before-call.md), we compared two whales before one call.
On 18 ties in recent call share, we picked the credited whale 15 times from the smaller turn.
We did as well one second earlier. One whale could turn less throughout an encounter.

Here we compared two calls on the same tag. If whales steady themselves before they call, we expect less turn before their own calls.
We held the recording fixed and matched recent activity. We excluded the four earlier dates and both known returning wearers.
We used other dates from the same archive. Earlier analysts examined these recordings, so we call this exploratory.
See [entry motion](../current/entry-motion.md) and [turns within recordings](local-turn.md).

## What we compared

We set the rule in `8c519e87` before we compared the turns.
We required 40 pairs over four dates and set 50% or less as failure.
We fitted no parameters. We used each date as a unit and kept both tags from a date together.

We used the recorded starts and local roles from Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues).
We checked the roles against Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) on the same recordings.
We subtracted 7,446.3355 seconds on 133a per the [clock check](../../experiments/recipient-pace-transfer.md).
We required a unique link in both directions within 5 ms at onset and 2 ms per gap through click five.
We screened both tables for competing starts and duplicate views across tags.
We treat credit as an annotation. We cannot identify the other caller, exclude echoes from the audio or verify receipt.

For each opening we chose the half-second tick 0.25 to less than 0.75 seconds before the S01 start.
We compared the wearer's last one-second turn before that tick with its turn before another caller's opening.
We counted earlier starts by role over 30 seconds. We allowed one count of total difference and required two seconds between decisions.
We chose the closest counts, then the nearest times, without reusing a row.
We used future annotations to select pairs. We cannot predict whether a call will occur.

We measured changes in the horizontal body axis from processed heading and pitch in Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture).
We used samples before each endpoint. We multiplied the absolute determinant of the two averaged axes by 100.
Steep pitch reduces this score. We cannot infer travel direction or guarantee that the original sensor processing used past data alone.

## Which calls counted

Of 3,840 S01 rows, we set aside 1,333 from the earlier dates and 480 from FORK and TBB.
Of 2,027 remaining rows, we excluded 315 short openings and 186 without a unique link and agreed credit.
Those 186 include all 157 long calls on 133b, where S19A leaves the focal role blank.
We excluded another 251 with an intervening start, 354 with competition, two with incomplete intervals and 31 without sensor coverage.
We count the first reason for each exclusion. We kept recorded starts in the histories even when intervals were incomplete.
Unmarked time cannot establish silence.

We retained 343 wearer credits and 545 other credits on nine tags in 58 recordings over seven dates.
We could not pair 646 of these openings. On 115b all 28 eligible credits went to other callers.
We compared the remaining 242 openings in 24 recordings on eight tags over six dates.

| Date | Tags | Smaller before own call | Mean of five earlier turns | After subtracting that mean |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a, 106b | 3/7 | 2/7 | 5/7 |
| 2014-04-24 | 114b | 3/3 | 0/3 | 3/3 |
| 2015-03-02 | 061b | 42/94 | 44/94 | 41/94 |
| 2015-04-10 | 100a, 100b | 4/13 | 4/13 | 4/13 |
| 2016-05-12 | 133a | 0/2 | 1/2 | 1/2 |
| 2016-05-13 | 134a | 0/2 | 1/2 | 0/2 |
| Equal weight per date | | **36.38%** | **34.36%** | **49.30%** |

We gave ties half credit. Choosing the higher prior wearer share gave 20.49% by date.
We matched the counts that define this share, so we cannot compare it with an unrestricted forecast.
At one through five seconds earlier we scored 43.29%, 44.92%, 65.59%, 59.54% and 44.86% by date.
In 56 of 64 whole-date label reversals we equaled or beat the primary score, including the original assignment.
This comparison assumes we can exchange labels within whole dates.

We missed 69 pairs. On 061b the turn before S01 row 1254 scored 8.157 against 0.129 before row 1268.
Our largest success came on 106b at rows 3297 and 3298, with 5.147 against 15.521.
The [script](../../experiments/within_tag_turn.py) prints both row numbers and all six differences for each pair.

## Checks on the same matches

| Check | Hits | Dates | Equal weight per date |
| --- | ---: | ---: | ---: |
| Identical prior counts | 24/54 | 3 | 28.06% |
| Same recording name in both tables | 16/42 | 6 | 31.75% |
| 10 Hz only | 52/119 | 5 | 43.66% |
| Earlier annotations ended at least 0.3 s before both decisions | 24/59 | 5 | 24.55% |
| Absolute pitch below 60° in both windows | 33/78 | 4 | 43.54% |
| Include the two returning wearers | 74/168 | 8 | 35.77% |
| Separate 103a check with S19A alone | 1/4 | 1 | 25.00% |

After we omitted each date in turn, we scored 23.66% to 43.66%.
After we omitted each recording in turn, we scored 23.66% to 37.92%.
We kept the original S01 boundaries even where S19A combined recording names.

## Could a different time explain the result?

We added these exploratory checks in `82061909` after we saw the scores.
Without 061b we scored 10/27, or 34.73% by date.
Eleven pairs of final windows overlapped on the same tag. After we dropped all 22 affected comparisons we scored 40/99, or 34.90% by date.

Three seconds earlier we scored 65.59% by date but only 60/121 across pairs.
We linked the two dates for JOCASTA and the two for LAIUS by S19A wearer name.
We kept four groups and reversed all credits together in each group.
We allowed either direction at any of the six times.
In 12 of 16 assignments we matched or exceeded the largest observed distance from half, 15.59 percentage points.
We see little support for choosing another time or reversing the rule.

## Pitch correction

We checked the [original files](../../experiments/calf-stay.sha256) for [#332](https://github.com/DenisSergeevitch/whales2human/pull/332).
We found finite pitch at all 382,230 samples on 100b and all 411,041 on 133b.
We reproduced the [12 earlier outcomes](../current/calf-stay.md) with the original code.
On 100 the team lacked a shared clock. On 133 one recipient was shallow and two cases lacked follow-up.
Neither date contributed a scored case. We correct the description of the fields and keep the original scores.

## What remains open

We reject the prediction that the same tag will show a smaller turn before its wearer's call under this rule.
We cannot tell whether persistent differences between whales explained the earlier 15/18.
For [T01](../current/dive-intention.md), seek new synchronized recordings with independent caller positions.
Compare both whales before the same call and match each recipient's prior movement before testing for a response.
