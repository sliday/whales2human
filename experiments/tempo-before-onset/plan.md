# How much of a close tempo match could precede the second voice?

@karasunokami · 2026-12-23 · exploratory · [Shared rhythm](../../theories/current/shared-rhythm.md)

The closest result is [T-1866](../../theories/current/tempo-agreement-scale.md)
on the very same 13 [S01](../../SOURCES.md#s01-dominica-dialogues) dates below.
**If the other voice's recent tempo helps anticipate the next click, the
closeness should survive holding the earlier role fixed with all its marks
already in, and a fresh opening should beat an older one from that role
after accounting for the returning voice's own history.** A change of
partners, unfinished calls or a shared local pace can give a small distance
between complete calls without that forecast working.

I know the published +0.04781 log-gap contrast (+0.05228 with duplicate
views removed), the broader 0–15 s result in open
[#2068](https://github.com/DenisSergeevitch/whales2human/pull/2068),
the later-call comparison in [T-34](../../theories/failed/rubato-following.md),
the selection problem in [#1250](../tempo-controls.md) and the five-click
forecasts in [#6 and #9](../../theories/failed/tempo-sign-bridge.md).
Those are different from accounting for every term of the original
contrast and testing which of two openings by the *same* A was most recent.
I checked LOG, SOURCES, open PRs and
[the data requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new observations or requests. Before this plan I checked the CSV digest,
columns and counts by tag and label, without scoring.

## One exploratory set

Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project.
Use only the [pinned dialogue CSV](../../SOURCES.md#s01-dominica-dialogues),
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Link only. Group all REC excerpts and all sensors of each listed
date, including overlapping [S19A and S06 views](../../SOURCES.md#which-recordings-overlap)
which we do not add. No training, reservation or untouched test.

| Previously used | Recording dates and S01 tags (omit sw) |
| --- | --- |
| Development | 2014-04-16 106a/b, 04-24 114a/b, 04-29 119a/b |
| Development | 2015-03-02 061b, 03-19 078a/b/c, 03-26 085a, 03-31 090a/b |
| Spent | 2015-04-01 091a/b, 04-07 097a, 04-10 100a/b |
| Spent | 2016-04-24 115b, 05-12 133a/b, 05-13 134a |

No partial dates allowed. Individuals can repeat. Also omit 090 and 091
together in case of one continuing encounter. Whale is a local role within
REC. Original assignments used acoustic and field evidence. This table
offers no independent check on splitting one caller, echoes, masking,
direct arrivals, path delays, attachment, posture or hearing. Use TsTo
and cumulative ICI in seconds on one recorder, no offsets or drift
correction, no between-tag time comparisons. There is no certified error
bound. This is a test of timing in annotations, conditional on marked
starts. Missing marks cannot imply silence.

## Account for the published contrast

Rebuild [the original S01 algorithm](../tempo-agreement-scale/score.py)
in file order. Require REC starting with sw and digits (day), a nonempty
Whale other than NA or #N/A, finite TsTo, integral nClicks ≥3 and all
n−1 finite gaps ≥0.015 s. Strip whitespace. Drop a call if all gaps
differ by ≤0.002 s from a kept call of that length in that REC. Repeat
with the parent cross-tag screen too. Register each within-REC survivor
before that extra screen, then discard matches by the same gap rule
against final survivors on other tags that day. Use both views for the
published reproduction only. The extra screen is the main audit.

For each retained call subtract the mean log(mean gap) of its kind
across the retained set from its natural log(mean gap). Kind is n and
the vector of flags gap >1.5 times its call median. This uses whole
calls and dates, solely for retrospective accounting. For each target B
require another REC that day and another day, plus both sets below of
other-role calls in B's REC. Near A starts (0,5] s earlier. Far starts
more than 15 s away in either direction. Distance is the absolute
difference of the centered values. Average over near calls per B, then
eligible B per date, then dates equally. Verify both parent contrasts
to five decimals before interpreting.

Each near pair contributes mean far distance F minus near distance D.
Partition its weight and signed contribution according to which marks of
A precede B's first click strictly. Use three bins, fewer than two,
at least two but short of the last, and all. Within each bin, when far
calls by A's role exist, split F−D into (F−S) + (S−D), where S is their
mean distance. If absent put the full term in a separate unmatched bucket.
Never redistribute weights. Report pair counts, date contributions, and
the signed share of the original total left in the all-marks S−D term.
Check a 0.25 s guard (as in [#9](../../theories/failed/tempo-forecast.md))
by requiring each click to precede B by strictly more than that margin.
Even a last click recorded earlier need not be recognizable as final.
This accounting cannot by itself show a directional response.

## Forecast without whole calls

A separate test of order, unlike the long/short class in open
[#3](https://github.com/DenisSergeevitch/whales2human/pull/3).
Use original starts, *without* outcome-dependent kind, length,
duplicate or far-neighbor filters. Fix the tag with most raw rows per
date from the inventory above to avoid counting tag copies. In table
order by date these are 106a, 114b, 119a, 061b, 078a, 085a, 090a,
091b, 097a, 100b, 115b, 133b, 134a. Repeat separately with the
runner-up where possible (106b, 114a, 119b, 078c, 090b, 091a, 100a,
133a, otherwise unchanged). No attribution to tag wearers.

At each annotated first click of B predict the time to its second click
in natural log seconds. Use REC, role and onset as given, even if assigned
retrospectively. Within REC sort starts by TsTo. Abstain in this order,
with any other row in that REC counting as a tie at the selected
onset. Use binary64 seconds as in the parent, computing click times
as onset plus the left-to-right sum of gaps.

1. Any tie at target time. No other role starts in the previous 5 s
   (left edge included). Tie at the latest such start, even with B.
   Its role is A and its opening is N.
2. No earlier start of that A strictly before N within 15 s of the
   target, or tie at that earlier role's last start. Call it O.
   No prior B within 15 s, or tie at its last start P. Both windows
   include their left edges. Intervening other starts are allowed.
3. For N, O and P require an observed second mark strictly before B.
   First gaps must be finite and ≥0.015 s. Never skip a missing
   opening in favor of an older one. Also abstain if any two of the
   six history clicks and target onset differ by ≤0.002 s, to reduce
   ambiguous credit. No other gaps, end times or future starts enter.
4. After predicting, separately count missing outcomes. Score only
   finite target first gaps in [0.015, 1] s. No penalty for absent
   follow-up. Report absolute errors by source line (header 1).

Let P, N, O now denote log first gaps. The prediction with the fresh
cue is 0.75 P + 0.25 N. Compare with the older cue 0.75 P + 0.25 O,
their arithmetic midpoint (same local pace and partner, order hidden)
and plain P. A quarter is a substantial partial move as in the
[T-34 sensitivity test](../../theories/failed/rubato-following.md),
not an estimated effect. The swap holds B's history, the recent A
values and setting fixed. It breaks which gap is credited to the most
recent start. A common changing pace could still favor recency.

Use mean absolute log error per date, average scored dates equally.
Primary gain = midpoint error minus fresh error. Require ≥100 outcomes
on ≥6 dates (at least roughly half the dates and many more calls than
dates). Otherwise inconclusive. Retain the update only for gain ≥0.01
(about one percent in multiplicative error), positive after every single
date deletion, and lower overall error than both O-based and P forecasts.
Otherwise retire this specific rule. Report the leave-one-date-out range,
date spread and paired date bootstrap percentile limits (10,000 draws,
Python Random(1866), choices with replacement from sorted day keys,
sorted gains at zero-based indices 249 and 9749). Descriptive only.

Challenge by requiring all three history second marks >0.25 s before
B, by swapping tag views as above and by omitting 090/091 together.
Report performance when P precedes the onset of O, to exclude a B
opening already following either cue (require P's second click before
O starts). Check that removing every later mark leaves forecasts and
abstentions before outcome scoring unchanged. None can rescue failure.

Run `python3 -I experiments/tempo-before-onset/score.py "$CSV" --details`
on the verified S01 file with Python ≥3.11. Show every target's fate,
the contributing row pairs, and verify the key counts and estimates
with an independent implementation before publication. Next test would
use synchronized localizations, reliable pre-call activity and measured
arrival bounds on new encounters, freezing roles before the forecast.
