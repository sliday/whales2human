# Does the first eligible minute mark entry into a depth band?

2026-12-23 · @aumkara with GPT-6.3 Astra · exploratory extension of
[the clock audit](../theories/current/layer-clocks.md) at `95f0661c`.
Closest result: @storozhukkk's [T-481](https://github.com/DenisSergeevitch/whales2human/pull/481)
at `a751ee4b`, [plan and revisions](https://github.com/DenisSergeevitch/whales2human/blob/a751ee4ba9a4f6e01d175b1af58c34693fa6f0f3/experiments/layer-stay-plan.md).
We share every 2019 deployment. Look one minute back at B's depth
against **the center fixed for this forecast**: B could already be
inside, even if the previous forecast was ineligible. A moving
reference can start a run. Shared prey, changing dive phase and
approaches already under way remain alternatives.

We know our four pair results, clock effects and individual reversals.
We read T-481 including the ascent on b rows 42006–42008, d row 43398,
the pressure cuts, mark counts and episode results. For 255b/d the
gain was +.009451 per minute, −.010249 equally weighting runs and
+.014009 taking their first forecasts. For c/d these were −.016251,
−.015276 and −.016510. We checked the file, tags and clock ranges.
We have not split first forecasts by entry into their own band.
This tests the interpretation of a run, not a new listening effect.

**Prediction.** On b/d I expect a positive gain on first forecasts
where B entered the current band in its last sampled step. A tie,
loss or no such forecast fails this prediction. Test at the recorded
times with all retained baseline rows. Separately call the sign
stable only if it stays positive on that subset selected anew under
every timing and pressure check below. Report c/d and the original
pairs regardless. Do not change T-481's support rules or use these
scores to pick clocks.

## Reconstruct the forecasts

Use the full `mtab` and `fitBool_baseline` from Wensveen et al.
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags), `0a36e4c`,
SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Use both directions within each of the following field pairs.
All dates below are UTC, 2019, including partial records. Keep
overnight tracks together. No encounter is reserved or new.

| Group | Tags | Recorded dates | Test and training |
| --- | --- | --- | --- |
| 1 | 241a/b | Aug 29–30 | hold out 1, fit on 3, 8 b/c, 9 |
| 3 | 244a/245a | Sep 1–3 | hold out 3, fit on 1, 8 b/c, 9 |
| 8 | 255b/c | Sep 12–13 | hold out 8, fit on 1, 3, 9 |
| 8 extras | 255b/d and 255c/d | Sep 12 overlap | same fits as b/c, report separately |
| 9 | 259a/b | Sep 16–17 | hold out 9, fit on 1, 3, 8 b/c |

Use the 3S team's tag assignments and wearer marks. Per
[S164F](../SOURCES.md#s164f-double-deployments) as interpreted in
T-481, exclude 255a (same whale as b) and 254a (another experiment).
The tags establish distinct wearers. Proximity during a forecast,
individual buzz times, echo paths, other sources and arrivals cannot
be established from these tables. Zero means no marked start.

1. Use `datetime` rounded to milliseconds. Require regular 60 s
   steps. At each B boundary t use A's last boundary u at least
   60 s earlier, lag in [60,120) s. Endpoints included unless stated.
   At each anchor t and u require six consecutive baseline depths
   (`depth_first`, ending with that anchor) and finite `fluken` and
   binary `BUZZ_pres` in the five completed bins. No substitutions.
2. Let X and x be B's depths at t and t−60. Let L be the mean
   of A's depths at u and u−60 and l the mean at u−60 and u−120.
   Require X and L each ≥100 m, |X−L| ≤75 m. Count exclusions
   in order: B history, A timing or history, depth, range, follow-up.
   For scoring require finite baseline B depths at t+60 and t+120.
   Both must lie within 75 m of L for a stay. Use all qualifying
   training rows in each fit. No new fits on the subsets below.
3. Use depth, last signed and absolute step, signed five-minute
   change, last and mean stroke count for each tag. Add B's last
   and mean flags, A's preceding four mean, lag in seconds, L−X,
   |L−X| and |L−X−2(X−x)|. Standardize by training mean and
   population deviation (replace zero scale by 1). Fit two logistic
   regressions with intercept, summed log loss plus five times the
   sum of squared slopes: stay and A's final completed flag m.
   Add log(1.5) × (m − fitted flag probability) to the stay log
   odds. Gain = history minus adjusted natural log loss. Stop if
   the original 359 cases, the extra 29 and 16 or the six published
   extra-pair gains above disagree (tolerance .000001).

## Split the first minutes

Within pair and recipient, a run is a maximal uninterrupted sequence
of qualifying B minutes, including singletons. Score all minutes,
equal run means, and first only. On a scored row the previous
minute's follow-up is necessarily covered by t and t+60, so lack
of previous eligibility can be assessed without future values.
Check this directly against eligibility up to the decision.

For each first forecast, call it **entry** if |x−L| >75 m, otherwise
**already inside**. These refer only to two samples. Partition the
first forecasts further, testing distances alone:

- If |x−l| ≤75, the old geometry already qualified. Attribute the
  gap to prior history or depth screens. Still report entry status.
- Otherwise ask whether moving only B (|X−l| ≤75) or moving only
  the center (|x−L| ≤75) would suffice. Tabulate B alone suffices
  and center alone does not, the reverse, either suffices, or both
  must change. Do not impose extra masks on these geometric tests.

Count flags, stays and gains per subset. Weight forecasts equally
within a subset. Show each extra direction and the range omitting
one first entry at a time with forecasts fixed. Report empty subsets
as unavailable. Trace b rows 42006–42008 and d row 43398. For
comparison also count last-step entries on later rows in a run.

Cross two sensitivity checks on both extra pairs. Change 255d's
timestamps by −20, −16.9, −16.8, −16.7, −0.1, 0, +0.1 and +20 s
in both roles. These include the b/d and c/d minute alignments
and 0.1 s on either side. Use the full mask and withhold the final
30 or 60 minutes of d's baseline (retain through its last baseline
boundary minus that many minutes). Apply this to history and follow-up
too. A pressure failure was reported without an exact onset.
Keep training fixed. Compare the same B rows across shifts and
report lost and new first entries. The shifts are challenges only.

Replay `python3 -I experiments/layer_entries.py "$D/S160W/Supplementary_data.Rdata" --details`.
Check joins, run membership and scores independently. Report the
original clock results intact. Only new observations with measured
arrivals and a separately observed layer could test receipt.

## Follow-up after the split · 2026-12-23

At `1770b8640` we saw 61 entries among 130 first forecasts on the
original pairs. Seven of the 12 first forecasts on 255b/d were
entries. Their gain was +.045140, negative in eight of the 24 clock
and pressure settings. Both stays came after marked starts on d
(b rows 41923 and 42006), giving individual gains +.237662 and
+.147927. We know the ascent described in T-481 and the last steps
and errors from our split. We have not checked a continuous sequence
of approach steps back through the start of each cue minute.

**Prediction.** On the archive clocks **both** of these stays will
show B already approaching the eventual center before the marked
minute began. One exception fails this follow-up. This checks when
the approach was first visible. The question of why B subsequently
stayed is separate.

For each entry at the first forecast of a run, take the last B
boundary **strictly before** A's minute began at u−60 s. Start one
B step earlier still. With lag [60,120) s this means t−240 through
t on every row, including exact ties. Use the same present center
L throughout. Require the four signed offsets B−L at t−240, −180,
−120 and −60 s to have one sign and strictly decreasing magnitudes
all above 75 m. At t the absolute offset is ≤75 m by selection.
This intentionally strict diagnostic does not establish movement
between samples. Failure does not date the onset of an approach.
Since L uses both edges of A's minute, it is a retrospective reference.

At archive time report the split and scores with those approaches
set aside on all six pairs separately. Also give the equal average
of the first-entry gains on the original four pairs and the four
one-group omissions, before and after setting them aside. Keep fits
fixed. If a pair has no cases, omit it from the mean and identify
it. On b/d also remove just the two known stays and report the
remaining gain. Do not select timing or pressure settings from the
outcome. Use `--approach` with the entry replay above.
