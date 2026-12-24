# Plan · Does a foraging whale fall silent to listen when another whale makes a coda?

Owner @kateryna-che. Hypothesis, code and scoring by Claude Code. Committed before a coda and another whale's
silence were compared at their real times on any recording.

## Question

Whale A makes a coda, a short pattern of clicks. Whale B, in another direction, is hunting: it clicks about twice a
second. **In the next four seconds, does B interrupt its clicking more often than it does anyway?** A whale's own loud
clicks could cover what it wants to hear, so a listener might hush. The listener here is one whose earlier behaviour,
its own click train, we can see right up to the coda.

## Why this is open

- [T-1415](../../theories/current/hawaii-coda-effect.md) asked on the same array whether B changes its *pace* after a
  coda. It counted only whales that go on clicking and left stops unscored, because a whale that stops cannot be told
  from one that turned away.
- [T-1398](../../theories/failed/stop-or-turn-back.md) looked for hunts that *end*, needed five silent minutes and
  found 3 of 30 cases.
- [T-429](../../theories/failed/next-click.md) on tags: "We could not test if a whale stops clicking when it hears a coda."

A **pause** can be scored where a stop cannot. B is silent for 4 to 12 seconds and then goes on *from the same
direction*. It was neither lost nor turned away for good.

## Explanations and what each predicts

| Explanation | Pause after a coda | Pause just before it | After other sounds, or with codas from another recording | Track lost after a coda |
| --- | --- | --- | --- | --- |
| **Listening** | more | as usual | as usual | as usual |
| Shared change of activity (hunt ends, social time begins) | more | more | – | more |
| Masking, or the tracker | more | – | more | – |
| Own rhythm (search, chase, pause) | as usual | as usual | as usual | as usual |

## Data

NOAA PIFSC towed array, Hawaii 2017 ([S08](../../SOURCES.md#s08-hawaiian-array)), as click times and directions made from
the audio in [T-1171](../../theories/current/side-by-side.md) (four recordings) and
[T-1415](../../theories/current/hawaii-coda-effect.md) (42 more). Whales are told apart by direction alone, not by rhythm
or loudness. Detector, tracker and coda finder are imported unchanged. **All recordings were used before**, among others
for pace after codas (T-1415), so this is **exploratory**. No earlier page scored silence after a coda on them. The unit
is T-1415's encounter: detections less than 6 h and 100 km apart are one.

## Rules

1. **Event.** Every coda found by T-1415's rule. t0 and t1 are its first and last click.
2. **B qualifies** from clicks before t0 only: tracked for 15 s, at least 8 regular intervals in them, no silence as
   long as the one we look for, last click no more than two median intervals before t0, and a median direction at least
   1 ms from A's.
3. **Outcome.** The first silence that begins between B's last click before t0 and t1 + 4 s, and lasts at least 4 s and
   three of B's median intervals. If the track goes on afterwards (the tracker waits 12 s) it is a **pause**, otherwise
   a **loss**. No silence: none. Events closer than 16 s to the end of a recording are left out.
4. **Score.** Share of pairs (coda, B) with a pause, minus the share each encounter shows when all its codas move
   together by 60 to 600 s, 999 times. B's own habit, the whales present and the bunching of codas stay.
5. **p** is two-sided from the moves. **95% interval**: leaving out one encounter at a time (Student's t), never narrower
   than the moves give.

## Reading, frozen. The first that applies

| Result | Reading |
| --- | --- |
| fewer than 3 encounters with 20 pairs | too few cases |
| p ≤ .05, interval excludes 0, and the same just before the coda (10 s earlier, same sign, p ≤ .05, at least half the size) | already under way before the coda |
| the same in recordings added to themselves 13 to 25 min later, coda from one half and B from the other | made by the detector |
| the same after ordinary click runs or bursts | after any sound |
| p ≤ .05, interval excludes 0, none of the above | falls silent after a coda (or: clicks on) |
| p > .05 and the interval lies within ±8 points | no change of more than 8 points |
| anything else | undetermined |

**The hypothesis fails** unless the reading is "falls silent after a coda". Even that would be a timing link. It would not
show hearing, a message or a cause.

**Forecast, reported, no vote.** Leaving out one encounter, a logistic forecast from B's own last 15 s (pace, last three
intervals against it, share of irregular intervals, their spread), fitted on moved codas. Then the same with the average
change after a coda from the other encounters. Brier score, equal encounters.

**Also reported, no vote:** lost tracks after and before a coda, only the first coda of a bout, silences of 3 and 5 s,
windows of 2 and 10 s, directions 2 ms apart, each encounter and leaving each out.

## What was seen before this commit

- Counts and shares **with moved codas only** ([gate.txt](gate.txt)): about 452 pairs from 224 codas, 95% of them in five
  encounters; a pause in about 17% of pairs by habit.
- The rule was picked from 32 combinations of silence, window and event set by the smallest effect detectable on moved
  codas. A first version (3 s, 10 s, first codas) would have needed 20 more pauses per 100 pairs. The shortest windows
  and longest silences looked a little more sensitive, but 2 s leaves no time to react and 5 s leaves few pauses.
- With this rule, p ≤ .05 comes in 85% of trials if 8 in 100 further listeners pause, and 46% at 5 in 100. The interval
  is stricter: 50% at 8, 69% at 10, 96% at 15.
- The scorer was debugged with all events moved by 25 minutes. That run did show one real control, the added recordings:
  +0.1 points with 99 moves. Nobody can respond there.
- A different outcome was dropped before any score: the listener's **breathing** at the surface on the Dominica tags
  ([S06](../../SOURCES.md#s06-depth-and-posture)). Strokes and waves of about 5 s hide breaths in depth and pitch, and
  there is no audio to check a detector against.

## Limits known in advance

- Distance is unknown. B may be too far away to hear A.
- Hunting whales pause by themselves after a chase, so a small reaction would drown.
- A and B on the same or mirrored bearings are left out.
- Short pauses only. A whale that stops for good counts as lost.
- A silence at the array can be a whale that briefly points away. Pointing away *because of* the coda would be read as a pause.
- One archive, one season, and three encounters hold most cases.

## Added after the score, 23 December 2026

The rules above are unchanged. A [review](https://github.com/DenisSergeevitch/whales2human/pull/2256#pullrequestreview-6483806451) noted that several constants could only be found in the imported programs. They are, with their origin:

- **Tracks** ([T-1171, one whale, one track](../beat-pace-plan.md#one-whale-one-track), `follow` in [beat_pace.py](../beat_pace.py)). Each click joins the track whose predicted direction is nearest, if the miss is below four standard deviations and 0.25 ms. The prediction is a Kalman filter for direction and trend, with noise 0.08 ms/s^1.5 and 0.02 ms. A track ends after 12 s without a click and needs 18 clicks, counted over its whole length.
- **Echo.** A click at most 30 ms after the one before it in the track is dropped.
- **Regular interval.** Within 25% of the median of the 11 intervals around it (five on each side, fewer at the ends), and that median between 0.3 and 2 s. "Around" includes intervals after t0. **That contradicts rule 2 above.** The [result page](../../theories/failed/coda-hush.md#after-review) gives the counts without them.
- **Coda** ([T-1415](../hawaii-coda-effect-plan.md), rule 2, from [T-1090](../far-groups-plan.md), `runs` and `kind` in [array_codas.py](../array_codas.py)). Four or more clicks within 0.12 ms of one direction, gaps up to 0.45 s, median gap 0.06 to 0.33 s. At most 12 clicks and 2.5 s, or 25 clicks and 4 s if 70% of successive gaps stay within a third of each other. No other click within 0.15 ms of that direction closer than 1.5 times the largest gap. At most 8 stray clicks (within 0.5 ms of its direction from 10 s before it to its end, outside codas and bursts), and a direction at least 0.4 ms from the largest delay in the table.
- **Moves.** One random move for each recording, not for each encounter: 60 to 600 s, either way, both evenly drawn. Rules 2 and 3 are applied again after every move.
- **End of a recording.** Its last detected click.
