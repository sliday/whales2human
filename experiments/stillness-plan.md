# Does a whale hold still after it hears a call?

@lazarevtill with Claude Code (Claude Opus 5.5) · exploratory · 2026-12-21 ·
frozen with its sensitivity before the movement after any of these calls was scored

## Where the question comes from

[T-429](heard-call-plan.md) left one lead at the moment of another whale's
coda, a score of 38.4% for rotation 2 to 4 s after 131 isolated calls. It was
chosen from 24 measures after seeing the score. A review for this plan then
showed that the lead is weaker than we wrote. The measure subtracts two
earlier changes, and **three of its four terms come from before the call**.
Without the term after the call it scores 32.4%. Listeners rotated *more* than at the
comparison moments throughout, also at 2 to 4 s (59.9%). What is left after
the call is a short dip against the seconds around it (42.0%).

A whale holding still to listen would dip. So would a restless spell that is
dying down, or a measure that carries over movement from before the call.

Here the lead becomes a prediction with a direction, on **other calls**, with
the rival built into the comparison. The movement before the call is matched
and not only subtracted, so just what follows time zero can move the score.

- **Prediction 1, a call.** After another whale's coda reaches the tag, the
  wearer rotates less at 2 to 4 s than at nearby moments when it had been
  rotating just as much and no coda arrived.
- **Prediction 2, a new voice.** It rotates less after a coda in a different
  voice from the one before than after a coda in the same voice, in the same
  stretch of calling. Both sides hold a call, so being in an exchange cannot
  explain a difference.
- **Rival.** Calls fall at the end of restless spells. Moments matched on the
  movement just before them then show the same drop, and the scores stay at
  50%.

These are the same tags and dates as T-429, all studied before. A success
would be a lead that held on calls not used to choose it. It would not be an
independent replication. None of the calls behind the lead is used for
prediction 1. The review did score 6 of its 302 calls with the older measure,
inside an average over 173. We have seen no other result on the rest.

## Who, when and what

- **Records.** [S19A](../SOURCES.md#s19a-retagged-deployment) codas and
  [S06](../SOURCES.md#s06-depth-and-posture) v2 movement, as in T-429, with the
  same checksums, release times and clock.
- **Call.** A coda of three or more clicks credited to a non-wearer. Time zero
  is its first click on the wearer's tag. No wearer coda starts within the next
  4 s. It lies at least 13 s from every call behind the lead, and at least 4 s
  after the previous call kept here. Earlier codas may be close, unlike T-429.
- **Matched moments, prediction 1.** On the same tag, 5 to 60 s before or
  after the call, in whole seconds, nearest first. No non-wearer coda starts
  within 2 s of the moment and no wearer coda starts in the next 4 s. Depth is
  within 5 m or 25%. The vertical direction is the same. The log rotation rate
  over the previous 5 s **and** over the previous 2 s each lies within .3 of
  the call's, about 35%. Moments are at least 2 s apart. Keep up to eight and need three.
- **Matched calls, prediction 2.** Here all non-wearer codas can serve, also
  those behind the lead. The voice is the median pulse interval inside the
  clicks (`IPI`), which reflects body size. The previous non-wearer coda ended
  at most 15 s earlier. A difference up to .05 ms means the same voice and
  above .10 ms a new one. The rest are left out. Each new-voice call is
  compared with up to eight same-voice calls within 300 s whose wait since the
  previous coda is within 2 s of its own. Depth, direction and both prior
  rotation rates must match, here within .5. One matched call is enough.
- **Measure.** Log of 1° plus the rotation rate between 2 and 4 s after time
  zero, minus its mean over the previous five one-second steps. This is the
  measure behind the lead.

## Score and decision

For each call, the share of its matched moments that it outranks. Average over
calls. Guessing gives 50%, and holding still gives less. The *p* value is
one-sided and flips all calls of a date together, 9,999 times, because dates
and not calls are the independent unit.

There are two predictions, so each is held to .025.

- **Held on these dates** if *p* ≤ .025, *p* ≤ .025 again without the date
  with the most calls, and *p* ≤ .05 when all dates that share a tagged whale
  flip together. Fork, for one, wore tags on three dates. That leaves seven
  groups.
- **Retired, for a response of the reference size,** if *p* > .025. The
  reference is rotation slowed by 30% in half of the listeners for prediction
  1 and in all of them for prediction 2. Both reach *p* ≤ .025 in more than
  90% of simulated studies.
- **Inconclusive** if *p* ≤ .025 but either of the other two conditions fails.

Reported without a vote:

- the 0 to 2, 4 to 6 and 6 to 8 s bins, 2 to 4 s against those three, and each
  date;
- prediction 1 with time zero moved by 4, 8 and 12 s either way. A drop of the
  same size there would not belong to the call;
- the calls behind the lead under this stricter match (`lead`);
- the wearer's own codas (`own`). If the wearer holds still after those too,
  the drop goes with calling in general and does not need hearing.

## Sensitivity, committed before scoring

| | Prediction 1 | Prediction 2 |
| --- | ---: | ---: |
| Calls kept | 302 | 212 |
| Tags, dates | 20, 14 | 17, 13 |
| Matched moments or calls | 1,653 | 555 |
| Calls on the largest date, 2 March 2015 | 123 | 92 |
| Share outranked on rotation before time zero | 51.5% | 49.7% |
| Left out: a wearer coda within 4 s | 704 | 275 |
| Left out: too few matches | 709 | 222 |
| Left out: overlaps an earlier call | 136 | 69 |
| Left out: no movement record | 28 | 7 |

For prediction 1 another 474 of the 2,353 non-wearer codas lay near a call
behind the lead. To measure sensitivity we named a random matched moment the
pretend call and slowed its rotation at 2 to 4 s. *By date* is *p* ≤ .025 with
whole dates. *Full rule* adds the other two conditions.

| Planted change | Prediction 1, by date | full rule | Prediction 2, by date | full rule |
| --- | ---: | ---: | ---: | ---: |
| Nothing (false alarms) | 2.2% | 1.2% | 1.6% | 0.8% |
| Rotation × .7 in half of calls | **91.0%** | **76.8%** | 37.0% | 21.2% |
| Rotation × .7 in all calls | 100% | 100% | **94.5%** | **72.8%** |
| Rotation × .5 in half of calls | 100% | 97.8% | 78.0% | 51.0% |
| Rotation × .5 in all calls | 100% | 100% | 100% | 93.0% |

Planted changes are independent between calls. Real calls in one exchange are
not, so detection is on the generous side.

**Does real bunching raise false alarms?** We slid the whole call sequence of
each tag against its movement by a random amount of at least two minutes and
scored it as if it were real. That keeps the bunching and removes the meaning.
Prediction 1 averaged 50.1% over 360 runs and passed *p* ≤ .025 in 3.1% of
them. Prediction 2 averaged 49.9% over 120 runs and passed in 1.7%.

## Considered and dropped

Does a whale hold still when its own coda is **answered**, compared with the
same moment after a coda nobody answered? This would be the cleanest contrast.
It cannot be run here. In 231 of 325 cases the wearer calls again within 4 s,
which mixes its own calling into the measure. Forty calls remain, and a halved
rotation in half of them would be noticed in only 25% of studies.

## Prediction 3, added after scoring 1 and 2

Prediction 1 passed, with 44.7% and *p* = .004. Prediction 2 failed, with
54.9%. Two of the reports without a vote made us doubt prediction 1. A smaller
drop appeared with time zero moved 4 s **earlier** (47.1%, *p* = .001). In a
scan of every second from −20 to +20 s the call itself had the lowest score,
but four other seconds also passed *p* ≤ .025. So we test the same claim once
more, on calls that have not been compared with moments without a call before.

- **Calls.** The calls that prediction 1 left out, mostly for want of matched
  moments. Each lies at least 4 s from every call scored there. All other
  rules for calls stay the same.
- **Matched moments.** As in prediction 1, but 5 to 300 s away, with both
  prior rotation rates within .5, as in prediction 2, and at least two
  moments. We chose this from counts and sensitivity alone. The stricter match
  would keep 78 calls at most.
- **Score and decision.** The same measure, the same direction and the same
  three conditions. **Repeated** if all three hold. **Not repeated** if
  *p* > .025. **Inconclusive** otherwise.
- **What a miss means.** An effect as large as the reference would be missed
  in 15% of studies. One as small as in prediction 1 matches rotation × .8 in
  half of the calls, and would be missed in more than half of studies. A miss
  retires the reference size. It leaves a small effect open unless the score
  is at 50% or above, which we will read as evidence against it.
- **What a pass means.** The drop is tied to calls on these dates. The tags
  and whales are still the same, so it would not be an independent
  replication, and it would not show that hearing caused it.

Some of these calls served in prediction 2. That compares calls with other
calls and does not show how calls differ from moments without one.

| | Prediction 3 |
| --- | ---: |
| Calls kept, not scored before | 297 |
| Tags, dates | 19, 14 |
| Matched moments | 1,357 |
| Calls on the largest date, 2 March 2015 | 116 |
| Share outranked on rotation before time zero | 50.3% |
| Left out: a wearer coda within 4 s | 666 |
| Left out: too few matches | 254 |
| Left out: overlaps an earlier call | 120 |
| Left out: no movement record | 28 |

| Planted change | Mean score | By date | Full rule |
| --- | ---: | ---: | ---: |
| Nothing (false alarms) | 50.0% | 2.2% | 1.4% |
| Rotation × .8 in half of calls | 43.9% | 44.5% | 30.5% |
| Rotation × .7 in half of calls | 40.5% | **85.5%** | **71.2%** |
| Rotation × .5 in half of calls | 34.5% | 99.2% | 96.5% |

With the call times slid against the movement, prediction 3 averaged 50.5%
over 120 runs and never passed *p* ≤ .025. It leans slightly against the
claim.

## What this plan missed

Added after the scores. The plan compares the seconds after a call with moments
matched on the movement before it. It never asks whether the *same dip* also
comes before the call. It does, and we cannot show that the later one is
deeper. The pass of predictions 1 and 3 therefore does not separate a response
from a rhythm that calls and movement share. A new test needs that comparison
in its rule.

## Notes after the recount

Added on 2026-12-21 after a second implementation, written from this page
alone, found the same 302, 212 and 297 calls and the same scores. No rule or
number above changed. The recount showed what this page leaves open.

- *Prior rotation rate* has two definitions here. Over 5 s it is the mean of
  five one-second logs, the baseline of the measure. Over 2 s it is the log of
  1° plus the net turn over the 2 s, per second. The page should have said so,
  because other readings give prediction 1 a score of 47.2% (*p* = .037) or
  47.3% (*p* = .061). They give prediction 3 41.3% and 42.2%, and it passes.
- *About 35%* applies to 1° plus the rate, not to the rate.
- "This is the measure behind the lead" is not exact. The lead subtracted the
  same measure 8 s earlier as well. That is why its movement before the call
  could move the score, and why this one is matched instead.
- "No coda arrived" means that no non-wearer coda starts within 2 s of the
  moment. One may start later, also during the scored seconds.
- In prediction 2, calls whose previous coda is still sounding are left out,
  the wait runs from the end of that coda, matched calls lie 2 s apart, and
  implausible pulse intervals were not removed. Removing them, or rounding
  exact .10 ms differences the other way, leaves the prediction failed.
- Calls may share matched moments. 1,542 of the 1,653 are different.
- Prediction 3 is separate in its calls, not in its matched moments. About 40%
  of them lie within a second of one that prediction 1 used. Its section
  should have said so.
- Fork links three dates and Laius, Soph, Jocasta and TBB link others. One of
  the seven groups hangs on tag 114a, which has no scored call.
