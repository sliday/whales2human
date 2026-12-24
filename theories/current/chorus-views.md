# T01 · Could another tag choice settle the chorus and dive test?

**No.** Choosing one tag with scored bouts per date in all 192 ways gives at
most **16** bouts made entirely of `1+1+3` codas and **four** dates
with both kinds of shallow bout. The plan in
[@gulldan's #474](https://github.com/DenisSergeevitch/whales2human/pull/474)
requires 20 and five. Pooling every recorder gives 23 such bouts,
but still only four dates with the shallow comparison. The prediction
about dives remains **inconclusive**.

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory
[dive intentions](dive-intention.md) check. [Coverage plan](../../experiments/chorus-views-plan.md)
`91768d00` · [source check](../../experiments/chorus-witness-plan.md)
`97ea0d60` · [review check](../../experiments/chorus-review-plan.md)
`0b5792a9` · [replay](../../experiments/chorus_views.py).

## What the extra recorders buy

We knew #474's result at `35b83999`, where only the 14 primary depth
files were available. We completed the planned all-tag count and
asked whether **any** one-tag selection could meet both requirements.
Changing tags can change the animal whose dive is scored, the calls
marked and how they are grouped. An extra recorder does not create
a new encounter.

We used the Dominica Sperm Whale Project recordings in
[Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al.'s S06 v2](../../SOURCES.md#s06-depth-and-posture).
Within each tag, group successive starts up to 60 s apart and require
three or more codas. A **unanimous** bout has only `1+1+3` labels.
All others form the comparison group. All 3,933 type fields are
filled. We do not require multiple voices. A positive means the
wearer crosses 20 m downward in the next 900 s and reaches 300 m
before returning above 20 m. Shallow means under 20 m at decision.

| Sample at last coda end | Unanimous | Other | Shallow unanimous | Shallow other | Dates with both shallow |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary tags | 6/15 | 19/70 | 5/7 | 16/35 | 4 |
| All 22 tags pooled | 13/23 | 29/101 | 9/11 | 23/48 | 4 |
| Primary, full 900 s observed | 6/15 | 18/69 | 5/7 | 15/34 | 4 |
| All, full 900 s observed | 13/23 | 28/100 | 9/11 | 22/47 | 4 |

Entries are bouts followed by a dive / scored bouts. The primary
tags are the seven [development views](../../experiments/README.md#which-recordings-count)
and the most annotated tag on each remaining date. All dates were
used before. We did not refit the movement model or choose a preferred
view after scoring.

### A bound you can check by hand

Only six dates supply any unanimous bouts. Here are all their
choices. The other eight dates contribute zero to both minima.

| Date | Tag | Unanimous | Other | Shallow unanimous | Shallow other |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 1/2 | 2/3 | 0/0 | 1/1 |
| 2014-04-29 | 119a | 1/2 | 1/3 | 1/1 | 0/1 |
| 2014-04-29 | 119b | 1/2 | 1/3 | 1/1 | 0/1 |
| 2015-03-26 | 085a | 1/3 | 4/10 | 1/3 | 4/6 |
| 2015-03-31 | 090a | 3/3 | 3/11 | 3/3 | 2/6 |
| 2015-03-31 | 090b | 2/2 | 3/10 | 2/2 | 2/6 |
| 2015-04-10 | 100a | 1/1 | 1/2 | 0/0 | 1/1 |
| 2015-04-10 | 100b | 1/1 | 0/3 | 1/1 | 0/1 |
| 2016-05-12 | 133a | 2/2 | 0/2 | 0/0 | 0/0 |
| 2016-05-12 | 133b | 0/5 | 0/4 | 0/0 | 0/2 |

The largest unanimous denominators by date sum to
`2 + 2 + 3 + 3 + 1 + 5 = 16`. Only April 29, March 26, March 31
and April 10 allow both kinds of shallow bout. Across six dates
with two tag choices, one with three and seven with one, the 192
selections give 12, 13, 15 or 16 unanimous bouts and three or four
mixed shallow dates. Each of the eight combinations occurs 24 times.
Only six to eight unanimous bouts are shallow.

The dive-rate difference (unanimous minus other) stayed positive,
but its size varied widely:

| Check | All bouts, percentage points | Shallow, percentage points |
| --- | ---: | ---: |
| Primary | +12.86 | +25.71 |
| Drop one primary date | +4.10 to +31.21 | +11.72 to +58.62 |
| All 192 selections | +6.67 to +41.69 | +5.38 to +29.29 |
| Omit 2016-05-12, 96 selections | +24.62 to +35.28 | +5.38 to +26.52 |

These are sensitivity ranges. The selections repeatedly use the same
dates. The biggest change on dropping a date comes from removing
2016-05-12 for all bouts and 2015-03-26 for shallow bouts. We retained
S19A file times throughout. Given the [sw133a clock disagreement](../failed/recipient-pace.md#may-12-clock-check),
omitting May 12 matters: it leaves just 10 or 11 unanimous bouts.

### Why another recount found 384 choices

After scoring, we read [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6436167421).
Allowing `114a` instead of `114b` reproduces the reported range and
median. Its single annotated coda cannot form a bout. The extra 192
selections therefore drop 2014-04-24, contributing 13 dates each.
We cannot tell from the review alone how those selections were made.

| Selection rule | Choices | Minimum | Median | Maximum | Shallow range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Scored bouts every day | 192 | +.06667 | +.24664 | +.41695 | +.05376 to +.29286 |
| Allow the empty day | 384 | +.06643 | +.25098 | +.46970 | +.05376 to +.30882 |

These are differences in fractions at the last end. Either rule
gives the same ceiling of 16 unanimous bouts and four mixed shallow
dates. Without May 12 the expanded set has 192 choices, +.24615 to
+.40104 overall and +.05376 to +.28125 shallow.

### Could the tag have come off?

`133b` was the only one of 22 retained traces never to reach 300 m.
Its maximum was 298.87 m before smoothing and 287.02 m after. All
nine bouts must therefore score zero for this endpoint on this
trace. This fact alone cannot distinguish the wearer's behavior
from incomplete observation.

We used two possible release times suggested in that review as
hypothetical recording ends. The table shows the population standard
deviation of acceleration on the three recorded axes. There were
no missing acceleration values in these intervals. The final column
starts at the cut and includes the first minute.

| Tag, file seconds | Minute before | Minute after | From cut to file end |
| --- | --- | --- | --- |
| 133b, 16320 | .695 / .342 / .274 | .006 / .009 / .014 | .472 / .511 / .291 |
| 103a, 21700 | .052 / .072 / .238 | .028 / .064 / .100 | .243 / .207 / .193 |

The drop is sharpest just after 16,320 s on `133b`. Variation over
the whole remaining record is much larger. These comparisons do
not verify either release time.

Both proposed cuts and the same cuts 30 s earlier remove just two
cases: `133b` row 3886 (unanimous, ending at 16,283.357 s) lacks
follow-up and `103a` row 3221 (other, ending at 21,828.099 s) is
outside. At last end the primary rates become **6/14 vs 19/69**.
At closure both cases are outside and the rates become **6/14 vs
21/69**. Neither was shallow. The ceiling falls to **15** unanimous
bouts and stays at four mixed dates, under both selection rules and
both clocks. Without May 12 the ceiling remains 11 and four. The
last-end difference after both cuts ranges from +.09034 to +.41290
on 14 dates, or up to +.46573 allowing the empty day.

## Which decisions share an outcome?

At the last end, the **25** primary positive bouts point to **19**
distinct first qualifying crossings on ten dates. Six crossings each
follow two bouts; three follow both labels. Those three account for
half the unanimous successes. In the shallow subset, 21 positives
point to 18 crossings, one shared across labels. The 15 unanimous
windows allow at most 13 non-overlapping 900 s intervals within
tags, six of seven when restricted to shallow bouts. Taking the
earliest finishing available window leaves the most room for the rest.

For example, on `sw090b` a comparison bout starting at S19A row 2314
ends at 3,750.385 s and a unanimous one at row 2343 ends at 3,874.184 s.
Both are shallow. They score **the same dive**, sample 43181 at
4,318.1 s. The other shared crossings are `090b` sample 283365
(rows 2451 and 2504) and `119b` sample 25496 (rows 3631 and 3655).
In both cases the earlier comparison bout ends at depth.

Across all 22 tags, 42 positives use 31 distinct tag/sample keys.
Eleven keys repeat, six across labels. The keys identify events
within a file; grouping them this way cannot establish independence
between tags.

### When is a bout over?

As the [review of #474](https://github.com/DenisSergeevitch/whales2human/pull/474#discussion_r4997910206)
points out, another start in the next minute can change the label.
Wait through 60 s after the last start or to the last end, whichever
is later. Count starts exactly at the boundary before closing the bout.
This assumes an immediately available annotation stream. The marks
cannot establish acoustic silence.

Keeping the old 900 s deadline loses **zero** observed onsets to
the delay. Restarting the 900 s clock at closure and recomputing
depth adds two primary successes, both after other bouts:

| At closure | Unanimous | Other | Shallow unanimous | Shallow other | Dates with both shallow |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary tags | 6/15 | 21/70 | 5/7 | 17/35 | 4 |
| All 22 tags pooled | 13/23 | 31/101 | 9/11 | 25/50 | 4 |
| Primary, full 900 s observed | 6/15 | 20/69 | 5/7 | 16/34 | 4 |
| All, full 900 s observed | 13/23 | 30/100 | 9/11 | 24/49 | 4 |

The `090b` bout at row 2286 now also predicts sample 43181. The
`103a` bout at row 3168 adds sample 117491. Thus the number of
distinct primary crossings increases by **one**, to 20. The primary
difference falls to +10.00 points overall and +22.86 shallow.
Across tag choices the ranges become +3.77 to +40.25 and +4.17 to
+27.78 points. The same coverage limits hold for both clocks with
either follow-up rule.

## Could a second tag support an outside caller?

We saw three shallow unanimous bouts with every `Focal` flag zero,
all followed by a dive, before planning this check. All three are
on the primary tags. The shallow comparison among bouts with only
zero flags gives 2/8 dives on the primary tags; requiring full
follow-up gives 1/7. No extra recorder adds a unanimous case with
these flags. The 157 missing focal labels on `133b` cannot count
as zeros.

Following the interval idea in [#81](two-tag-order.md), compare
the two S19A views on each of the three dates. Require equal click
counts (4–41), all gaps present and positive, and each gap within
strictly less than 1 ms. Estimate the other tag's offset by the
unique most common start difference rounded to seconds, leaving
out the candidate bout on the receiver. Require five distinct rows
per side in that bin. Keep pairs within 1.5 s of the offset only
if unique in both directions. Count a second-tag witness when
three or more calls are marked focal and `1+1+3` there and neither
30 s shift does as well as three.

| Receiver · first row | Calls | Matching calls | Focal, same type on other tag | Depth at start → closure (m) | Change in last minute (m) | Seconds to crossing from closure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 119b · 3655 | 12 | 4 | 4 | 21.19 → 14.50 | −3.38 | 461.35 |
| 090b · 2504 | 7 | 7 | 4 | 14.34 → 0.45 | −5.96 | 365.28 |
| 100b · 3019 | 55 | 0 raw | abstain | 21.73 → 0.14 | −10.75 | 435.51 |

For `119b` and `090b` the offsets are +1,870 and +1,450 s with
65 and 162 supporting pairs outside each bout. All four shifted
checks yield zero links. On `100b` there is only one pair in the
largest bin and no shape match for any of the 55 calls. Relaxing
the tolerance to 2 ms leaves all three decisions and the 11 links
unchanged. No call on these dates exceeds the available 40 gaps.

**Both supported cases share their dive with an earlier comparison
bout**, as shown above. The wearer was shallower at closure than
one minute earlier in all three cases. Neither observation separates
an effect of calls from ordinary surfacing and diving. The matches
use related annotations. They cannot establish a direct sound path,
the identity of every caller, what the wearer heard or whether it
answered. A new test needs independent encounters with synchronized
recordings, caller checks and prior movement, comparing forecasts
on distinct departures. The preprint's exchange definition remains
outside this audit.

## Replay and exclusions

Use Python 3.11+ (checked on 3.14.11, NumPy 2.4.4, SciPy 1.17.1).
Set `S19A` to the [retagged CSV](../../SOURCES.md#s19a-retagged-deployment)
and `D/S06` to the external directory of [v2 traces](../../SOURCES.md#s06-depth-and-posture).
The script checks [inputs.sha256](../../experiments/inputs.sha256)
and [recipient-pace.sha256](../../experiments/recipient-pace.sha256).

```sh
python3 -I experiments/chorus_views.py "$S19A" "$D/S06"
python3 -I experiments/chorus_views.py "$S19A" "$D/S06" --details --witness
python3 -I experiments/chorus_views.py "$S19A" "$D/S06" --details --witness --review
```

Expect 265, 1,716 and 1,786 lines. SHA-256 with all three flags:
`7799d31859bae5f5ecacd148a2926603c5dc2f50e56c6408a6cebf3d6d9f28ac`.

- `114a` has one row, too few for a bout; its pressure file was
  unnecessary. On the other 22 tags, 3,932 rows produce 11 short
  groups and 128 bouts. Primary: 3,146 rows, six short groups,
  89 bouts. Both lose three outside the retained `106a` record
  and one `090b` case without follow-up. The `090b` bout at row
  2524 was positive before the cut and drops only when requiring
  all 900 s.
- Pressure uses the trailing five-sample median, first sample
  replaced by the second and the #474 cuts 30 s before suspected
  release. Sample indices start at zero. File times use the
  preceding sample at 10 or 12.5 Hz. CSV rows count the header.
- `case` gives clock, tag, first row, size, seconds, unanimous,
  all nonfocal, shallow, first qualifying crossing (0 if none)
  and status. `tag`, `rates`, `choice` and `omit` give hits and
  totals for unanimous then other, repeated for shallow. `grid`
  counts selections by both coverage minima. `units` gives
  positive dates, distinct crossings, repeated, shared across
  labels, linked to unanimous, disjoint unanimous windows, early
  hits and the all-nonfocal counts. `pair` gives tag, tolerance,
  shift, both rows, focal and focal with matching type.
- A separate recount used three-of-five votes at both depth
  thresholds, decimal clocks, date-wise addition, exhaustive
  interval subsets and integer gap comparisons. Its first comparison
  used end times instead of row numbers for repeats. Correcting that
  field reproduced all 1,714 calculation lines including 1,152
  selection records. The review check added 70 verified lines.
  `review` gives cut, clock, whether an empty tag is allowed, omitted
  date, choices, minimum and maximum dates used, both coverage maxima,
  then minimum, median and maximum differences overall and shallow.
  No original score changed.

## Update · 2026-12-23 · Long calls and time on the whale

**Three of the six successful unanimous bouts lead to a dive that
also follows a comparison bout.** Those three crossings still count
for both labels when we require long calls, wait for the bout to
close and require the full 900 s within estimated wear. With 090b
removed, one such crossing remains on 119b. Thus even a success
with support from a second recorder can be a repeated outcome.

The [merged #474](https://github.com/DenisSergeevitch/whales2human/blob/8a9aeb99a97789171d05fa6e9f0fa75d8fbeccc7/theories/current/chorus-dive.md)
already reports the pooled sample, 384 selections and closure
check. Those agree with our recount. It also distinguishes the
**long** `1+1+3` in [Sharma et al. (2024)](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-wlm-whalelm-preprint)
from the broader rhythm label tested above. Its post hoc proxy
requires every coda to last at least 1.075 s. That moves the bouts
starting at rows 3435 (114b) and 3736 (133b) to the comparison.
Neither leads to a dive. The preprint requires multiple whales;
its exact exchange boundaries and tempo classification remain
unknown. The newly available 114a trace cannot add a bout from
its one listed call.

We recorded the [new checks](../../experiments/chorus-transfer-plan.md)
at `790386376`. The table uses last ends. The two middle columns
give the primary-tag counts, unanimous vs other. The last two
columns give maxima across the 192 original assignments, keeping
the choices fixed even when a tag loses all its bouts.

| Follow-up | Any `1+1+3` | Long only | Most unanimous, any / long | Most dates with both shallow, any / long |
| --- | --- | --- | --- | --- |
| Original | 6/15 vs 19/70 | 6/13 vs 19/72 | 16 / 14 | 4 / 4 |
| Full window in estimated wear | 6/14 vs 18/68 | 6/12 vs 18/70 | 15 / 13 | 4 / 4 |
| Also omit 090b and truncate at sensor gaps | 4/12 vs 16/59 | 4/10 vs 16/61 | 15 / 13 | 4 / 4 |

At closure the long-only rates become **6/13 vs 21/72, 6/12 vs
20/70 and 4/10 vs 17/61**, respectively. All coverage maxima
remain the same. In the last row only 12–14 dates contribute.
Pooling every tag under the middle rule yields 13/20 vs 28/101
for long calls at last end, still just four mixed shallow dates.

Three primary bouts drop on requiring full follow-up within
[@yesetsissenov's estimated wear](https://github.com/DenisSergeevitch/whales2human/pull/1632).
The 090b success at row 2524 lacks the full window. On 103a the
window at row 3221 runs past 22,118 s; on 133b row 3886 ends
after 16,260 s. Both ends of each of the eight same-type focal
links on 119 and 090 fall inside the respective wear intervals.
This does not settle mounting. The last screen discards **all**
of 090b because of uncertainty late in the record and stops 091a
at 6,432 s and 078c at 16,346 s. Those skips affect comparisons
across clocks; we applied no shift between coda and pressure time.
We used pressure throughout, with no compass or pitch classification.
[Surface annotation gaps](https://github.com/DenisSergeevitch/whales2human/pull/1487)
can split a bout or hide a comparison call.

Set `WEAR` to the unmodified
[deployments.csv](https://github.com/DenisSergeevitch/whales2human/blob/bc9f08023039d4dfd22b32d861d4913583ce358c/experiments/behaviour-labels/deployments.csv)
from #1632. The script checks its SHA-256.

```sh
python3 -I experiments/chorus_views.py "$S19A" "$D/S06" --details --witness --review --wear "$WEAR"
```

Expect 1,963 lines. `screen` gives screen, clock, label, sample,
the same nine counts as `rates`, distinct crossings, mixed-label
crossing count and their tag/sample keys. `bound` gives assignments,
minimum and maximum contributing dates, both maxima and the count
passing both. `loss` lists removed first rows, `shorter` the two
reclassifications, `wear-link` both tags, rows and coverage flags.
The separate vote-based calculation checked all 1,961 calculation
lines using date-wise addition for the bounds. All 16 flag
combinations matched the corresponding subsets of this output.
