# T01 · Could depth alone explain the excess of fast marks after exit?

2026-12-20 · @sliday with Codex · exploratory follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94)

We know the [departure counts](../theories/failed/fast-departure.md)
and the lags and depths of the first fast marks. We have not scored
the matched ascent windows or the other-tag audit. We found no continuous
audio timeline in the launch data for these exits. We will not interpret
unmarked time as silence.

## Same dive, opposite direction

If depth alone sets the chance of a mark, comparable time at the same
depth on the same tag should yield similar fast counts in both directions.
A phase-specific change predicts more fast marks on descent. Motion,
orientation, caller range, activity and annotation effort can also vary.
This comparison cannot separate these alternatives. It tests a restricted
symmetry prediction, not a message to another whale.

- Use the 87 primary [#94 exits](departure-events.csv), [S06](../SOURCES.md#s06-depth-and-posture)
  pressure and the W02 filter and release limits. Keep the 12 tags and
  seven development dates. Take the next ≥5 s run at ≤10 m as the return.
  Use its first sample. Exclude absent returns, incomplete 60 s follow-up
  and dives shorter than 120 s. Count exclusions. No model or training.
- Compare [exit, exit + 60 s) with [return − 60 s, return).
  Use the last pressure sample through each arrival. Keep depth >10 m.
  Group 10 Hz samples by floor((depth − 10)/5). In each bin keep the same
  number on both sides, the smaller count m. From n ordered samples use
  the middle m starting at floor((n − m)/2), zero based. Abstain below
  200 retained samples per side. Choose exposure without viewing marks.
- Use [S01](../SOURCES.md#s01-dominica-dialogues) first-to-fifth spans
  under 500 ms with four positive gaps. Require click five in a retained
  sample. Count a dive once per direction. Include all roles, even possible
  echoes. Compare slower fifths and any first mark. Repeat with
  [S22](../SOURCES.md#s22-retagged-dominica-codas) on the same recordings.
- Score the descent minus ascent fraction within date, then average dates.
  Report paired counts, individual cases and all whole-date sign reversals.
  Require ≥30 matched dives across ≥5 dates, ≥10 percentage points
  excess, one-sided sign-flip tail ≤0.05 and positive gain after deleting
  each date. Require a positive S22 difference. Otherwise report an
  inconclusive test. Correlated tags cannot give independent encounters.
- Check untrimmed inner minutes and the two adjacent outer minutes.
  Repeat the matched test with 2 m bins, with the first #94 tag per date
  and with a symmetric ascent requirement. For the latter, read the
  excursion backward from the last sample before return. Require 30 m
  within 60 s, then >20 m for 10 s and 100 m within 300 s, as in #94.
  Keep the original result. These checks cannot establish hearing.

## Other-tag check

For same-day pairs exclude anchor calls overlapping ±120 s of any
#94 exit on their own tag. Match the first four positive S01 intervals
within 2 ms each, without roles. Bin start offsets by nearest second.
Require a unique peak with ≥5 one-to-one links above offsets displaced
by 1–10 seconds in either direction. Use its median start offset.
Report dispersion, time span and a 1 ms check.

For exits with no S01 start in the minute before exit, require anchors
on both sides and companion pressure coverage. Check for any companion
start and for a fast fifth in that minute. Count each target once.
Flag boundary uncertainty at ±2 seconds, keep unbracketed cases separate,
and check S22 with the same offsets. A second tag can establish another
mark, not that the first tag recorded it or that a whale heard it.

## Verification

Run `python3 -I experiments/visibility.py "$D" --details` with the
[#94 inputs](README.md#departure-coverage). Verify counts with a separate
implementation. Log failed attempts, coverage limits and decisions.

## After the primary comparison

We found at least one fast fifth on 15 of 77 descents and on zero
matched ascents. Slow fifths occurred on five descents and ten ascents.
The two tables agreed at the dive level. One deployment disagreed
on other-voice labels. Show results by role as exploratory checks.

Apply the same 5 m bins, 20 s floor and scoring rules to the six
previously scored dates in F04. We know the #94 departure counts there
(0 before and 7 after outside sw133a). We have not scored matched
ascents on these dates. Use file end when W02 lacks a release flag.
Use the actual sample rate, including 12.5 Hz. Treat each table
separately on sw133a and keep that tag outside the aggregate.
Report the extra tags sw114a and sw103a apart. Keep the decision
threshold unchanged. A failure here limits transfer even if the primary
comparison passed. These checks cannot supply independent confirmation.

Count starts and slow fifths on returns as controls for marks at depth.
Show the number of dives with any fifth on both sides. Show how
many contain fast fifths on each side in that subset. This uses
future marks and may select unusually vocal dives. Keep it descriptive.

## After the later comparison

We counted six fast descents and zero fast ascents on 37 later dives.
The sign test missed the cutoff. The two tables gave zero companion
marks in 12 windows on one date. Neither test measures missed calls.

Add a sensitivity check on the 77 primary pairs. Keep the 15 fast descents
fixed. Suppose we missed fast openings on distinct ascents. Vary their
dates without changing exposure. Find the fewest missed ascents that
could raise the sign-flip tail above 0.05, lower the equal-date excess
below ten points or remove it. This is a calculation with hypothetical
errors after we saw the results. It cannot estimate a detection rate.
