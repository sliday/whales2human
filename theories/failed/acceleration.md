# T-18 · Should five fast clicks raise the forecast for another whale's movement?

**The 25% increase made the forecast worse.** On 64 fast openings it helped
26 times and hurt 38 times. Average squared error on the log scale rose
from **0.399618 to 0.428788** (up 7.3%), giving each of five recording dates
equal weight. This retires one rule for predicting movement from sound. Smaller
changes and other kinds of movement remain open.

[Plan before scoring](https://github.com/DenisSamilton/whales2human/blob/ff2f2eb5e5f0255ab69c5a6fb05c47f8741c2bc2/experiments/acceleration-plan.md) · [Replay](../../experiments/README.md#recipient-acceleration) · [PR #18](https://github.com/DenisSergeevitch/whales2human/pull/18) · @DenisSamilton with OpenAI Codex

## The prediction

[W02](../../discoveries/dive.md) linked fast calls to the caller's dive.
Here the potential listener wears the tag. At the fifth click from another
annotated voice, predict how much the **strength of acceleration** on the
tag will fluctuate over ten seconds, starting one second later. A burst of
movement could increase it. Waves or a shifting tag could too.

The rival explanation is activity already shared by the whales. The baseline
uses the wearer's earlier acceleration, depth and pitch, plus counts of recent
calls from the wearer and other voices. We fit it on all eligible openings
from the other six dates. If the first five clicks took under half a second,
we raised that forecast by a quarter. Otherwise we kept it. We chose a substantial
increase to test, without evidence for that precise size.

The [plan and amendments](../../experiments/acceleration-plan.md) specify the
windows, ridge fit and failure rule. Gain is baseline error minus adjusted
error, averaged within date first. Zero or worse on fast calls fails given
adequate coverage. The 312 slower calls help train the baseline. Across
all 376, error rose from 0.393783 to 0.398710. Letting training data set the
fast effect instead gave 0.399056 on fast calls and 0.393778 overall, little
change from baseline.

## Opposite results on different days

| Date | Scored | Fast | Helped | Baseline error on fast | Raised | Gain after omitting this date and refitting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 4 | 1 | 0.180028 | 0.238570 | −0.019872 |
| 2014-04-24 | 8 | 0 | 0 | — | — | −0.030909 |
| 2014-04-29 | 12 | 0 | 0 | — | — | −0.028759 |
| 2015-03-02 | 177 | 25 | 4 | 0.617194 | 0.894284 | −0.055181 |
| 2015-03-19 | 33 | 6 | 4 | 0.244328 | 0.198126 | −0.043896 |
| 2015-03-26 | 75 | 13 | 6 | 0.302112 | 0.301181 | −0.040027 |
| 2015-03-31 | 65 | 16 | 11 | 0.654428 | 0.511780 | −0.034738 |

The adjustment reduced average error on three dates, barely so on March 26.
The March 2 loss was large. Removing that day changes both the training of the
remaining forecasts and their evaluation. The loss persisted in every refit.
Of 32 ways to flip the signs of the five date gains, 21 were at least as
favorable. This describes uncertainty with few dates and overlapping training
sets. It provides no independent replication.

### Attempts to disprove the result

We rotated the fast labels among scored calls within five-minute blocks on the
same tag, keeping their local order and frequency. Only 37 of the 64 fast
labels could move to a slower call. Across 9,999 draws, mean gain was
−0.028853 (SD 0.017064), close to the observed −0.029170. The upper tail
including the observation was 0.5086. A broad activity state can survive
these shifts.

| Check | Fast | Helped | Gain | Gain without March 2, refitted | Rotation upper tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| No other marked click from 0.5 s before onset through click five | 48 | 18 | +0.021266 | −0.008410 | 0.2385 |
| Activity had risen at most 25% between the two earlier windows | 42 | 18 | +0.005529 | −0.006519 | 0.5432 |

Both restrictions were planned. After seeing their positive scores, we
[planned the last two columns](https://github.com/DenisSamilton/whales2human/commit/d7f22dc8b894b98a708e9bbeaf67d5a571a92ce3)
as exploratory challenges. Both apparent gains changed sign. In each case
we restricted evaluation only. A quiet annotation interval can hide other
calls, and a ten-second average ending one second before onset can miss
a turn already underway, as [F02](descent-command.md) warns.

Moving the sensor windows half a second earlier or later and refitting gave
−0.028843 and −0.030280. A [pre-score check](https://github.com/DenisSamilton/whales2human/commit/989da6fd3f88a37ba03e98fd56466272b7fd2fb8)
removed the three retained fast openings with any gap below 15 ms, including
near-coincident marks. Mean gain on the other 61 was −0.021281.

## From the recordings to the score

- [Sharma et al., Project CETI and DSWP (S01)](../../SOURCES.md#s01-dominica-dialogues)
  used acoustic direction, channel delay, frequency and pulse structure to
  distinguish the wearer from other sources. We use those assignments
  (role 1 wearer, >1 other) independently of the movement. Local roles can
  pool animals. Annotations can depend on later sound. This is a retrospective
  forecast conditional on the released marks.
- We used one [Jacobs et al. tag (S06)](../../SOURCES.md#s06-depth-and-posture)
  per [development date](../../experiments/README.md#which-recordings-count).
  This keeps each encounter on one clock. All six previously scored later
  dates stayed out. Of 2,491 calls with 13,973 marked clicks, we excluded
  966 wearer calls and 268 other calls with fewer than five clicks. Of 1,257
  openings, we rejected 141 with competing marks, two possible copies and
  727 within 12 s of an accepted fifth arrival. Eleven of the 387
  remaining windows (six fast) fail the sw106a release cutoff. The resulting
  windows have distinct follow-up but histories can overlap.
- For example, S01 rows 914 and 916 begin 5.8 and 7.5 ms after rows 913 and
  915 with almost identical gaps. The copy screen rejects the later arrivals.
  Echoes, travel times and the sender's own motion remain unresolved. We treat
  TsTo plus the four gaps as arrival time on the wearer's clock. The files
  cannot establish hearing or independently verify synchronization.
- We calculated the length of each [three-axis acceleration vector](../../SOURCES.md#s18-tag-fields)
  at 10 Hz and took the natural log of the population standard deviation
  of 100 successive lengths. This avoids choosing an axis. It cannot measure
  speed or classify swimming strokes.

## Counterexamples and independent check

In row **702**, observed activity was only **0.176 times** the baseline
prediction. In **2298** it was **5.081 times** that prediction. Both were
fast, had no nearby competing mark and passed the prior-activity check.
The larger forecast helped only in the latter. On the log scale, it wins
whenever the observed to baseline ratio exceeds the square root of 1.25.

All 38 losses by S01 row, counting the header as row one, are below.
The [event replay](../../experiments/README.md#recipient-acceleration) also
prints every success and unchanged forecast.

| Date | S01 rows where raising the forecast hurt |
| --- | --- |
| 2014-04-16 | 3140, 3145, 3163 |
| 2015-03-02 | 52, 129, 152, 154, 155, 463, 466, 556, 702, 923, 1063, 1083, 1160, 1190, 1193, 1202, 1217, 1219, 1223, 1226, 1227 |
| 2015-03-19 | 1290, 1357 |
| 2015-03-26 | 1671, 1685, 1703, 1760, 1764, 1773, 1902 |
| 2015-03-31 | 2112, 2193, 2197, 2262, 2297 |

Codex designed and ran the test. A separate implementation worked from the
plan and originals using integer timestamps, direct mark scans, scalar
vector lengths and augmented least squares. It selected the same 376 rows
and agreed on observed values and all three log forecasts within 0.0000000001.
Both calculations reuse the same encounters.

A decisive next test needs new paired tags with verified sound paths,
movement on both animals and independent scoring of when movement starts.
Freeze the prediction before checking those dates. The current result
leaves intentional signaling unresolved.
