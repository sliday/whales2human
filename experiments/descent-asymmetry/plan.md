# Does a descending neighbour help predict the deeper whale alone?

24 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[The split by @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/2035#issuecomment-7987569756)
in [T-2035](../../theories/current/depth-yield.md) suggests that the
gain came entirely from the deeper track in 2020. In **different
recordings from 2018**, a downward adjustment for the deeper track
should beat both extending its own descent and adding a downward
step blind to its neighbour's direction. The reverse upward rule
should help less. A common descent to prey or an underprediction
of continuing dives could explain the old result.

## What has been seen

I saw T-2035's outcomes, the comment, [T-1789](../../theories/current/depth-refresh.md),
[shared depth](../../discoveries/shared-depth.md), [T-1522](../../discoveries/group-keeps-course.md)
and [T-1692](../../theories/failed/depth-disagreement.md) including
published 2018 results. During column inspection the first five
2018 next rates were printed (lines 2–6, one eligible pair on
July 10). Before any new score I stripped next_rate, counted
reciprocal rows, sign classes, files and dates, checked adjacent rows
and matching older depths and compared the masked 2020 matches with
known times and speeds. The counts below are known. No training,
reservations or untouched claims. The comment prompted the question.

Reuse @abarsegov's estimates from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
at repository revision 6b2e147fd56868b2cfa45c6b39b5bf72900b5e85.
[University of New Hampshire, JASCO Applied Sciences and the ADEON
team, NOAA NCEI (2020)](https://doi.org/10.25921/0ysj-0c90).
NCEI archive terms apply. No audio or serialized tracks read.
SHA-256 in [experiments/adeon](../adeon/), verify before scoring.

| File | SHA-256 |
| --- | --- |
| [season-dives.csv](../adeon/season-dives.csv) | `eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8` |
| [season-files.csv](../adeon/season-files.csv) | `45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda` |
| [season-pairs.csv](../adeon/season-pairs.csv) | `3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0` |
| [vertical-forecasts.csv](../adeon/vertical-forecasts.csv) | `2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003` |
| [test-files.csv](../adeon/test-files.csv) | `ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e` |
| [heading-pairs.csv](../adeon/heading-pairs.csv) | `3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d` |

| Use | Recording start dates in UTC |
| --- | --- |
| Test on spent 2018 files, BLE AMAR501 and 508 | Feb 6, 17, Mar 31, Apr 30, Jul 10, 14, Sep 10, 11, Oct 4, 6 |
| No match in 2018 | Mar 10, Apr 10, Sep 9, 12, Oct 8 |
| Development check only, BLE AMAR705 in 2020 | Apr 15, May 3, Jun 7, 8, 9, 12, 15, 21, 26, Jul 3, 4, 6 |
| No match in 2020 | BLE Mar 17, Apr 5, CHB Aug 8, SAV Aug 17 |

Keep every view on a date together, including [SAON and overlapping uses](../../SOURCES.md#which-recordings-overlap).
Check manifest digests do not overlap across seasons. Link basename
and station exactly, expanding AMARnnn.timestamp in 2018 to its four
AMARnnn.channel.timestamp files, channels 1–4. One four-channel file
in 2020. No repeated animals ruled out. No station transfer claim.

## From clicks to anonymous pairs

Begin at the exported forecasts. [2018](../adeon/season.py) and
[2020](../adeon/depth_checks.py) use one lander clock at 8 and
16 kHz respectively, no inter-recorder timing. Their [usual-click
screen](../adeon/neighbours.py) needs ≥60 clicks, median interval
>0.4 s and >40% within absolute log ratio <0.12 of a running seven-gap
median. [Pairs](../adeon/heading.py) require ≥20 s overlap, median
angular separation ≥5° at 25 evenly spaced times and <25% fixed-lag
copies each way. Check consecutive 60 s chunks from the later start,
≥20 clicks each, 3 s padding on the comparison track, largest share
in adjacent 4 ms bins within ±2.6 s. Whole-track screens and echo
assignment may use future evidence. They cannot establish hearing.

Forecast at t = 120, 180, … s from recording start with ≥120 s left.
For each track B, d and v are its fitted midpoint depth in metres
and rate in m/s (down positive) in [t−66,t−6). u is the rate in
[t−126,t−66). Predict y in [t+6,t+120). The six-second guards
limit smoothing. [Range and rate fits](../depth-disagreement/README.md#reading-the-clocks)
use direct and surface paths, 1,500 m/s, ≥30 clicks before t−6,
four slope and median rounds (zero slope below 90 s span, cap ±2 m/s,
residual <2.5 × 1.48 median absolute residual + 1 m), floor 50 m
and constant range after t. Require ≥12 paired clicks spanning ≥60%,
range ≤3,500 m, three rounds retaining ≥10 within 3 × 1.48 median
absolute residual + 1 m, absolute rate <2.5 m/s.

1. Hide next_rate. In each file require a unique reciprocal match
   both ways with unequal depths. Each depth_m must equal the other's
   neighbours_depth_m exactly at printed precision. Require adjacent
   source lines in either order. For 2018 require equal older_depth_m
   occurring on exactly these two lines in this file. The [exporter](../adeon/season_tables.py)
   writes the same earlier-layer estimate for all rows at one time.
   Use it only to check linkage. A rounded group mean or a repeated
   depth could fool us. The 2018 export requires earlier context.
2. In 2020 ignore time, whale and neighbour rate in matching. Require
   the resulting set to be exactly T-2035's 90 pairs by an independent
   join using file, second, distinct local IDs, reciprocal depths
   and reciprocal rates. Verify all IDs in heading-pairs. In 2018
   count separated pairs per file in season-pairs. No ID recovery.
3. Require finite histories. Use each match once, both roles. Count
   absent outcomes and score only with both present. The export
   already conditions on follow-up. Omitted clicks cannot be counted
   here. Check forecasts after altering outcomes, including an
   artificial outcome at t, on the fixed export. No exact times,
   path delay to B or clock bounds at B in 2018. Abstain on order.

## Fixed contest

From [T-2035](../depth-yield/plan.md#fixed-forecasts), x=d/500,
z=min(d,300)/300. A's depth and last rate are a,w from its row.
No clipping. Fixed coefficients developed in 2018–19, outside these files.

- H = .29 + .332v + .189u − .125x − .087z − .066x².
- C = .215 + .323v + .187u − .035x − .069z − .083x² + .01w + .128(a−d)/500.
- For deeper B let s=1, for shallower B let s=−1. F = C + s max(0,sw)/4.
- P = C + s max(0,sv)/4 extends B's own outward motion.
- D = C + s abs(w)/8 averages the added step for either sign of w.
  Keep C identical, including its small speed term, in every adjustment.

Average squared errors within role and date then equally over dates.
Use all pairs, including zero adjustments. Positive savings favour F.
Decide on 2018 alone. Require ≥60 pairs over ≥8 dates, ≥25 nonzero
steps each way and a perfect masked check. Otherwise inconclusive.
Retire this prediction if deeper C−F saves <.001 (m/s)² (the T-2035
floor), or deeper H−F, P−F, D−F or the excess of deeper C−F over
shallower C−F is nonpositive. Otherwise call it a candidate only if
all five remain positive dropping each date and all lower 95% limits
exceed zero. Else inconclusive. Use 20,000 draws of sorted whole dates
with replacement via CPython 3.11 Random(2035).choices, ranks 500 and
19,500 from one. No reselecting on 2020.

## Attempts to break the result

- Report per-date scores, largest win and miss, wins, losses and ties.
  Split actual adjustments by whether B was already going outward
  (sv>0). Report both their contributions with original denominators
  and savings averaged within each subset then over represented dates.
- For deeper C−F, weight files equally within dates, weight all pairs
  equally, take just the first pair per file, split recorders, drop
  July 10, and weight blocks of consecutive scored UTC dates equally
  after averaging their date means. Report all two-date deletion extrema.
- On files with ≥2 pairs, replace the **added** downward step by each
  other pair's in the same file, averaging losses over these alternatives
  before the date score. Preserve context and local activity. These
  are decoys, possibly from the future. Compare real and decoy steps.
- Recheck depth order by projecting both past depths forward by 36 s
  at v,w. Count ties and reversals. Score stable pairs separately.
- Independently recover the pairs and scores with decimal arithmetic.
  Save every ordered prediction, including misses, to an external CSV.

Replay with `python3 -I experiments/descent-asymmetry/score.py --rows FILE`
then `python3 -I experiments/descent-asymmetry/check.py --rows FILE`.
