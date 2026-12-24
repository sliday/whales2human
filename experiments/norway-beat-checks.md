# S09 Norway click-beat replication — recorded outputs

[Plan, frozen before scoring](norway-beat-plan.md) · [click extractor](norway_beat_clicks.py) · [primary scorer](norway_beat.py) · [independent verifier](norway_beat_check.py) · [click-table SHA-256 manifest](norway-beat.sha256) · [result](../theories/failed/norway-click-beat.md).

All outputs below are verbatim from runs on Linux (Python 3.12.3, NumPy 2.5.5, SciPy 1.18.1, h5py 3.16.0). The frozen plan and SHA-256 manifest were committed at `23cf1c201` before any real-time (`move = 0`) pair statistic was computed on the six held-out encounters.

## Before scoring

### Self-tests

```text
$ python3 -I experiments/norway_beat.py --test
self-tests passed
norway_beat self-tests passed (including beat_pace.test())

$ python3 -I experiments/norway_beat_check.py --selftest
norway_beat_check selftest passed
```

### Blind gate and planted-effect power on the six held-out encounters

`python3 -I experiments/norway_beat.py "$D" --power 100 --procs 12` (zero real-time pairs; shifted 2–10 min pairs only):

```text
== Whales followed by 3D tetrahedral direction. Nothing here pairs two whales at the same time
  2023-12-01: 83005 clicks, 1126 tracks, 569 whale-minutes, median 4 and at most 9 at once
    interval 0.737 s (5-95%: 0.46 to 1.06); changes by 31.0 ms from one to the next (SD; quartiles 21.6 and 44.4)
    correlation with the changes one to 6 clicks later: +0.12 +0.07 -0.07 -0.06 -0.08 -0.09
    change of pace per 10 s 11.4% (SD); 1414 kept, 140 jumps left out
  2023-12-19: 66621 clicks, 723 tracks, 189 whale-minutes, median 2 and at most 7 at once
    interval 0.694 s (5-95%: 0.33 to 1.04); changes by 35.5 ms from one to the next (SD; quartiles 23.8 and 45.9)
    correlation with the changes one to 6 clicks later: +0.08 -0.00 -0.09 -0.09 -0.04 -0.07
    change of pace per 10 s 11.8% (SD); 527 kept, 117 jumps left out
  2023-12-24: 28010 clicks, 314 tracks, 96 whale-minutes, median 1 and at most 5 at once
    interval 0.833 s (5-95%: 0.45 to 1.22); changes by 36.8 ms from one to the next (SD; quartiles 26.0 and 54.2)
    correlation with the changes one to 6 clicks later: +0.07 +0.02 -0.07 -0.07 -0.08 -0.13
    change of pace per 10 s 11.6% (SD); 286 kept, 37 jumps left out
  2023-12-29: 67972 clicks, 854 tracks, 444 whale-minutes, median 4 and at most 9 at once
    interval 0.741 s (5-95%: 0.44 to 1.10); changes by 35.6 ms from one to the next (SD; quartiles 24.4 and 51.2)
    correlation with the changes one to 6 clicks later: +0.22 +0.06 -0.10 -0.10 -0.11 -0.11
    change of pace per 10 s 12.7% (SD); 1098 kept, 126 jumps left out
  2024-01-01: 43832 clicks, 552 tracks, 220 whale-minutes, median 3 and at most 7 at once
    interval 0.729 s (5-95%: 0.47 to 1.19); changes by 31.5 ms from one to the next (SD; quartiles 20.2 and 55.6)
    correlation with the changes one to 6 clicks later: +0.23 +0.06 -0.09 -0.10 -0.06 -0.06
    change of pace per 10 s 12.1% (SD); 572 kept, 50 jumps left out
  2024-01-11: 171745 clicks, 1584 tracks, 1046 whale-minutes, median 4 and at most 10 at once
    interval 0.635 s (5-95%: 0.38 to 0.90); changes by 24.8 ms from one to the next (SD; quartiles 18.3 and 32.6)
    correlation with the changes one to 6 clicks later: +0.24 +0.22 +0.00 -0.06 -0.10 -0.11
    change of pace per 10 s 11.4% (SD); 3030 kept, 244 jumps left out
== 999 moves of 2 to 10 minutes: mean (SD), pooled; by encounter
  beat: +6.6616 (1.9948); +11.1769 (6.7674); +14.1740 (34.5413); -3.9890 (41.8513); +10.7291 (9.0419); +5.9849 (11.9142); +5.4294 (2.0763)
  follow: +0.0027 (0.0114); -0.0005 (0.0291); -0.0051 (0.0804); -0.0001 (0.1128); +0.0075 (0.0332); -0.0027 (0.0511); +0.0034 (0.0144)
  converge: +0.0047 (0.0065); -0.0013 (0.0173); +0.0072 (0.0298); -0.0019 (0.0628); -0.0054 (0.0203); +0.0005 (0.0286); +0.0081 (0.0078)
  beat, nearest only: +9.1907 (3.2891); +13.0754 (10.3546); +17.8776 (42.2654); +1.8010 (52.3208); +18.0452 (15.7218); +8.5980 (17.4360); +7.3493 (3.3386)
  together: +0.0034 (0.0164); +0.0003 (0.0443); +0.0107 (0.1255); -0.0309 (0.2729); +0.0063 (0.0485); -0.0107 (0.0737); +0.0039 (0.0189)
  forecast gain: -0.0008 (0.0011); -0.0005 (0.0015); -0.0002 (0.0040); -0.0007 (0.0062); -0.0007 (0.0016); -0.0005 (0.0025); -0.0010 (0.0016)
== 100 planted data sets per size: share with p <= 0.017 for beat, follow, converge, beat, nearest only, together, forecast gain; its estimate, 5-95%
  beat, 1 ms from every whale heard: 0.06 0.02 0.04 0.04 0.00 0.01; +8.2298, +3.9531 to +11.7840
  beat, 1.5 ms from every whale heard: 0.22 0.04 0.00 0.11 0.00 0.03; +9.7092, +6.8205 to +13.8684
  beat, 2 ms from every whale heard: 0.59 0.02 0.01 0.27 0.01 0.01; +11.6658, +7.4469 to +15.7803
  beat, 2.5 ms from every whale heard: 0.89 0.03 0.03 0.35 0.01 0.03; +13.8382, +9.9639 to +19.5849
  beat, 3 ms from every whale heard: 0.99 0.01 0.02 0.69 0.00 0.04; +17.7367, +12.9697 to +23.1095
  beat, 4 ms from every whale heard: 1.00 0.02 0.01 0.96 0.01 0.03; +24.2788, +19.1818 to +30.9102
  follow, 0.02 from every whale heard: 0.01 0.14 0.02 0.00 0.00 0.13; +0.0198, +0.0024 to +0.0385
  follow, 0.03 from every whale heard: 0.01 0.34 0.02 0.02 0.01 0.28; +0.0251, +0.0042 to +0.0466
  follow, 0.04 from every whale heard: 0.00 0.67 0.04 0.02 0.02 0.49; +0.0368, +0.0171 to +0.0576
  follow, 0.06 from every whale heard: 0.04 0.98 0.12 0.03 0.02 0.84; +0.0554, +0.0354 to +0.0700
  converge, 0.01 from every whale heard: 0.01 0.02 0.31 0.00 0.02 0.26; +0.0165, +0.0003 to +0.0251
  converge, 0.02 from every whale heard: 0.01 0.05 0.77 0.02 0.02 0.68; +0.0270, +0.0145 to +0.0362
  converge, 0.03 from every whale heard: 0.00 0.07 0.99 0.02 0.05 0.95; +0.0369, +0.0252 to +0.0462
  converge, 0.04 from every whale heard: 0.04 0.09 1.00 0.03 0.05 0.99; +0.0483, +0.0363 to +0.0584
```

### Development encounter (`2023-12-15`, excluded from held-out score)

```text
  2023-12-15: 22453 clicks, 293 tracks, 149 whale-minutes, median 3 and at most 6 at once
  2023-12-15: beat 108 pair-minutes and 2232 changes, pace 178 rows; 0 copies
  beat, 2023-12-15: +26.0361; +8.8069 (13.5217); z +1.27, p 0.1040
  follow, 2023-12-15: +0.0603; -0.0025 (0.0735); z +0.85, p 0.3820
  converge, 2023-12-15: +0.0328; -0.0069 (0.0327); z +1.22, p 0.1810
  DEV added-recording control (<=10%, 133 pair-min, 281 pace rows): beat -1.5252 vs +13.2008 (16.1531), z -0.91, p 0.8010
```

## Primary frozen scored run

`python3 -I experiments/norway_beat.py "$D" --procs 12`:

```text
== Real pairs, copies left out
  2023-12-01: beat 498 pair-minutes and 10501 changes, pace 809 rows; 28 copies
  2023-12-19: beat 13 pair-minutes and 243 changes, pace 59 rows; 0 copies
  2023-12-24: beat 6 pair-minutes and 109 changes, pace 6 rows; 0 copies
  2023-12-29: beat 344 pair-minutes and 6901 changes, pace 601 rows; 2 copies
  2024-01-01: beat 108 pair-minutes and 2224 changes, pace 216 rows; 8 copies
  2024-01-11: beat 1632 pair-minutes and 41402 changes, pace 3083 rows; 24 copies
== Real pairs against pairs 2 to 10 minutes apart: value; mean (SD) of the moves; z and p
  beat, pooled: +5.8261; +6.6616 (1.9948); z -0.42, p 0.6540
  beat, 2023-12-01: +11.2286; +11.1769 (6.7674); z +0.01, p 0.4400
  beat, 2023-12-19: +11.0433; +14.1740 (34.5413); z -0.09, p 0.4490
  beat, 2023-12-24: -115.3830; -3.9890 (41.8513); z -2.66, p 0.9900
  beat, 2023-12-29: +14.0551; +10.7291 (9.0419); z +0.37, p 0.3670
  beat, 2024-01-01: +27.7917; +5.9849 (11.9142); z +1.83, p 0.0240
  beat, 2024-01-11: +3.4421; +5.4294 (2.0763); z -0.96, p 0.8660
  follow, pooled: +0.0124; +0.0027 (0.0114); z +0.85, p 0.3700
  follow, 2023-12-01: +0.0222; -0.0005 (0.0291); z +0.78, p 0.4640
  follow, 2023-12-19: +0.0383; -0.0051 (0.0804); z +0.54, p 0.5940
  follow, 2023-12-24: +0.1155; -0.0001 (0.1128); z +1.02, p 0.3340
  follow, 2023-12-29: +0.0208; +0.0075 (0.0332); z +0.40, p 0.6620
  follow, 2024-01-01: +0.0838; -0.0027 (0.0511); z +1.69, p 0.0690
  follow, 2024-01-11: +0.0035; +0.0034 (0.0144); z +0.01, p 0.9740
  converge, pooled: +0.0035; +0.0047 (0.0065); z -0.17, p 0.8620
  converge, 2023-12-01: +0.0210; -0.0013 (0.0173); z +1.29, p 0.2430
  converge, 2023-12-19: +0.0005; +0.0072 (0.0298); z -0.23, p 0.8390
  converge, 2023-12-24: -0.2693; -0.0019 (0.0628); z -4.25, p 0.0010
  converge, 2023-12-29: -0.0106; -0.0054 (0.0203); z -0.26, p 0.7640
  converge, 2024-01-01: +0.0125; +0.0005 (0.0286); z +0.42, p 0.6860
  converge, 2024-01-11: +0.0023; +0.0081 (0.0078); z -0.74, p 0.5200
  beat, nearest only, pooled: +13.1979; +9.1907 (3.2891); z +1.22, p 0.1030
  together, pooled: -0.0073; +0.0034 (0.0164); z -0.65, p 0.5220
  forecast gain, pooled: -0.0005; -0.0008 (0.0011); z +0.28, p 0.4640
  largest effects left at 95%: a push of 1.75 ms, following 0.0322, converging 0.0138
READING, beat: too small to forecast
READING, follow: too small to forecast
READING, converge: too small to forecast
```

## Independent zero-shared-code recount

`python3 -I experiments/norway_beat_check.py "$D" --procs 6` (standard and `--strict-ends`):

```text
== Independent recount (standard, 999 shifts)
  beat, pooled: +5.8261; +6.6616 (1.9948); z -0.42, p 0.6540
  follow, pooled: +0.0124; +0.0027 (0.0114); z +0.85, p 0.3700
  converge, pooled: +0.0035; +0.0047 (0.0065); z -0.17, p 0.8620
  beat, nearest only, pooled: +13.3779; +9.1781 (3.2873); z +1.28, p 0.0970
  together, pooled: -0.0073; +0.0034 (0.0164); z -0.65, p 0.5220
  forecast gain, pooled: -0.0005; -0.0008 (0.0011); z +0.28, p 0.4640
  largest effects left at 95%: beat 1.75 ms, follow 0.0322, converge 0.0138

== Independent recount (strict ends, 999 shifts)
  pair-minutes: 1516 (37758 changes), pace rows: 2789, copies: 58
  beat, pooled: +5.5251; +6.3496 (2.3664); z -0.35, p 0.6090
  follow, pooled: +0.0085; +0.0016 (0.0158); z +0.44, p 0.6490
  converge, pooled: +0.0200; +0.0042 (0.0080); z +1.98, p 0.0470
  largest effects left at 95%: beat 1.95 ms, follow 0.0379, converge 0.0314
```

## Added-recording synthetic detector control

`python3 -I experiments/norway_beat.py "$D" --control --moves 499 --procs 6` (24 raw summed audio streams: all 6 held-out encounters × offsets +13, +17, +21, +25 min):

```text
== Tracks with at most 10% clicks from the other half
  6059 pair-minutes, 10600 pace rows
  beat: +6.8921; +6.2449 (1.4509); z +0.45, p 0.3180
  follow: -0.0103; -0.0001 (0.0085); z -1.20, p 0.2180
  converge: +0.0009; +0.0018 (0.0052); z -0.18, p 0.8720
== Tracks with at most 30% clicks from the other half
  6700 pair-minutes, 11712 pace rows
  beat: +8.7314; +6.6698 (1.4750); z +1.40, p 0.0900
  follow: -0.0136; +0.0001 (0.0084); z -1.64, p 0.0980
  converge: +0.0019; +0.0016 (0.0050); z +0.04, p 0.9580
== Same moments processed alone: follow +0.0008 over 40191 rows
```

## Post hoc empirical planted-push upper bound and sensitivities

*(Note added 2026-12-22, updated 2026-12-24 after follow-up review of PR #1624: `--limit` was added after the frozen plan commit `23cf1c201` and all empirical planted-push upper bounds below are **post hoc**. The prior-PR exclusion check was rerun with `#85`, `#87`, and `#1030` windows added, and verifiable derived CSV tables — including `pace-rows.csv` for follow and converge — were exported under `experiments/norway-beat/`.)*

```text
== Verifiable table check without audio: python3 -I experiments/norway_beat_check.py --from-tables
== Table verification from experiments/norway-beat (2601 pair-minutes, 4774 pace rows, 999 shifts)
  beat, pooled: obs +5.8261; null +6.6616 (1.9948); excess -0.8356; z -0.42, p 0.6540; 95% limit 1.75 ms
  follow, pooled: obs +0.0124; null +0.0027 (0.0114); excess +0.0097; z +0.85, p 0.3700; 95% limit 0.0322
  converge, pooled: obs +0.0035; null +0.0047 (0.0065); excess -0.0011; z -0.17, p 0.8620; 95% limit 0.0138
  together, pooled: obs -0.0073; null +0.0034 (0.0164); excess -0.0107; z -0.65, p 0.5220
  forecast gain, pooled: obs -0.0005; null -0.0008 (0.0011); excess +0.0003; z +0.28, p 0.4640
== Per-encounter beat breakdown and information share
  2023-12-01:  498 pair-min (10501 chg), info 0.856028 (10.87%), obs +11.2286; null +11.1769 (6.7674); z +0.01, p 0.4400
  2023-12-19:   13 pair-min (  243 chg), info 0.023865 ( 0.30%), obs +11.0433; null +14.1740 (34.5413); z -0.09, p 0.4490
  2023-12-24:    6 pair-min (  109 chg), info 0.000955 ( 0.01%), obs -115.3830; null -3.9890 (41.8513); z -2.66, p 0.9900
  2023-12-29:  344 pair-min ( 6901 chg), info 0.809159 (10.28%), obs +14.0551; null +10.7291 (9.0419); z +0.37, p 0.3670
  2024-01-01:  108 pair-min ( 2224 chg), info 0.141655 ( 1.80%), obs +27.7917; null +5.9849 (11.9142); z +1.83, p 0.0240
  2024-01-11: 1632 pair-min (41402 chg), info 6.041771 (76.74%), obs +3.4421; null +5.4294 (2.0763); z -0.96, p 0.8660
== Per-encounter follow and converge from pace-rows.csv vs 999 shifts
  2023-12-01 ( 809 rows): follow +0.0222 vs -0.0005 (0.0291) p 0.4640; converge +0.0210 vs -0.0013 (0.0173) p 0.2430
  2023-12-19 (  59 rows): follow +0.0383 vs -0.0051 (0.0804) p 0.5940; converge +0.0005 vs +0.0072 (0.0298) p 0.8390
  2023-12-24 (   6 rows): follow +0.1155 vs -0.0001 (0.1128) p 0.3340; converge -0.2693 vs -0.0019 (0.0628) p 0.0010
  2023-12-29 ( 601 rows): follow +0.0208 vs +0.0075 (0.0332) p 0.6620; converge -0.0106 vs -0.0054 (0.0203) p 0.7640
  2024-01-01 ( 216 rows): follow +0.0838 vs -0.0027 (0.0511) p 0.0690; converge +0.0125 vs +0.0005 (0.0286) p 0.6860
  2024-01-11 (3083 rows): follow +0.0035 vs +0.0034 (0.0144) p 0.9740; converge +0.0023 vs +0.0081 (0.0078) p 0.5200
== Leave-one-encounter-out beat (exact 999 shifts from shifts.csv) and observed pace without 2024-01-11
  without 2023-12-01: obs +5.1670; null +5.9939 (2.0463); excess -0.8269; z -0.40, p 0.6530; 95% limit 1.78 ms
  without 2023-12-19: obs +5.8102; null +6.5761 (1.9924); excess -0.7659; z -0.38, p 0.6360; 95% limit 1.77 ms
  without 2023-12-24: obs +5.8408; null +6.6769 (2.0011); excess -0.8361; z -0.42, p 0.6450; 95% limit 1.76 ms
  without 2023-12-29: obs +4.8835; null +6.3446 (2.0090); excess -1.4611; z -0.73, p 0.7610; 95% limit 1.57 ms
  without 2024-01-01: obs +5.4236; null +6.6740 (2.0297); excess -1.2504; z -0.62, p 0.7350; 95% limit 1.65 ms
  without 2024-01-11: obs +13.6897; null +10.4959 (4.8954); excess +3.1938; z +0.65, p 0.2470; 95% limit 3.58 ms
  without 2024-01-11 pace (1691 rows): observed follow +0.0285, converge +0.0035
== Concentration from pair-minutes.csv
  all +5.8261, top1 +0.7923, drop1 +5.0338, drop5 +3.4480, cap95 +6.0770, cap90 +5.6595

== Without 2024-01-11 (5 encounters: 969 pair-min, 19978 changes, 1691 pace rows)
  beat: obs=+13.6897, null=+10.4959 (4.8954), excess=+3.1938, z=+0.65, p=0.2470, 95%_limit=3.5761 ms (undetermined)
  follow: obs=+0.0285, null=+0.0017 (0.0186), excess=+0.0268, z=+1.44, p=0.1450, 95%_limit=0.0633 (undetermined)
  converge: obs=+0.0035, null=-0.0013 (0.0112), excess=+0.0047, z=+0.42, p=0.6790, 95%_limit=0.0266

== Post hoc empirical planted-push upper bound, all 6 encounters (100 datasets/size): share <= real beat (+5.8261 ms^2)
  1.50 ms: 4.0% <= real (median +9.98, p5=+5.91)
  1.75 ms: 2.0% <= real (median +10.94, p5=+7.47)
  2.00 ms: 0.0% <= real (median +11.12, p5=+7.82)
  2.25 ms: 0.0% <= real (median +12.71, p5=+8.78)
  2.50 ms: 0.0% <= real (median +14.18, p5=+10.26)
  3.00 ms: 0.0% <= real (median +17.25, p5=+12.82)

== Post hoc empirical planted-push upper bound, without 2024-01-11 (100 datasets/size): share <= real beat (+13.6897 ms^2)
  2.50 ms: 19.0% <= real (median +18.74, p5=+9.81)
  3.00 ms: 10.0% <= real (median +21.38, p5=+12.77)
  3.50 ms: 4.0% <= real (median +24.20, p5=+14.80)
  4.00 ms: 2.0% <= real (median +29.93, p5=+16.44)
  4.50 ms: 0.0% <= real (median +32.81, p5=+21.99)
  5.00 ms: 0.0% <= real (median +38.43, p5=+24.34)

== Fixed-lag echo audit (3 ms wide, up to 15 s either way)
  median, 99th pct, max: real [0.068 0.329 1.000], moved [0.065 0.158 0.273]
  without 43 pair-minutes >= 0.2: beat +5.8400 vs +5.8261

== Concentration of beat information
  most informative 1%, 5%, 20% of 2601 pair-minutes hold 30%, 59%, 86% of info
  largest single pair-minute adds +0.7923 ms^2 (ratio 6.5x)
  all=+5.8261, drop top 1=+5.0338, drop top 5=+3.4480
  info capped at p95: beat +6.0770
  info capped at p90: beat +5.6595

== Leave-one-encounter-out sensitivity (999 shifts)
  without 2023-12-01: beat -0.8247 (p=0.6250); follow +0.0091 (p=0.4760); converge -0.0051 (p=0.4780)
  without 2023-12-19: beat -0.7482 (p=0.6330); follow +0.0099 (p=0.3840); converge -0.0001 (p=0.9920)
  without 2023-12-24: beat -0.8138 (p=0.6410); follow +0.0093 (p=0.4100); converge -0.0011 (p=0.8850)
  without 2023-12-29: beat -1.3964 (p=0.7400); follow +0.0092 (p=0.4270); converge -0.0003 (p=0.9710)
  without 2024-01-01: beat -1.1860 (p=0.7030); follow +0.0055 (p=0.6300); converge -0.0017 (p=0.8030)
  without 2024-01-11: beat +3.1938 (p=0.2470); follow +0.0268 (p=0.1450); converge +0.0047 (p=0.6790)

== Sensitivity: strict track ends (1516 pair-minutes, 2789 pace rows, 58 copies)
  beat: +5.5251; null +6.3496 (2.3664); z -0.35, p 0.6090
  follow: +0.0085; null +0.0016 (0.0158); z +0.44, p 0.6490
  converge: +0.0200; null +0.0042 (0.0080); z +1.98, p 0.0470

== Sensitivity: v_Top >= 0.0 (strictly below buoy; 1897 pair-minutes, 3522 pace rows, 32 copies)
  beat: +4.8127; null +5.9745 (2.1960); z -0.53, p 0.7320
  follow: +0.0053; null +0.0037 (0.0134); z +0.13, p 0.8830
  converge: +0.0046; null +0.0053 (0.0072); z -0.09, p 0.9220

== Sensitivity: 30 ms coincidence exclusion (2075 pair-minutes, 4774 pace rows, 62 copies)
  beat: +5.3840; null +7.0194 (2.6570); z -0.62, p 0.7190
  follow: +0.0124; null +0.0027 (0.0114); z +0.85, p 0.3700
  converge: +0.0035; null +0.0047 (0.0065); z -0.17, p 0.8620

== Sensitivity: 8.0-sample (~24 deg) 3D separation (2345 pair-minutes, 4272 pace rows, 62 copies)
  beat: +4.6801; null +6.8195 (2.1095); z -1.01, p 0.8570
  follow: +0.0089; null +0.0023 (0.0116); z +0.57, p 0.5510
  converge: +0.0026; null +0.0042 (0.0066); z -0.24, p 0.8320

== Sensitivity: excluding all minutes ever touched by prior PRs (#29/#68/#70/#85/#87/#1030; updated 2026-12-24)
  pair-minutes=2426 (93.27% of 2601), changes=57337, pace-rows=4439 (92.98% of 4774), copies=54
  beat: +4.9673; null +6.4494 (2.0903); excess -1.4821; z -0.71, p 0.7600; 95% limit 1.62 ms
  follow: +0.0168; null +0.0017 (0.0125); excess +0.0151; z +1.20, p 0.2200; 95% limit 0.0396
  converge: +0.0061; null +0.0048 (0.0068); excess +0.0013; z +0.19, p 0.8510; 95% limit 0.0146
```
