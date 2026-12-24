# T01 · A fraction of a second can change which depth counts as a stay

**Only two of four Norwegian deployments can supply enough cases
for [#481](https://github.com/DenisSergeevitch/whales2human/pull/481),
even allowing any constant clock difference within ±20 seconds per
pair.** The test requires three. In one pair there can be at most
three marked buzz starts among the eligible minutes. In another
there can be at most three stays. Each needs eight. The prediction
that one whale's feeding buzz helps forecast a second whale staying
at that depth remains **inconclusive**.

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[dive intentions](dive-intention.md) audit. [First plan](../../experiments/layer-clocks-plan.md)
`6fd2e8eb` · [tie check](../../experiments/layer-ties-plan.md)
`6d625249` · [replay](../../experiments/layer_clocks.py).

## What changes at a minute boundary?

At a minute boundary on B, choose A's latest minute ending at least
60 seconds earlier. The **same minute** supplies a buzz-start flag
and a reference depth, the mean of its two edge depths. B is already
within 75 m of that center. A stay means B is still within 75 m at
both the next two minute boundaries. A different choice of minute
can change the answer even if the flag stays the same.

For example, on 2019-09-12, recipient `255c` at R row **42761** was
959.0 m deep. The next depths were 963.0 and 948.0 m. The reference
from `255b` row 41751 is 1,030.9 m. The second sample is 82.8 m
away, a miss. Move the `255b` clock from +16.8 to +16.9 s relative
to the archive, holding `255c` fixed. At +16.8 the minute ended
exactly 60 s earlier. At +16.9 it is too recent. Row 41750 gives
914.8 m, and both samples now count as a stay. **Both minutes have
a marked start.**

All four reversals on common B rows when crossing either alignment
are below. Each comparison goes from the archive to the opposite
side of the alignment, within the ±20 s range. Depths are in metres.

| Recipient row | A row before → after | Center before → after | Start both times | Stay before → after |
| --- | --- | --- | --- | --- |
| 245a 33666 | 33030 → 33031 | 247.6 → 162.8 | No | No → Yes |
| 245a 33873 | 33237 → 33238 | 311.9 → 402.9 | No | Yes → No |
| 255c 42761 | 41751 → 41750 | 1030.9 → 914.8 | Yes | No → Yes |
| 255b 41990 | 42995 → 42996 | 1491.2 → 1407.0 | Yes | Yes → No |

## Why the coverage bound holds between tested shifts

Give the first tag in a pair a shift *d*, leaving the other fixed.
The relative caller shift is *d* one way and *−d* the other. The
two clocks each advance by exactly 60 s per row. The eligible A
end lies in the lag interval **[60,120)** s, so the chosen row can
change only where both tags' minute boundaries align. These points
are 60 s apart, leaving at most one per pair in the 40 s range.
At exact alignment both directions take the 60 s lag. This gives
a third combination, distinct from either side. Masks, depths,
marks, follow-up and targets are fixed between alignments.

| Pair · first / second tag | d (s) | Starts | Zeros | Stays | Misses |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 · 241a / 241b | All | 120 | 106 | 122 | 104 |
| 3 · 244a / 245a | Below −6.2 | 3 | 20 | 6 | 17 |
| 3 | Exactly −6.2 | 3 | 22 | 7 | 18 |
| 3 | Above −6.2 | 2 | 24 | 8 | 18 |
| 8 · 255b / 255c | Below +16.8 | 8 | 15 | 2 | 21 |
| 8 | Exactly +16.8 | 11 | 13 | 3 | 21 |
| 8 | Above +16.8 | 14 | 14 | 3 | 25 |
| 9 · 259a / 259b | All | 43 | 41 | 24 | 60 |

The four minima must hold together in each qualifying group. Only
1 and 9 pass. Their 226 and 84 cue–decision row pairs survive
**every** shift. None from 3 or 8 do. In group 3 moving below the
tie loses 10 B rows, adds seven and replaces A on all 16 remaining
rows. In group 8 moving above it loses 10, adds 15 and replaces A
on all 13 remaining rows. The new cue minutes change five and three
flags respectively. The four reversals above all keep the flag.

## The forecast can change sign

We reproduced @storozhukkk's original 2019 calculation at `aff428e7`.
The observed stays were **93/173 after a start vs 63/186 after a
zero**. Fit on three deployments, test both directions of the
fourth together, and average the four mean log losses equally.
Gain is history loss minus loss after using the unexpected part
of the flag. Positive is better. Units are nats per forecast.

| Group · archive dates of B decisions | Cases | History | With buzz | Gain | Gain omitting group |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 2019-08-29 to 2019-08-30 | 226 | .749759 | .741604 | +.008154 | −.006719 |
| 3 · 2019-09-02 to 2019-09-03 | 26 | .449711 | .468089 | −.018378 | +.002125 |
| 8 · 2019-09-12 | 23 | .415995 | .406190 | +.009805 | −.007269 |
| 9 · 2019-09-16 | 84 | .452633 | .464217 | −.011584 | −.000140 |
| Equal groups | 359 | .517024 | .520025 | −.003001 | — |

Omissions keep the forecasts fixed. After the first calculation
we checked #481's `5b7f196c` update and [@siriusfreak's replay](https://github.com/DenisSergeevitch/whales2human/pull/481#pullrequestreview-6436396714).
The added 255d comparisons, with a reported pressure failure and
opposite signs on the same September date, remain separate. Our
bound covers the original four pairs only. We did not retest the
earlier years or rotations.

### Moving each caller versus moving an instrument

The published timing checks explicitly shift A separately in each
direction. At −20 s there are still 359 cases, but 12 B rows leave,
12 enter, and 12 of the other 347 change center. Three outcomes
flip. At +20 s, eight leave, ten enter and 17 of 351 change center.
One outcome flips.

| Shift on each caller | Cases | Gain | Gain on the 310 stable rows |
| --- | ---: | ---: | ---: |
| −20 s | 359 | −.006164 | +.000124 |
| 0 s | 359 | −.003001 | −.001715 |
| +20 s | 361 | +.002036 | +.000053 |

The last column rescores the same predictions on groups 1 and 9
only, equally weighted. Those rows keep their targets. Lags and
training data can still change. The −20 s challenge selects exactly
the cue–decision pairs obtained by aligning groups 3 and 8 at their
ties, although the lags differ. **No** joint set of pair clocks
within the range selects the +20 s challenge rows. Comparing sets
of `(A row, B row)` keys, even the smallest number of keys unique to
one side or the other is 23 in group 3 and 25 in group 8. As
#481 explains, these challenges measure sensitivity and do not
estimate a physical clock correction.

### One shift per pair

On the 81 combinations of −20, 0 and +20 s, refitting each time:

| Predictors | Gain range | Positive | At least +.002 | ≥3 groups positive | Positive after every omission |
| --- | --- | ---: | ---: | ---: | ---: |
| Original | −.003001 to +.003910 | 21 | 1 | 0 | 0 |
| Drop lag in both fits | −.001203 to +.000986 | 18 | 0 | 0 | 0 |

The only original fit reaching +.002 shifted `244a` by −20 s alone.
Gains by group were +.011769, −.003012, +.018747 and −.011864.
Omitting group 8 leaves −.001036. The stable rows alone give
−.000048 in that setting and −.003433 to +.003231 across all 81.
Even among 36 settings keeping all 359 original row pairs, three
gave positive gains, at most +.000122. The lag predictor alone
can change the sign without changing any target.

**What the 81 settings miss.** The initial grid skips both ties.
Our follow-up tested each and 0.1 s on either side while keeping
the other three clocks at their archive values.

| Group moved | d (s) | Cases in that group | Equal-group gain | Groups improved |
| --- | ---: | ---: | ---: | ---: |
| 3 | −6.3 | 23 | +.004810 | 3 |
| 3 | −6.2 | 25 | +.000034 | 2 |
| 3 | −6.1 | 26 | −.003821 | 2 |
| 8 | +16.7 | 23 | −.002980 | 2 |
| 8 | +16.8 | 24 | −.003457 | 1 |
| 8 | +16.9 | 28 | −.000358 | 2 |

At −6.3 s the gain even stays positive after every single omission
(minimum +.000314). Yet group 3 has only **three starts** and
group 8 only **two stays**. The strong-looking score still misses
the coverage rule. The grid counts are neither probabilities nor
bounds on the continuous score. With lag removed the two fits depend
only on the selected rows, so all `1 × 3 × 3 × 1 = 9` distinct
selections including exact ties exhaust the interval. Their gains
range from −.005507 to +.000986. None reaches +.002.

## Replay and limits

Use the [S160W archive](../../SOURCES.md#s160w-norway-2019-paired-tags)
at `0a36e4c`, SHA-256 checked on read. Credit Wensveen et al. (2025),
the 3S-2019-OPS field teams and wearer annotators. Use Python 3.11+
with NumPy, pandas and rdata (tested on 3.14.11, 2.5.5, 3.1.2 and
1.1.0 respectively). Keep the supplement outside the repository.

```sh
python3 -I experiments/layer_clocks.py "$D/S160W/Supplementary_data.Rdata"
python3 -I experiments/layer_clocks.py "$D/S160W/Supplementary_data.Rdata" --details --ties
```

Expect 74 and 4,379 lines. Shifts in the output are milliseconds.
`flow` gives first exclusions then kept. At zero, of 8,774 starting
minutes, 1,796 failed B history, 3,052 failed A time or history,
1,908 were shallow, 1,653 outside the band and six lacked follow-up.
Use six baseline boundaries with finite depths through each anchor,
five completed minutes with strokes and flags, both current B and
cue center at least 100 m, then two baseline B depths. Trust the
team's tag assignments, excluding [double deployments](../failed/two-tags.md).

Both logistic fits use the anchor depth, last signed and absolute
step, five-minute step, last and mean stroke counts on each tag,
B's last and mean buzz flags, A's preceding four mean, lag, signed
and absolute gap to center and projected distance after two more B
steps. Standardize on training rows only. Minimize summed log loss
plus five times squared slopes. Add `log(1.5) × (flag − predicted
flag probability)` to the stay log odds.

`trial` identifies the cue and B rows, lag (s), center, flag, stay
and B date. `view` gives group, forward and reverse shift, four
counts, support, losses, additions, shared B rows and changes of A
row, flag, center and outcome. `grid` gives lag included (1/0),
four shifts, supported groups, gain, stable gain, four gains and
four omissions. `near` and `selection` end with the same ten scores.
`NA` denotes no stable cases. A separate caller-first calculation
checked all joins at 50 ms steps including ties and fitted by a
trust-region method. Its first reader failed on `NA`. After fixing
that reader all 4,379 lines matched within 1e−8 for numerical scores.

The shifts are deliberately hypothetical. These minutes do not
locate a buzz within its bin. A zero allows ongoing sounds. The data
cannot identify arrivals or what B heard. Shared prey, dive phase
or an early movement already represented in B's history could all
matter. A new test needs more deployments, measured arrival times,
prey and continuous depth. Define the target independently of
clock alignment, for example from a measured prey layer, so a clock
check can change the cue while leaving the question fixed.

## Did B enter the band, or did the band move?

**In 69 of 130 first forecasts B was already in the new band a
minute earlier.** And on both additional pairs in T-481, every
first forecast that did mark an entry showed movement toward that
depth before the cue minute began. This dates part of the movement.
Whether hearing a buzz changed the later decision to stay is open.

2026-12-23 · Exploratory follow-up to [T-481's episode comparison](https://github.com/DenisSergeevitch/whales2human/blob/a751ee4ba9a4f6e01d175b1af58c34693fa6f0f3/theories/current/layer-stay.md#equal-weight-per-episode)
· [Plan](../../experiments/layer-entry-plan.md) `a5d38d187` after
the results above · [calculation](../../experiments/layer_entries.py)
`1770b8640` · prior movement check planned later at `72a3cc736`.

Take the first minute of each uninterrupted run of scored minutes
on the same B in a pair. **Entry** means that B was more than 75 m
from **this forecast's center** one minute earlier. A new forecast
can have a new center because A moved. Check the two changes separately
by moving only B or only the center from the previous minute.

| Pair | Runs | Entries | Already inside | Entries later in runs | Marked starts at first entries | Stays at first entries | Gain at first entries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 67 | 28 | 39 | 23 | 19 | 16 | +.022764 |
| 244a/245a | 19 | 11 | 8 | 1 | 0 | 2 | +.004577 |
| 255b/c | 22 | 14 | 8 | 1 | 4 | 1 | +.010234 |
| 259a/b | 22 | 8 | 14 | 17 | 5 | 3 | −.011569 |
| Extra 255b/d | 12 | 7 | 5 | 7 | 5 | 2 | +.045140 |
| Extra 255c/d | 11 | 6 | 5 | 3 | 3 | 0 | −.007317 |

Of the original 130 runs, 123 began after B was outside the old
band. Moving only the center would have sufficed in 35, moving
only B in 31, either change alone in 28, and both were needed in
29. In seven more the previous minute had failed the 100 m depth
screen despite passing the distance check. Six of those seven were
already inside the new band. Conversely, **42** later forecasts
in the same runs also marked entries when measured against their
own centers. These counts describe sampled depths, with no tracking
of a physical prey layer between samples.

### A gain on seven entries changes sign at a minute boundary

We checked the two extra pairs on 2019-09-12 after reading the
merged version of T-481. Fit on the 336 original forecasts outside
group 8. Keep predictions fixed when subsetting. Use the same
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) minute data,
with T-481's reading of [the field report](../../SOURCES.md#s164f-double-deployments):
255b/c/d are three wearers, 255a shares b's wearer, 254a belongs
to another experiment. [T-401](https://github.com/DenisSergeevitch/whales2human/pull/401)
found no measurement establishing proximity for these extra pairs.
Both reuse the same date as b/c. Even the entry at c row 42936
appears against two callers. Keep the extra pairs separate.

We reproduced T-481's per-minute, equal-run and first-only gains:
+.009451, −.010249, +.014009 on b/d, and −.016251, −.015276,
−.016510 on c/d. Of 1,319 starting minutes on b/d, the screens
above removed 255, 604, 163, 268 and zero in order. On c/d these
were 54, 238, 169, 275 and zero out of 752.

We expected a positive gain on the first forecasts that marked
entries on b/d. **It held on the archive clocks but failed the
stability check.** Across seven entries, mean loss fell from .946470
to .901330. Omitting any one left gains from +.013053 to +.069419.
Six were forecasts for b (+.069419). The single forecast for d lost
(.100532). The other five run starts were already inside and lost
on average (.029576). At d row 43398, d's previous depth missed the
old center by 85.7 m but lay just 6.7 m from the new one. The zero
on b lowered the probability of a stay that happened.

| Shift on 255d only | First entries on b/d | Lost / new B rows vs archive | Gain |
| --- | ---: | ---: | ---: |
| −16.9 s | 9 | 6 / 8 | −.002422 |
| −16.8 s (aligned) | 6 | 5 / 4 | +.000692 |
| −16.7 s | 7 | 0 / 0 | +.045684 |
| 0 s | 7 | 0 / 0 | +.045140 |

Wensveen et al. report a pressure failure on d. Of 235 consecutive
baseline minutes we also tried withholding the last 30 or 60,
including history and follow-up. At zero shift this left five or
four b/d entries (+.019802, +.018677). Crossing the three masks with
eight shifts, b/d gained in 16 of 24 settings (−.056915 to +.045684).
On c/d only five gained, all with the last hour removed and no stays
among the retained first entries. The counts give sensitivity to
specific choices, without estimating their likelihood.

### The approach began earlier in every extra-pair example

After seeing the split we predicted that **both** b/d stays at first
entries would show an approach already under way. In fact all seven
entries on b/d and all six on c/d passed this strict check. Use the
forecast center retrospectively. B was outside on one side at four
consecutive boundaries, moving closer each time. The first two were
strictly before the start of A's marked or zero minute.

| B row, both on b after a start on d | Four minutes before → forecast, signed distance to center (m) | Gain |
| --- | --- | ---: |
| 41923 | −483, −384, −300, −196, −71 | +.237662 |
| 42006 | +367, +306, +265, +160, +54 | +.147927 |

Removing those two known stays leaves −.013921 on the other five
entries. This is an outcome-selected diagnostic. At 42007 the
previous sample was now 86 m from the new center: another entry
in the same ascent. At 42008 that distance was 57 m.

On the original four pairs, first entries gave +.006501 with equal
pair weights, +.001081 to +.012525 omitting one pair. Prior approach
accounted for 15/28, 8/11, 13/14 and 4/8 respectively. Setting those
aside leaves 21 forecasts and +.004860, falling to −.000418 without
241a/b. Only one forecast remains on 255b/c. On 244a/245a all 11
entries had zero flags, so a gain there can come entirely from
lowering the forecast. **No pair except 241a/b meets all four
minima on first entries.** The original result stays inconclusive.
A failure of the strict approach check cannot establish a fresh
movement or time its onset.

### Reproduce the entry counts

```sh
python3 -I experiments/layer_entries.py "$D/S160W/Supplementary_data.Rdata" --details --approach
```

`flow` gives pair, minutes withheld, shift in ms, training size,
five exclusions and kept. `runs` gives run count, equal-run gain
and first entries lost and added against zero shift at that mask.
`part` gives subset, count, marks, stays, losses, gain and the range
after omitting one row. `row` locates B and A, flag, outcome, run,
reason, entry, previous and current offsets against each center
(old then new), and losses. `path` gives B, row, prior movement
indicator and five offsets. `approach` summarizes counts and gains.
`equal` gives omitted group (0 for none), retained groups and gain.
An independent caller-first join, run reconstruction and separate
optimizer matched all 1,736 lines to within 1e−8. The original
4,379-line replay is byte-identical.
