# Plan: after two whales overlap, who calls next?

@venglov with Claude Code (Claude Opus 5.6) · 23 December 2026 · parent
[T-1272](../../theories/failed/overlap-turn.md), its open lead `T36` · track
[T02](../../theories/current/shared-rhythm.md). Written before any outcome was
computed in this work. **Exploratory:** every date was used before, and the raw
contrast below was already published.

## The question in one paragraph

A tag wearer starts a coda. Within a second a companion joins in. Who starts the
next coda? [#1272](https://github.com/DenisSergeevitch/whales2human/pull/1272)
ran 65 tests and one survived correction for all of them: after such an overlap
the companion was next in 39 of 116 cases, against 175 of 294 without one. That
could be turn-taking: joining in hands the next turn back. It could also be a
stopwatch: a companion that called a moment ago is not due yet, whoever it
overlapped. #1272 named the second reading "an untested hypothesis that needs a
matched refractory control" and left the lead open. This is that control.

**Closest result.** `T36` itself. It shares all 13 encounters with this test
([register](../../tools/encounters.csv): the seven development dates and six
later ones). **What separates the explanations:** cases where both whales have
*just* called and only the order differs. A stopwatch hardly cares who joined
whom. A turn rule does.

Not repeated here: whether overlap reverses direction at the next coda
([T-569](../../theories/failed/reciprocal.md)), whether the last round sets
joint starts ([T-1099](../../theories/failed/last-round.md)), whether a repeat
changes what a pause predicts ([T-1262](../../theories/current/role-recovery.md)).
None of them scores `T36`'s outcome against each whale's own clock.

## Two explanations, two predictions

| | Two stopwatches | Turn rule |
| --- | --- | --- |
| Raw contrast (overlap vs none) | Strong, companion less often next | Strong, companion less often next |
| After each whale's own time since its last start is known | Nothing left | Companion still less often next |
| Both just called: companion joined wearer vs wearer joined companion | Nearly equal, as the clocks say | The joiner, whoever it is, is next less often than the clocks say |

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment), one view per date, the views
  of `T36`: sw106a, 114b, 119a, 061b, 078a, 085a, 090a (development) and 091b,
  097a, 100b, 103a, 115b, 134a (later). sw133b has no wearer label.
- [S04](../../SOURCES.md#s04-may-recordings), 20 and 23 May 2018, never scored
  for this question: the 27 launch worksheets minus those with a blank role
  column (sw140b 7, 8, 28, 30, 31, 33, 36, 38) and the two source-uncertain ones
  (sw140b 27, sw143a 8). Too small to decide anything. Descriptive.
- No sensor data. Hashes in [inputs.sha256](inputs.sha256).

**Valid coda.** At least three clicks, finite start, every listed gap (up to 40)
finite and positive. Clicks are start plus cumulative gaps. Decimal arithmetic
for every threshold. Order by start, then CSV line. Work inside one `REC`.

**Voices.** The wearer is `Focal` = 1. Each non-wearer `Whale` number in a `REC`
is a voice. These are annotators' labels, local to a recording, not proof of
identity or of hearing.

**Disputed wearer codas** (credited to both wearers on two tags of one date) are
found as in `T36`: equal click count, all gaps within 2 ms, start difference
within 1.5 s of the commonest whole-second offset when that offset has at least
five matches. They cannot be anchors.

## Cases, copied from `T36`

Anchor: an undisputed valid wearer coda starting at `t`. Prediction time `t + 1 s`.

- At least one valid non-wearer start in `[t − 15, t − 0.010]`.
- **Joined (cue 1):** a non-wearer start in `[t + 0.010, t + 1.000]` that is not
  a copy. A copy shares two or more clicks within 2 ms with the wearer's clicks up
  to `t + 1`, or has the same number (three or more) of clicks by then with all
  gaps within 2 ms.
- **Not joined (cue 0):** no non-wearer start there. Only copies there: drop.
- Drop if a non-wearer or unlabelled start lies within 10 ms of `t`, or an
  unlabelled one in the joining window.
- **Outcome:** the first valid coda starting after `t + 1` and at most 15 s later.
  Non-wearer = 1, wearer = 0. None, or unlabelled: no outcome, counted and left out.

`T36` also needed sensor coverage and kept anchors 5 s apart, because it measured
turns. Different anchors here always have different next starts, so the main
sample drops both conditions. The exact `T36` sample (first anchor kept greedily,
≥ 5 s apart; sw106a only when `t + 6 s` ≤ 30,625 s, its published tag release
minus 30 s; `t` ≥ 6 s) is scored next to it and must reproduce 39/116 and 175/294
or the difference is explained first.

## Clocks learnt away from overlaps

For every valid coda of a voice take the time to the same voice's next valid start
in the `REC`. Follow up to 30 s, or to the last valid start of any voice in the
`REC` if that is earlier (censored).

- **Clean intervals only.** Leave out an interval if another voice started within
  1.000 s before or after the coda that opens it, or if that coda is disputed. The
  clocks therefore never see what follows an overlap.
- **Own pace.** Split by the voice's previous own gap: up to the training median,
  above it up to 15 s, or none/longer. Medians per class (wearer, non-wearer),
  over clean intervals whose previous gap is at most 15 s.
- **Hazard** per 0.25 s bin to 30 s, per class and pace: `(events + 10·h) /
  (at risk + 10)`, with `h` the class hazard in the bin, `events / at risk`, zero
  if nobody is at risk. At risk counts intervals that reach the bin start, minus
  half of those censored in the bin. Within a bin the rate is constant,
  `−ln(1 − hazard)/0.25`, hazards capped at 0.99. After 30 s the rate is zero.
- **Newcomers.** A non-wearer voice silent for more than 30 s, or new, may also
  call. Constant rate: next starts by such voices divided by total waiting time
  (to the next start or 15 s) over training anchors with cue 0.

**Race.** At `t + 1` every voice with a valid start in the last 30 s runs on its
own clock from its own last start. The clocks are independent and know nothing of
overlap. `p` is the chance that a non-wearer is first, given that someone calls
within 15 s, integrated exactly between bin edges. Clocks for a date come only
from the other 12 dates.

## Test 1: is anything left of `T36`?

Logistic regression of the outcome with `logit(p)` (clipped to 0.01–0.99) as a
fixed offset, an intercept and the cue. **β** is what overlap adds beyond the
clocks. Also report the raw log odds ratio, without the offset.

Interval: the wider of (a) 2,000 bootstrap draws of `REC`s within dates, seed
1223, 2.5–97.5%, and (b) a delete-one-date jackknife with refitted clocks,
t on 12 degrees of freedom.

## Test 2: who joined whom

Pairs of starts by the wearer and a non-wearer, 0.010 to 1.000 s apart. The first
opens the pair: no valid start in the second before it. The joiner's class (wearer
or non-wearer) called at least once in the 15 s ending 10 ms before the opener.
Same copy, tie and dispute rules, applied to the wearer and non-wearer coda. If
several codas join, the first of the other class counts. Predict from one second
after the opener, with the same outcome and the same clocks.

**ρ** is the coefficient of +½ (companion joined) or −½ (wearer joined) with the
same offset and an intercept. Negative ρ: joining costs the joiner its next turn
beyond the clocks. Same intervals.

## Decision, fixed now

The published `T36` coefficient is −1.04. Half of it is −0.52.

1. **Clocks are enough. Close the lead** if β's 95% interval contains 0 and its
   one-sided 95% lower limit (5% bootstrap quantile, or jackknife t, whichever is
   lower) is above −0.52.
2. **Something is left. Keep the lead** if β's 95% interval lies below 0. It
   counts as support for a turn rule only if ρ's interval also lies below 0.
   Otherwise a misfit of the clocks is as good a reading.
3. **Wrong way round** if β's interval lies above 0: close `T36` in its published
   direction and report the reversal as exploratory.
4. **Undecided** otherwise.

If the raw log odds ratio is not below 0 with an interval excluding 0, there is no
effect to explain here: say so and stop.

**Forecast.** Leave-one-date-out Brier error, dates weighted equally, for: the
training rate; training rates by cue (what `T36` uses); the clocks alone, with
nothing fitted to outcomes; clocks plus intercept and cue fitted on training dates.

## Before scoring

`score.py --synthetic` builds 13 dates with the real numbers of recordings and
codas, but invented times. Whales have independent clocks (log-normal gaps, median
4.3 s as published in T-1099, log SD 0.35, one in eight codas followed by a pause
of 30 s on average). Three worlds, 200 data sets each: independent; the joiner's
next start is held back (rate × 0.35, the size of `T36`); the same at half size
(× 0.59). It reports the raw contrast, how often `T36`'s own rotation test (cue
rotated within a tag, here 199 rotations) calls the independent world
significant, and how often each verdict comes out. If the independent world gets
verdict 2 or 3 in more than 7.5% of data sets, or the method cannot tell the
worlds apart, fix it in a dated note before touching real outcomes.

## Checks named in advance

Each reports β: exact `T36` sample · clocks without pace · only one non-wearer
voice in the last 30 s · without 2 March 2015 · overlaps only when the median
pulse intervals differ by at least 0.15 ms · clocks that also learn from overlaps
· all non-wearers on one clock · slope of `logit(p)` free · the second tag views
(sw106b, 119b, 078c, 090b, 091a, 100a, 133a where they replace the first).
On S04: non-wearers on one clock, trained on all S19A dates; counts, observed
against expected, β and ρ if at least 15 anchors were joined.

A second program, written separately and sharing no code, must return the same
cases, counts, `p` and coefficients.

## What this cannot show

Labels can be wrong, most of all when codas overlap. A missing mark is not
silence. The order of starts is measured at the wearer's tag, not where the
companion is. If the clocks explain the contrast, whales may still take turns in
ways that this contrast does not measure. No cause, intent or meaning follows.

## Note 1, 23 December, before any real outcome was scored

The first synthetic run (200 data sets a world) behaved: with independent clocks
β had median −0.03, its interval held 0 in 194 of 200 and verdict 2 came out
twice, 3 never. With the joiner held back (× 0.35) verdict 2 came out 137 times,
at half size 68. Two things about the *invented data* needed repair. The scoring
rules are unchanged.

1. All invented recordings of a tag began at time 0, so the 5 s spacing of the
   `T36` sample ran across recordings and left about 24 joined cases, where the
   real one has 144. They now lie 10,000 s apart.
2. Whales are known to start codas together more often than their own rhythm gives
   (hazard ratio 1.81 in the first second, T-1099). That is no turn rule, and it
   must not look like one. Two worlds are added in which a whale 1.5 s or more past
   its own last start moves its next start to within a second of another's with
   chance 0.15: one without and one with the joiner held back (× 0.35). The error
   limit of 7.5% applies to the first of them too.

Details the text above left open, as coded. A gap of 30 s or more is censored at
30 s. The rotation test compares the number of joined cases with a companion next,
which orders rotations like the odds ratio. In S04 a row whose coda size differs
from its listed clicks is invalid, and all non-wearers count as one voice. The
clocks for a jackknife date leave out that date and the date being forecast.
In test 2, joiners that are disputed or copies are passed over, and pairs without
any other joiner are not cases.

**Rerun with the note applied, still before scoring** ([output](synthetic.txt)).
Verdict 2 or 3 with independent clocks: 2 of 200. With joint starts added: 1 of
200. With the joiner held back (× 0.35): 137 and 150 of 200, at half size 68. So a
turn rule of that size is found in about 70% of tries, and an "undecided" is a
likely answer for a weaker one. `T36`'s rotation test gave p ≤ .05 for 58 of 200
data sets of **independent** clocks, where 10 are expected.

## Note 2, 23 December, after the first score. Attempts to break it

**What the frozen test said** ([output](output.txt)): verdict 2. The published sample
came back exactly. β = −0.52 (−0.91 to −0.24), ρ = −0.55 (−1.02 to −0.08). So the
clocks as planned do not explain the contrast. Everything below was chosen after
seeing that. It can weaken the result. It cannot confirm it.

**The strongest rival now.** The planned clocks are coarse: three pace classes shared
by all whales. If a whale's own rhythm is steadier than that, the one that started
first comes due first again, with no rule about turns. This would push β and ρ below
0 as well. A second rival: some "joining" codas may be the wearer's own, credited to
another voice (reported for near codas in
[T-124](../../theories/current/reply-gap.md)). Such a companion never calls again.
It could lower the companion's share, but not that of a wearer who joins.

**A. Sharper clocks.** Pace = median of the voice's last one to three own gaps, going
back until a gap over 15 s. Training intervals are weighted by a normal kernel in
log pace, width 0.05, 0.1, 0.2 or 0.4. Voices without a recent gap keep the third
class. Smoothing as before. The width, or the planned classes, is chosen by the
held-out log likelihood of the clean intervals themselves, one date left out at a
time. The next voice plays no part in that choice. Then β and ρ again.

**B. Who changes its own timing?** For the pairs of test 2 follow opener and joiner
from the forecast until either calls again, a third voice calls, 15 s pass or the
recording ends. Observed over expected starts, by role and class. The rate ratio
joiner/opener is (O/E of joiners) / (O/E of openers) within a class, combined over
the classes with inverse variance weights 1/(1/O + 1/O). A turn rule needs it below 1
**for wearers too**: their identity is the best supported. Same two intervals.

**C. Overlap or just second?** Pairs 1 to 2 s apart, forecast 2 s after the opener,
nobody else between or in the second before. The second whale mostly starts after
the first has finished. Imprecise clocks predict ρ at least as negative as for joint
starts, because the head start is longer. A rule about joining predicts less.

**D. Real companions.** Test 2 with pulse intervals at least 0.15 ms apart, and with
the non-wearer voice heard at least twice in the 30 s before the pair.

**Reading, fixed now.** "A turn rule stays possible" needs all of: β and ρ intervals
below 0 with the chosen clocks (A), the joiner/opener ratio below 1 with its interval
(B) and below 1 for wearers alone as a point estimate, and ρ in C closer to 0 than in
test 2. If A brings either interval to include 0, the frozen verdict 2 is reported
together with "not robust to sharper clocks". If B or C fails, "something is left, no
turn rule shown". The invented whales of the independent and the held-back world go
through A to C first, 50 sets each.

**Invented whales through A to C, before the recordings** ([output](rivals-synthetic.txt)).
Three worlds were added first, in which each whale keeps a steady pace of its own
(log SD 0.25 between whales, 0.12 within), since that is the rival at stake. "A turn
rule stays possible" came out 0 of 150 times without one and 36 and 13 of 50 with a
joiner held back (looser and steady paces). Steady paces alone did not fool the
planned clocks. Together with a taste for joint starts they pushed ρ below 0 in 9 of
50. The sharper clocks caught all nine.

## Note 3, 23 December, after the rival tests. Where the rest sits

**Reading of Note 2** ([output](rivals-output.txt)): no turn rule shown. With the
chosen clocks β stays below 0 (−0.50, −0.85 to −0.15) but ρ reaches it (−0.52, −1.08
to +0.03). Joiner/opener rate × 0.78 (0.61 to 1.01), for wearers × 0.97. And ρ is no
smaller when the second whale starts 1 to 2 s later (−0.99). What is left belongs to
the *other* whale, not to joining.

One last, descriptive look at two dull explanations for a one-sided deficit. It
changes no verdict and is the last analysis on these dates.

- **E. Later, or not at all?** For opener and joiner of each class, own next starts in
  the 30 s after the forecast, whoever calls between, observed against the chosen
  clock in three bands of time since its own start (up to 4 s, 4 to 8, 8 to 30).
  Missing marks or a departed whale give a deficit in every band. A delay gives a
  deficit first and a surplus later.
- **F. Close finishes.** The companion's sound reaches the wearer's tag late, by 0.1 s
  for each 150 m. When both start together the wearer then seems first. Move all
  non-wearer starts 0.1, 0.2 and 0.3 s earlier, as if the companion were 150, 300 or
  450 m away, and repeat cases, clocks (planned), β and ρ from the start.

## Note 4, 23 December, after the last look. One prediction for May 2018

**What E and F said** ([output](last-look-output.txt)). F: moving the companion nearer
does not remove the contrast, so travel time is not its cause. E corrects the last
sentence of Note 3's opening. After a joint start the *companion* is on its usual
clock (226 own returns in 30 s, 228 expected, over all three bands of the joiner). It
is the *wearer* that calls again early: within 4 s 66 times against 40.1 as opener and
91 against 32.1 as joiner. The low companion rate in test B means that the companion
comes back after the wearer has gone first, not that it stays away.

This was found by looking, so it needs other recordings. S04 has been opened for the
next-voice counts only, never for how soon a wearer calls again.

- **Prediction.** On S04 the wearer's own next start falls within 4 s of its last
  start more often after a joint start (test 2 pairs, opener or joiner) than after a
  coda with no other voice within 1 s.
- **Score.** `RR = (O/E after joint starts) / (O/E after clean codas)`, band from the
  forecast (joint) or 1 s (clean) to 4 s since the own start, clocks of width 0.2
  trained on all S19A dates. Dividing by the clean codas removes a different tempo of
  the 2018 whales. All S04 non-wearers count as one voice, in training as well.
- **Interval.** 2,000 bootstrap draws of worksheets within the two dates, seed 1223.
- **Reading.** Held: lower 95% limit above 1. Failed: RR at or below 1. Otherwise
  undecided. Two dates cannot make it a finding either way.
- The same RR on S19A, clocks from other dates, and for non-wearers, for comparison.

**Whose are the early returns?** On S19A compare the median pulse interval of each
wearer coda with the median of all wearer codas on that tag. Share within 0.15 ms: early returns
(within 4 s) after joint starts, against all other wearer codas. A share lower by 10
points or more means that label mix-ups may make the lead.

**What May 2018 said** ([output](new-dates-output.txt)): undecided. RR 1.67 (0.82 to
3.13) for the wearer, all of it from 20 May. On 23 May no wearer called again early
after a joint start (0 against 1.9 expected). The non-wearers did too, 1.80 (1.15 to
5.06), which the S19A lead does not say. Pulse intervals: 150 of 157 early returns lie
near the tag's median, 931 of 991 other wearer codas do.

## Note 5, 23 December, two flaws in my own ratio

Note 3 called its look the last one on these dates. Writing up the result showed that
the ratio of Note 4 is badly built, so it is checked once more. These checks can only
weaken what is claimed. They change no earlier verdict, and May stays undecided.

1. **Dates are pooled.** RR divides sums over all dates. On 2 March 2015 the wearer is
   quick after *any* coda, and that date holds 88 of the 157 early returns but a
   smaller part of the clean codas. Its own ratio is 1.18, the pooled one 1.72. Use
   the Mantel-Haenszel ratio, which compares within dates only:
   `Σ O1·E0/(E1+E0) / Σ O0·E1/(E1+E0)`, 1 = joint, 0 = clean, sums over dates.
2. **Company is not matched.** A joint start needs a companion that called in the last
   15 s. A clean coda does not. Use only clean codas with a start of the other class
   in the 15 s to 10 ms before them.
3. **The same worry for β and ρ.** Fit them again with an intercept per date, planned
   clocks and width 0.2, bootstrap and jackknife as before.

First on invented whales, 50 sets a world, for the ratio with 1 and 2 applied. It must
be near 1 where nobody reacts to a joint start.

**Reading.** The early return of the wearer stays a lead on S19A only if the ratio
with 1 and 2 applied has its 95% interval above 1. "Something is left" stays only if β
with date intercepts has its interval below 0 for both clocks.

Also changed: the scorer reads `S04/` instead of `s04/`, as in the download commands
of the replay guide.

**Invented whales, before the recordings** ([output](note5-synthetic.txt)). Median
ratio for the wearer: 1.05, 1.00 and 0.89 in the three worlds without a reaction, 0.69
with a joiner held back. The interval lay wrongly above 1 in 5, 0 and 0 of 50. So it
is a little too narrow, and a lower limit just above 1 would mean little.

**What Note 5 said** ([output](note5-output.txt)): β stays below 0 with an intercept per
date (−0.51 and −0.49, both intervals below 0). The wearer's early return on S19A falls
from × 1.72 to × 1.30 (1.02 to 2.09).

## Note 6, 23 December, corrections after review of #1806

Written before rescoring. The first point comes from the maintainer's
[review](https://github.com/DenisSergeevitch/whales2human/pull/1806#pullrequestreview-6471187635),
which reproduced the main counts, the other two from
[automated](https://github.com/DenisSergeevitch/whales2human/pull/1806#discussion_r5025920856)
[comments](https://github.com/DenisSergeevitch/whales2human/pull/1806#discussion_r5025920861).
Each was checked against the data first. All three are right.

1. **Joiner against opener (test B): a coding error.** Note 2 follows every pair of
   test 2 until someone calls, 15 s pass or the recording ends. The program was given
   only the pairs with a next start. That left out 15 of 498 (8 companion joins, 7
   wearer joins) because of what happened later. Now all 498 are followed. Old values:
   × 0.78 (0.61 to 1.01) for both, × 0.97 (0.64 to 1.32) for wearers, × 0.59 (0.28 to
   1.24) for others. The invented whales went through the same line and are rerun.
2. **Newcomers and the end of a recording: a flaw in the frozen rule**, which the
   program followed. A case without a next start counts as 15 s of waiting. But 30 of
   the 32 such cases with nobody joining lie less than 15 s before the last mark of
   their recording. What follows is unknown, not silent. Own intervals are cut there,
   this one should be too. Exposure falls from 2,060 to 1,610 s and the newcomer rate
   rises from .0083 to .0106 per second (17 newcomers). `--censor` applies the cut to
   every number of `score.py` and `rivals.py`. The frozen rule stays the default,
   because it was fixed in advance, and both are published. **If a verdict or reading
   differs, the one with the cut counts.**
3. **Disputed wearer codas in May 2018: a gap in the screen.** Three sheets left out as
   second views (sw140b 19, 21, 26) were never read, so the screen of this plan could
   not work. Nine wearer codas (3 in sw140a 15, 6 in sw140a 16) are credited to the
   wearer of the other tag as well, as
   [T-493](../../theories/current/may-join.md#corrections-after-review-493) found. The
   sheets are now read for the screen only. Reading them is not enough: each S04 clip
   has a clock of its own (offsets +1.19 and −18.28 s), and one commonest offset per
   pair of *tags* would miss the three in clip 15. For S04 the offset is taken per pair
   of *clips*. S19A is unchanged. The plan excluded disputed codas from the start, so
   the corrected May numbers replace the old ones, by the reading of Note 4. Old
   values: wearer × 1.67 (0.82 to 3.13), undecided.

Also counted, because a screened coda can still be somebody's *next* start: how many
early returns are disputed codas themselves.

[check_notes.py](check_notes.py), new and without shared code, recomputes the point
estimates of all three corrections.

**What came out** (same day; default rule [here](rivals-output.txt), with the cut
[here](with-cut/output.txt)). No verdict or reading changed under either rule.

1. × 0.78 (0.61 to 1.01) for both, × 1.02 (0.70 to 1.49) for wearers, × 0.55 (0.23 to
   1.32) for others. The review had found the same. "A joining wearer does not wait"
   was too firm. The test shows no sign of waiting and cannot exclude it.
2. With the cut: β −0.521 (−0.913 to −0.241), ρ −0.550 (−1.018 to −0.082), and with
   width 0.2 −0.501 (−0.846 to −0.156) and −0.527 (−1.080 to +0.026).
3. All nine disputed codas of May had no other voice in the 15 s before them, so no
   next-caller count changes. Wearer × 1.61 (0.77 to 3.03), still undecided. Within
   dates × 1.29 (was 1.41), in company × 0.91 (unchanged). No early return, in S19A
   (157) or in May (26), is a disputed coda.
4. Invented whales. The frozen test is unchanged to the byte. With all pairs in test B
   the joiner/opener medians move by .02 at most and every count of readings stays
   ([output](rivals-synthetic.txt)). [With the cut](with-cut/synthetic.txt) verdict 2
   comes out 2 and 1 times in 200 without a turn rule, as before, and 136 and 150 times
   with a joiner held back (× 0.35; before 137 and 150). At half size 66 (before 68).
