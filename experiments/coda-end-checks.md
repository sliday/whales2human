# T-1085 recorded outputs · Does it matter whether the other whale's coda has ended?

[Plan](coda-end-plan.md) · [scorer](coda_end.py) · [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085). Outputs are verbatim.

**The outputs from here to the push times are the first ones, of 22 December, kept as they were.** Their column for the listener's own codas also counted the start it predicts. [The corrected outputs](#corrected-23-december-2026) are at the end.

## Gate, before scoring

`python3 -I experiments/coda_end.py "$D" --gate`

```text
== Anchors: this script's counts and risk rows, and the parents' recorded hazard ratios recomputed
  S19A wearer: silences 1002, starts 959, risk rows 100565, parent's HR 0.775679: pass
  S04 wearer: silences 244, starts 234, risk rows 12406, parent's HR 0.676369: pass
  S19A others: silences 1774, starts 1617, risk rows 103716, parent's HR 0.729940: pass
== Exposure, whether or not a start followed
  latest cue coda began 0.2-1.6 s ago: risk rows 27393, still running 17934, over for less than 2 s 9459, over for longer 0
  latest cue coda began 1.6-4.0 s ago: risk rows 65649, still running 81, over for less than 2 s 28041, over for longer 37527
  cue codas 3682 in 370 blocks; SD of duration 0.390 s, within blocks 0.249 s
  2014-2016 codas that begin within 1.6 s of the previous coda with their own label: 11
GATE: pass
```

## Power, before scoring

`python3 -I experiments/coda_end.py "$D" --power 200 --procs 6`

```text
== 200 simulated data sets per world: share with p <= 0.05, by direction
  nothing matters: end edge, more starts while running 0.04, fewer 0.01, mean z +0.06; release edge, more 0.01, fewer 0.03, mean z -0.10
  locked to the start, HR 1.9 then 0.73: end edge, more starts while running 0.03, fewer 0.03, mean z +0.02; release edge, more 0.01, fewer 0.01, mean z -0.05
  locked to the end, HR 1.9 then 0.73: end edge, more starts while running 0.96, fewer 0.00, mean z +4.01; release edge, more 0.00, fewer 0.16, mean z -1.39
  the same, the end noticed 0.3 s late: end edge, more starts while running 0.93, fewer 0.00, mean z +3.69; release edge, more 0.00, fewer 0.31, mean z -1.76
  joining locked to the end, no holding back: end edge, more starts while running 0.73, fewer 0.00, mean z +2.83; release edge, more 0.03, fewer 0.05, mean z -0.25
  joining locked to the start, holding back 0.73 to the end: end edge, more starts while running 0.14, fewer 0.00, mean z +1.46; release edge, more 0.01, fewer 0.19, mean z -1.39
  long codas come in busy bouts: end edge, more starts while running 0.03, fewer 0.04, mean z -0.16; release edge, more 0.03, fewer 0.03, mean z +0.04
  25% of cue codas are the listener's own: end edge, more starts while running 0.04, fewer 0.01, mean z +0.09; release edge, more 0.00, fewer 0.40, mean z -2.15
  40% of overlapping starts missed: end edge, more starts while running 0.00, fewer 0.56, mean z -2.46; release edge, more 0.01, fewer 0.03, mean z +0.15
```

## Scored run

`python3 -I experiments/coda_end.py "$D"`, from 02:55:54 to 02:58:28 UTC (local clock). It first prints the gate again, with the same output as above.

```text
== Primary: three cohorts pooled, all labelled cue codas
  pooled, end edge: z +0.9225 at 0.15 s to notice the end, p 0.6684; excess +4.2751 starts; z by delay +0.2530, +0.9225, +0.4724
      HR by delay (date jackknife): 0.930097 (0.704148 to 1.228551), 1.206350 (0.771463 to 1.886392), 1.111920 (0.669111 to 1.847775)
  pooled, release edge: z -2.2920 at 0.15 s to notice the end, p 0.0574; excess -10.2750 starts; z by delay -1.0243, -2.2920, +0.3600
      HR by delay (date jackknife): 0.949526 (0.439146 to 2.053075), 0.811666 (0.429787 to 1.532856), 1.121571 (0.614918 to 2.045672)
  wearer listens, end edge: z +1.4228 at 0.15 s to notice the end, p 0.3274; excess +5.6908 starts; z by delay +0.6632, +1.4228, +0.6262
  wearer listens, release edge: z -2.2787 at 0.15 s to notice the end, p 0.0628; excess -7.6367 starts; z by delay -1.6875, -2.2787, -0.6250
  others listen, end edge: z -0.4832 at 0 s to notice the end, p 0.9386; excess -1.3276 starts; z by delay -0.4832, -0.3695, +0.1144
  others listen, release edge: z +1.2447 at 0.3 s to notice the end, p 0.4810; excess +3.6370 starts; z by delay +0.1748, -1.0850, +1.2447
  without 2015-03-02, end edge: z -1.1939 at 0 s to notice the end, p 0.4702; excess -4.8308 starts; z by delay -1.1939, -0.6810, -0.7166
  without 2015-03-02, release edge: z +1.2285 at 0.3 s to notice the end, p 0.4576; excess +4.4444 starts; z by delay -1.0111, -0.8664, +1.2285
  worst case for merged labels: end edge z -1.4511 if all 11 repeated labels hid a start
READING: the coda's start is enough
== Reported, never in the reading
  S19A wearer, end edge: z +1.9660 at 0.15 s to notice the end, p 0.1218; excess +6.4607 starts; z by delay +0.2680, +1.9660, +1.0861
      HR by delay (date jackknife): 1.057885 (0.459649 to 2.434732), 2.012945 (1.007638 to 4.021234), 1.602338 (0.608206 to 4.221409)
  S19A wearer, release edge: z -1.4753 at 0.15 s to notice the end, p 0.3216; excess -4.3746 starts; z by delay -1.1840, -1.4753, -0.5813
      HR by delay (date jackknife): 1.206374 (0.547009 to 2.660535), 0.911278 (0.330632 to 2.511636), 1.057836 (0.429871 to 2.603142)
  S04 wearer, end edge: z +1.0196 at 0 s to notice the end, p 0.5552; excess +2.4706 starts; z by delay +1.0196, -0.2442, -0.2335
      HR by delay (date jackknife): 1.127932 (0.676232 to 1.881352), 0.824503 (0.087966 to 7.728062), 0.754798 (0.074811 to 7.615441)
  S04 wearer, release edge: z -1.9391 at 0.15 s to notice the end, p 0.1240; excess -3.0870 starts; z by delay -1.1947, -1.9391, -0.2216
      HR by delay (date jackknife): 0.591903 (0.265696 to 1.318607), 0.603182 (0.573445 to 0.634461), 1.046550 (0.326782 to 3.351674)
  S19A others, end edge: z -0.4832 at 0 s to notice the end, p 0.9386; excess -1.3276 starts; z by delay -0.4832, -0.3695, +0.1144
      HR by delay (date jackknife): 0.703856 (0.375086 to 1.320801), 0.812536 (0.539418 to 1.223939), 1.082625 (0.386664 to 3.031259)
  S19A others, release edge: z +1.2447 at 0.3 s to notice the end, p 0.4810; excess +3.6370 starts; z by delay +0.1748, -1.0850, +1.2447
      HR by delay (date jackknife): 0.845995 (0.247854 to 2.887623), 0.753244 (0.325476 to 1.743220), 1.189571 (0.465173 to 3.042050)
  clear pulse intervals (1903 starts), end edge: z +1.0613 at 0.15 s to notice the end, p 0.5786; excess +3.6029 starts; z by delay -0.7096, +1.0613, -0.5313
      HR by delay (date jackknife): 0.839834 (0.427458 to 1.650036), 1.267712 (0.763732 to 2.104265), 0.908120 (0.646687 to 1.275241)
  clear pulse intervals (1903 starts), release edge: z +0.2864 at 0 s to notice the end, p 0.9866; excess +0.8908 starts; z by delay +0.2864, -0.2838, -0.0678
      HR by delay (date jackknife): 1.130164 (0.608263 to 2.099866), 0.990324 (0.597808 to 1.640561), 1.075213 (0.751706 to 1.537947)
  blocks of about 20 codas, end edge: z +1.1686 at 0.15 s to notice the end, p 0.4896; excess +6.3774 starts; z by delay +0.3901, +1.1686, +0.9478
  blocks of about 20 codas, release edge: z -1.1846 at 0.15 s to notice the end, p 0.4858; excess -6.3705 starts; z by delay -0.3023, -1.1846, +0.7735
  shuffled only between codas of equal click count, end edge: z +1.1953 at 0.15 s to notice the end, p 0.4882; excess +4.3702 starts; z by delay +0.1531, +1.1953, +0.6574
  shuffled only between codas of equal click count, release edge: z -1.9293 at 0.15 s to notice the end, p 0.1478; excess -6.4661 starts; z by delay +0.0374, -1.9293, +0.4248
```

## Independent recount

`python3 -I experiments/coda_end_check.py "$D"`. Written from the plan by a separate agent (OpenAI GPT-6.2) that did not read the scorer, its outputs or the parents' scripts.

```text
S19A wearer: silences=1002 starts=959 risk_rows=100565 cue_codas=2302 blocks=230 duration_sd=0.390233 within_block_sd=0.242821
S04 wearer: silences=244 starts=234 risk_rows=12406 cue_codas=241 blocks=25 duration_sd=0.427725 within_block_sd=0.299121
S19A others: silences=1774 starts=1617 risk_rows=103716 cue_codas=1139 blocks=115 duration_sd=0.381292 within_block_sd=0.249898
busiest_date=2015-03-02 starts=1169 shuffles=4999 seed=1085
pooled
  end delay=0.00 O=568 E=570.899526 excess=-2.899526 z=+0.215645
  end delay=0.15 O=617 E=611.812905 excess=+5.187095 z=+0.865429
  end delay=0.30 O=644 E=641.839135 excess=+2.160865 z=+0.423380
  end chosen=0.15 p=0.7010
  release delay=0.00 O=182 E=183.688577 excess=-1.688577 z=-1.059527
  release delay=0.15 O=208 E=217.626492 excess=-9.626492 z=-2.340717
  release delay=0.30 O=262 E=254.462899 excess=+7.537101 z=+0.343447
  release chosen=0.15 p=0.0548
wearer listens
  end delay=0.00 O=299 E=297.215228 excess=+1.784772 z=+0.609179
  end delay=0.15 O=327 E=319.161701 excess=+7.838299 z=+1.395316
  end delay=0.30 O=340 E=337.316260 excess=+2.683740 z=+0.590598
  end chosen=0.15 p=0.3404
  release delay=0.00 O=83 E=82.748615 excess=+0.251385 z=-1.706340
  release delay=0.15 O=96 E=101.059595 excess=-5.059595 z=-2.271723
  release delay=0.30 O=121 E=119.578770 excess=+1.421230 z=-0.635761
  release chosen=0.15 p=0.0576
others listen
  end delay=0.00 O=269 E=273.656720 excess=-4.656720 z=-0.473251
  end delay=0.15 O=290 E=292.160172 excess=-2.160172 z=-0.395344
  end delay=0.30 O=304 E=303.424733 excess=+0.575267 z=+0.110885
  end chosen=0.00 p=0.9378
  release delay=0.00 O=99 E=101.556371 excess=-2.556371 z=+0.171572
  release delay=0.15 O=112 E=117.683966 excess=-5.683966 z=-1.112583
  release delay=0.30 O=141 E=135.884459 excess=+5.115541 z=+1.211926
  release chosen=0.30 p=0.5040
without 2015-03-02
  end delay=0.00 O=329 E=331.965031 excess=-2.965031 z=-1.227966
  end delay=0.15 O=356 E=355.364658 excess=+0.635342 z=-0.703634
  end delay=0.30 O=370 E=370.813191 excess=-0.813191 z=-0.734349
  end chosen=0.00 p=0.4468
  release delay=0.00 O=70 E=77.370248 excess=-7.370248 z=-1.032160
  release delay=0.15 O=83 E=94.347131 excess=-11.347131 z=-0.868662
  release delay=0.30 O=108 E=112.908006 excess=-4.908006 z=+1.248176
  release chosen=0.30 p=0.4464
S19A wearer alone
  end delay=0.00 O=249 E=248.152453 excess=+0.847547 z=+0.184933
  end delay=0.15 O=274 E=265.327666 excess=+8.672334 z=+1.873576
  end delay=0.30 O=283 E=278.791780 excess=+4.208220 z=+1.004048
  end chosen=0.15 p=0.1456
  release delay=0.00 O=70 E=67.062734 excess=+2.937266 z=-1.202065
  release delay=0.15 O=80 E=81.803797 excess=-1.803797 z=-1.505196
  release delay=0.30 O=100 E=98.291655 excess=+1.708345 z=-0.621572
  release chosen=0.15 p=0.3086
S04 wearer alone
  end delay=0.00 O=50 E=49.080274 excess=+0.919726 z=+1.085620
  end delay=0.15 O=53 E=54.090196 excess=-1.090196 z=-0.172203
  end delay=0.30 O=57 E=58.245618 excess=-1.245618 z=-0.164268
  end chosen=0.00 p=0.5292
  release delay=0.00 O=13 E=15.000906 excess=-2.000906 z=-1.145885
  release delay=0.15 O=16 E=18.252482 excess=-2.252482 z=-1.851770
  release delay=0.30 O=21 E=20.644512 excess=+0.355488 z=-0.160485
  release chosen=0.15 p=0.1486
Pooled HRs; jackknife dates=16
  end delay=0.00 HR=0.925706 CI=[0.696317, 1.230663]
    2014–2016 deletions only: CI=[0.719994, 1.190194]
  end delay=0.15 HR=1.198645 CI=[0.759833, 1.890878]
    2014–2016 deletions only: CI=[0.895257, 1.604848]
  end delay=0.30 HR=1.105642 CI=[0.657327, 1.859720]
    2014–2016 deletions only: CI=[0.764429, 1.599160]
  release delay=0.00 HR=0.953335 CI=[0.446033, 2.037623]
    2014–2016 deletions only: CI=[0.456379, 1.991432]
  release delay=0.15 HR=0.814138 CI=[0.434230, 1.526430]
    2014–2016 deletions only: CI=[0.438892, 1.510214]
  release delay=0.30 HR=1.126977 CI=[0.623486, 2.037058]
    2014–2016 deletions only: CI=[0.626949, 2.025806]
same_label_1.6s=11 charged_end_z=-1.448793 delay=0.15
Reading: the coda’s start is enough
Reported only: clear IPIs, S19A
pooled
  end delay=0.00 O=284 E=287.272252 excess=-3.272252 z=-0.733110
  end delay=0.15 O=312 E=308.592888 excess=+3.407112 z=+0.986493
  end delay=0.30 O=324 E=325.297974 excess=-1.297974 z=-0.565863
  end chosen=0.15 p=0.6380
  release delay=0.00 O=132 E=129.580867 excess=+2.419133 z=+0.268913
  release delay=0.15 O=147 E=147.207096 excess=-0.207096 z=-0.317265
  release delay=0.30 O=170 E=167.477117 excess=+2.522883 z=-0.103996
  release chosen=0.15 p=0.9784
Reported only: neighbouring blocks joined
pooled
  end delay=0.00 O=568 E=573.512155 excess=-5.512155 z=+0.081246
  end delay=0.15 O=617 E=613.587112 excess=+3.412888 z=+0.428839
  end delay=0.30 O=644 E=643.034583 excess=+0.965417 z=-0.298492
  end chosen=0.15 p=0.9442
  release delay=0.00 O=182 E=182.530766 excess=-0.530766 z=+0.019318
  release delay=0.15 O=208 E=216.103396 excess=-8.103396 z=-1.019196
  release delay=0.30 O=262 E=252.605741 excess=+9.394259 z=+1.569699
  release chosen=0.30 p=0.2752
Reported only: shuffles by block and click count
pooled
  end delay=0.00 O=568 E=570.899526 excess=-2.899526 z=+0.054131
  end delay=0.15 O=617 E=611.812905 excess=+5.187095 z=+1.138613
  end delay=0.30 O=644 E=641.839135 excess=+2.160865 z=+0.634762
  end chosen=0.15 p=0.5330
  release delay=0.00 O=182 E=183.688577 excess=-1.688577 z=+0.012740
  release delay=0.15 O=208 E=217.626492 excess=-9.626492 z=-1.907568
  release delay=0.30 O=262 E=254.462899 excess=+7.537101 z=+0.433432
  release chosen=0.15 p=0.1566
```

**Why its expected counts differ by up to 0.03%.** The agent compared column totals after both runs were complete and traced two causes:
- It compares lag-bin edges and history windows exactly. The scorer uses floating point, so one lag of exactly 0.2 s and a few codas on a window's edge fall on the other side.
- It leaves a lag of exactly zero out of the four block terms, as the plan's notation "(0, 6]" says. The scorer includes it.

With both changed, all 63 column totals and the pooled expected counts agree to six decimals. The committed scripts are unchanged.

## Post hoc: how often would each simulated world look this flat?

`python3 -I experiments/coda_end_posthoc.py "$D" --sims 400 --procs 6`. Written after scoring.

```text
observed end edge z +0.9225; share of 400 simulated data sets with a z that small or smaller
  locked to the start, HR 1.9 then 0.73: 0.6575; 5th percentile of z -1.89, median +0.49
  locked to the end, HR 1.9 then 0.73: 0.0000; 5th percentile of z +2.42, median +3.94
  the same, the end noticed 0.3 s late: 0.0000; 5th percentile of z +2.17, median +3.57
  joining locked to the end, no holding back: 0.0175; 5th percentile of z +1.39, median +2.82
  joining locked to the start, holding back 0.73 to the end: 0.2600; 5th percentile of z -1.19, median +1.52
```

## Post hoc, after review: the excess as it really is

`python3 -I experiments/coda_end_posthoc.py "$D" --profile --procs 10`. Added after [@DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/1085#pullrequestreview-6453544010), which showed that the excess comes early. Each data set keeps the real silences, codas and moments. Every start is given to one of the silences compared with it, with odds from a model fitted to the real data, separately for wearers and for other whales as listeners.

```text
  wearer listens, 0-0.6 s after a cue coda began: 210 starts against 109.9 expected while it ran, 9 starts against 5.2 expected after it had ended
  wearer listens, 0.6-1 s after a cue coda began: 71 starts against 40.5 expected while it ran, 21 starts against 11.4 expected after it had ended
  others listen, 0-0.6 s after a cue coda began: 209 starts against 126.8 expected while it ran, 15 starts against 5.6 expected after it had ended
  others listen, 0.6-1 s after a cue coda began: 44 starts against 37.7 expected while it ran, 7 starts against 7.5 expected after it had ended
  both, 0-1 s after a cue coda began: 534 starts against 315.0 expected while it ran, 52 starts against 29.7 expected after it had ended
observed end edge z +0.9225; share of 400 redrawn data sets per world with more starts
while the coda runs at p <= 0.05, and share with a z as small as observed or smaller
  1.9 while it runs: 0.7025 and 0.0175; median z +2.85
  1.9 while it runs, then 0.73 for 2 s: 0.9500 and 0.0000; median z +3.85
  every lag as observed, running or not: 0.0175 and 0.7250; median z -0.55
  the excess of the first second as observed, but only while it runs: 0.2875 and 0.1600; median z +1.83
  the same, and the shortage as observed for 2 s after its end: 0.4725 and 0.0675; median z +2.29
```

## Post hoc: what a listener could hear

`python3 -I experiments/coda_end_posthoc.py "$D" --silence`. Added after @abarsegov's comments on the pull request. The state is "the latest cue coda does not sound over yet", by three rules a listener could use. Whole click patterns are shuffled within the scorer's blocks, 1,999 times.

```text
  pooled, not over until 0.3 s of silence: z -0.5723, p 0.5590
  pooled, not over until 0.45 s of silence: z -0.1287, p 0.8940
  pooled, not over until 0.3 s of silence after three clicks: z +0.0865, p 0.9365
  wearer listens, not over until 0.3 s of silence: z -0.2020, p 0.8350
  wearer listens, not over until 0.45 s of silence: z -0.2997, p 0.7495
  wearer listens, not over until 0.3 s of silence after three clicks: z +0.3083, p 0.7525
  others listen, not over until 0.3 s of silence: z -0.6533, p 0.5240
  others listen, not over until 0.45 s of silence: z +0.4686, p 0.6390
  others listen, not over until 0.3 s of silence after three clicks: z -0.1166, p 0.9150
```

## Push times (fork activity log)

```text
2026-12-22T02:21:22Z branch_creation 74aa08c3
2026-12-22T02:55:13Z push 07deb528
2026-12-22T02:55:49Z push 3cbd802f
```

The plan is `07deb528`; the code, gate and power table are `3cbd802f`.

## Corrected, 23 December 2026

[#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986). The column "listener's own codas begun in the last 60 s" now stops just before the moment compared: `recent(own, t, HISTORY, JUST)` in the scorer, `count(own, t - 1)` in the recount. Nothing else changed. The gate prints the same as before. The plan's power table is not affected: in six simulated data sets, two worlds with three seeds each, no row of the column changed, because simulated starts do not fall on real ones.

The start itself had been counted in 2,443 of 2,810 real starts by the scorer (rounding hid the other 367) and in all 2,810 by the recount. For the 213,877 silences compared with them it was never counted. The column's coefficient goes from +0.54 to −0.08.

### Scored run

`python3 -I experiments/coda_end.py "$D"`

```text
== Primary: three cohorts pooled, all labelled cue codas
  pooled, end edge: z +1.1224 at 0.15 s to notice the end, p 0.5384; excess +5.1525 starts; z by delay +0.4413, +1.1224, +0.6213
      HR by delay (date jackknife): 0.960646 (0.759402 to 1.215220), 1.243392 (0.825008 to 1.873949), 1.143837 (0.722166 to 1.811721)
  pooled, release edge: z -2.1999 at 0.15 s to notice the end, p 0.0726; excess -9.7140 starts; z by delay -0.9513, -2.1999, +0.3484
      HR by delay (date jackknife): 0.914623 (0.393767 to 2.124441), 0.790409 (0.397574 to 1.571397), 1.084285 (0.564919 to 2.081136)
  wearer listens, end edge: z +1.3905 at 0.15 s to notice the end, p 0.3488; excess +5.4536 starts; z by delay +0.6975, +1.3905, +0.5856
  wearer listens, release edge: z -2.2514 at 0.15 s to notice the end, p 0.0666; excess -7.3802 starts; z by delay -1.7186, -2.2514, -0.6431
  others listen, end edge: z -0.3169 at 0 s to notice the end, p 0.9826; excess -0.8689 starts; z by delay -0.3169, -0.0852, +0.2746
  others listen, release edge: z +1.1521 at 0.3 s to notice the end, p 0.5462; excess +3.3748 starts; z by delay +0.2558, -1.0186, +1.1521
  without 2015-03-02, end edge: z -1.0270 at 0 s to notice the end, p 0.5964; excess -4.0185 starts; z by delay -1.0270, -0.4551, -0.5485
  without 2015-03-02, release edge: z +1.1144 at 0.3 s to notice the end, p 0.5426; excess +3.9964 starts; z by delay -1.0661, -0.8741, +1.1144
  worst case for merged labels: end edge z -1.2737 if all 11 repeated labels hid a start
READING: the coda's start is enough
== Reported, never in the reading
  S19A wearer, end edge: z +2.1416 at 0.15 s to notice the end, p 0.0796; excess +6.9372 starts; z by delay +0.4990, +2.1416, +1.2448
      HR by delay (date jackknife): 1.127407 (0.546007 to 2.327893), 2.036548 (1.148254 to 3.612030), 1.629948 (0.621863 to 4.272215)
  S19A wearer, release edge: z -1.3206 at 0.15 s to notice the end, p 0.4122; excess -3.8307 starts; z by delay -1.1073, -1.3206, -0.4766
      HR by delay (date jackknife): 1.118908 (0.507505 to 2.466881), 0.873792 (0.320251 to 2.384108), 1.021173 (0.406934 to 2.562565)
  S04 wearer, end edge: z +0.6752 at 0 s to notice the end, p 0.7996; excess +1.6261 starts; z by delay +0.6752, -0.6184, -0.5806
      HR by delay (date jackknife): 1.061330 (0.966528 to 1.165429), 0.762850 (0.151684 to 3.836539), 0.674483 (0.106137 to 4.286209)
  S04 wearer, release edge: z -2.2257 at 0.15 s to notice the end, p 0.0630; excess -3.4867 starts; z by delay -1.4098, -2.2257, -0.5680
      HR by delay (date jackknife): 0.522783 (0.440273 to 0.620757), 0.542676 (0.257962 to 1.141631), 0.914635 (0.209893 to 3.985636)
  S19A others, end edge: z -0.3169 at 0 s to notice the end, p 0.9826; excess -0.8689 starts; z by delay -0.3169, -0.0852, +0.2746
      HR by delay (date jackknife): 0.713637 (0.400535 to 1.271494), 0.860278 (0.546114 to 1.355173), 1.118504 (0.463338 to 2.700083)
  S19A others, release edge: z +1.1521 at 0.3 s to notice the end, p 0.5462; excess +3.3748 starts; z by delay +0.2558, -1.0186, +1.1521
      HR by delay (date jackknife): 0.838571 (0.238587 to 2.947358), 0.746232 (0.315421 to 1.765457), 1.155362 (0.475095 to 2.809674)
  clear pulse intervals (1903 starts), end edge: z +1.3432 at 0.15 s to notice the end, p 0.3940; excess +4.4805 starts; z by delay -0.4946, +1.3432, -0.2308
      HR by delay (date jackknife): 0.856587 (0.467453 to 1.569657), 1.301969 (0.773349 to 2.191926), 0.960012 (0.673468 to 1.368474)
  clear pulse intervals (1903 starts), release edge: z +0.5592 at 0 s to notice the end, p 0.9104; excess +1.7348 starts; z by delay +0.5592, -0.0210, +0.0540
      HR by delay (date jackknife): 1.122579 (0.632271 to 1.993108), 0.984138 (0.605415 to 1.599775), 1.058412 (0.744156 to 1.505377)
  blocks of about 20 codas, end edge: z +1.3744 at 0.15 s to notice the end, p 0.3646; excess +7.4989 starts; z by delay +0.6297, +1.3744, +1.1180
  blocks of about 20 codas, release edge: z -1.1343 at 0.15 s to notice the end, p 0.5338; excess -6.0614 starts; z by delay -0.3110, -1.1343, +0.7400
  shuffled only between codas of equal click count, end edge: z +1.3278 at 0.15 s to notice the end, p 0.4056; excess +4.8029 starts; z by delay +0.1651, +1.3278, +0.7028
  shuffled only between codas of equal click count, release edge: z -1.7996 at 0.15 s to notice the end, p 0.1920; excess -5.9717 starts; z by delay +0.1187, -1.7996, +0.4347
```

### Independent recount

`python3 -I experiments/coda_end_check.py "$D"`

```text
S19A wearer: silences=1002 starts=959 risk_rows=100565 cue_codas=2302 blocks=230 duration_sd=0.390233 within_block_sd=0.242821
S04 wearer: silences=244 starts=234 risk_rows=12406 cue_codas=241 blocks=25 duration_sd=0.427725 within_block_sd=0.299121
S19A others: silences=1774 starts=1617 risk_rows=103716 cue_codas=1139 blocks=115 duration_sd=0.381292 within_block_sd=0.249898
busiest_date=2015-03-02 starts=1169 shuffles=4999 seed=1085
pooled
  end delay=0.00 O=568 E=569.585596 excess=-1.585596 z=+0.423243
  end delay=0.15 O=617 E=610.622532 excess=+6.377468 z=+1.102938
  end delay=0.30 O=644 E=641.040920 excess=+2.959080 z=+0.594143
  end chosen=0.15 p=0.5372
  release delay=0.00 O=182 E=185.222608 excess=-3.222608 z=-0.962644
  release delay=0.15 O=208 E=219.141358 excess=-11.141358 z=-2.212161
  release delay=0.30 O=262 E=256.844134 excess=+5.155866 z=+0.340485
  release chosen=0.15 p=0.0744
wearer listens
  end delay=0.00 O=299 E=296.191282 excess=+2.808718 z=+0.661810
  end delay=0.15 O=327 E=318.981315 excess=+8.018685 z=+1.391724
  end delay=0.30 O=340 E=337.241099 excess=+2.758901 z=+0.561081
  end chosen=0.15 p=0.3486
  release delay=0.00 O=83 E=84.705858 excess=-1.705858 z=-1.742425
  release delay=0.15 O=96 E=102.780074 excess=-6.780074 z=-2.235977
  release delay=0.30 O=121 E=121.506293 excess=-0.506293 z=-0.652758
  release chosen=0.15 p=0.0670
others listen
  end delay=0.00 O=269 E=273.736449 excess=-4.736449 z=-0.304998
  end delay=0.15 O=290 E=291.523480 excess=-1.523480 z=-0.071273
  end delay=0.30 O=304 E=303.089025 excess=+0.910975 z=+0.280478
  end chosen=0.00 p=0.9832
  release delay=0.00 O=99 E=101.764558 excess=-2.764558 z=+0.280376
  release delay=0.15 O=112 E=117.960676 excess=-5.960676 z=-1.025837
  release delay=0.30 O=141 E=136.787206 excess=+4.212794 z=+1.121707
  release chosen=0.30 p=0.5636
without 2015-03-02
  end delay=0.00 O=329 E=330.888129 excess=-1.888129 z=-1.063169
  end delay=0.15 O=356 E=354.189928 excess=+1.810072 z=-0.447739
  end delay=0.30 O=370 E=370.061723 excess=-0.061723 z=-0.552943
  end chosen=0.00 p=0.5674
  release delay=0.00 O=70 E=79.204703 excess=-9.204703 z=-1.093964
  release delay=0.15 O=83 E=96.123385 excess=-13.123385 z=-0.870030
  release delay=0.30 O=108 E=115.193067 excess=-7.193067 z=+1.131104
  release chosen=0.30 p=0.5186
S19A wearer alone
  end delay=0.00 O=249 E=246.821408 excess=+2.178592 z=+0.456243
  end delay=0.15 O=274 E=264.683139 excess=+9.316861 z=+2.116303
  end delay=0.30 O=283 E=278.275270 excess=+4.724730 z=+1.215376
  end chosen=0.15 p=0.0822
  release delay=0.00 O=70 E=68.293454 excess=+1.706546 z=-1.108334
  release delay=0.15 O=80 E=82.795741 excess=-2.795741 z=-1.321649
  release delay=0.30 O=100 E=99.407066 excess=+0.592934 z=-0.491470
  release chosen=0.15 p=0.4122
S04 wearer alone
  end delay=0.00 O=50 E=49.556839 excess=+0.443161 z=+0.683983
  end delay=0.15 O=53 E=54.709351 excess=-1.709351 z=-0.619604
  end delay=0.30 O=57 E=58.884750 excess=-1.884750 z=-0.575580
  end chosen=0.00 p=0.8162
  release delay=0.00 O=13 E=15.652753 excess=-2.652753 z=-1.412238
  release delay=0.15 O=16 E=18.920380 excess=-2.920380 z=-2.205777
  release delay=0.30 O=21 E=21.475931 excess=-0.475931 z=-0.552826
  release chosen=0.15 p=0.0730
Pooled HRs; jackknife dates=16
  end delay=0.00 HR=0.960127 CI=[0.759593, 1.213602]
    2014–2016 deletions only: CI=[0.775321, 1.188983]
  end delay=0.15 HR=1.243312 CI=[0.825575, 1.872420]
    2014–2016 deletions only: CI=[0.981094, 1.575612]
  end delay=0.30 HR=1.143736 CI=[0.721880, 1.812117]
    2014–2016 deletions only: CI=[0.848278, 1.542102]
  release delay=0.00 HR=0.914515 CI=[0.394117, 2.122052]
    2014–2016 deletions only: CI=[0.403242, 2.074032]
  release delay=0.15 HR=0.790380 CI=[0.397842, 1.570225]
    2014–2016 deletions only: CI=[0.402449, 1.552247]
  release delay=0.30 HR=1.084339 CI=[0.565323, 2.079856]
    2014–2016 deletions only: CI=[0.569343, 2.065172]
same_label_1.6s=11 charged_end_z=-1.257353 delay=0.15
Reading: the coda’s start is enough
Reported only: clear IPIs, S19A
pooled
  end delay=0.00 O=284 E=286.935938 excess=-2.935938 z=-0.480656
  end delay=0.15 O=312 E=307.964018 excess=+4.035982 z=+1.311725
  end delay=0.30 O=324 E=324.480439 excess=-0.480439 z=-0.222740
  end chosen=0.15 p=0.4064
  release delay=0.00 O=132 E=129.659185 excess=+2.340815 z=+0.584498
  release delay=0.15 O=147 E=147.399954 excess=-0.399954 z=-0.017882
  release delay=0.30 O=170 E=168.058141 excess=+1.941859 z=+0.037701
  release chosen=0.00 p=0.8936
Reported only: neighbouring blocks joined
pooled
  end delay=0.00 O=568 E=571.661776 excess=-3.661776 z=+0.322398
  end delay=0.15 O=617 E=611.930214 excess=+5.069786 z=+0.660116
  end delay=0.30 O=644 E=641.954696 excess=+2.045304 z=-0.073314
  end chosen=0.15 p=0.8380
  release delay=0.00 O=182 E=183.677182 excess=-1.677182 z=+0.106141
  release delay=0.15 O=208 E=217.148804 excess=-9.148804 z=-0.912611
  release delay=0.30 O=262 E=254.476100 excess=+7.523900 z=+1.533315
  release chosen=0.30 p=0.2972
Reported only: shuffles by block and click count
pooled
  end delay=0.00 O=568 E=569.585596 excess=-1.585596 z=+0.048015
  end delay=0.15 O=617 E=610.622532 excess=+6.377468 z=+1.305819
  end delay=0.30 O=644 E=641.040920 excess=+2.959080 z=+0.694357
  end chosen=0.15 p=0.4192
  release delay=0.00 O=182 E=185.222608 excess=-3.222608 z=+0.105974
  release delay=0.15 O=208 E=219.141358 excess=-11.141358 z=-1.748492
  release delay=0.30 O=262 E=256.844134 excess=+5.155866 z=+0.454452
  release chosen=0.15 p=0.2136
```

The largest relative difference between the two programs over the six pooled expected counts is 0.0036%. Before the correction it was 0.1133%.

### How often would each simulated world look this flat?

The seeds are those of the first run, so these are the same simulated data sets. Only the observed z they are compared with moved, from +0.9225 to +1.1224. They were run in slices of 100 seeds without a worker pool; with +0.9225 they give the first table again.

```text
observed end edge z +1.1224; share of 400 simulated data sets with a z that small or smaller
  locked to the start, HR 1.9 then 0.73: 0.7250; 5th percentile of z -1.89, median +0.49
  locked to the end, HR 1.9 then 0.73: 0.0000; 5th percentile of z +2.42, median +3.94
  the same, the end noticed 0.3 s late: 0.0000; 5th percentile of z +2.17, median +3.57
  joining locked to the end, no holding back: 0.0250; 5th percentile of z +1.39, median +2.82
  joining locked to the start, holding back 0.73 to the end: 0.3200; 5th percentile of z -1.19, median +1.52
```

### The excess as it really is

Expected starts printed by `python3 -I experiments/coda_end_posthoc.py "$D" --profile`. The worlds are fitted again with the corrected column, 400 data sets each with the same seeds, in slices as above. The last row of the first table, rerun this way with the old scorer, comes out the same.

```text
  wearer listens, 0-0.6 s after a cue coda began: 210 starts against 109.4 expected while it ran, 9 starts against 5.7 expected after it had ended
  wearer listens, 0.6-1 s after a cue coda began: 71 starts against 39.7 expected while it ran, 21 starts against 12.2 expected after it had ended
  others listen, 0-0.6 s after a cue coda began: 209 starts against 130.2 expected while it ran, 15 starts against 5.5 expected after it had ended
  others listen, 0.6-1 s after a cue coda began: 44 starts against 38.7 expected while it ran, 7 starts against 8.1 expected after it had ended
  both, 0-1 s after a cue coda began: 534 starts against 318.0 expected while it ran, 52 starts against 31.4 expected after it had ended
observed end edge z +1.1224; share of 400 redrawn data sets per world with more starts
while the coda runs at p <= 0.05, and share with a z as small as observed or smaller
  1.9 while it runs: 0.7550 and 0.0200; median z +2.95
  1.9 while it runs, then 0.73 for 2 s: 0.9625 and 0.0000; median z +4.00
  every lag as observed, running or not: 0.0050 and 0.7850; median z -0.40
  the excess of the first second as observed, but only while it runs: 0.3425 and 0.1725; median z +1.99
  the same, and the shortage as observed for 2 s after its end: 0.5750 and 0.0575; median z +2.51
```

### What a listener could hear

`python3 -I experiments/coda_end_posthoc.py "$D" --silence`

```text
  pooled, not over until 0.3 s of silence: z -0.4245, p 0.6810
  pooled, not over until 0.45 s of silence: z +0.0423, p 0.9620
  pooled, not over until 0.3 s of silence after three clicks: z +0.2241, p 0.8215
  wearer listens, not over until 0.3 s of silence: z -0.1539, p 0.8780
  wearer listens, not over until 0.45 s of silence: z -0.4683, p 0.6190
  wearer listens, not over until 0.3 s of silence after three clicks: z +0.2703, p 0.7815
  others listen, not over until 0.3 s of silence: z -0.4915, p 0.6185
  others listen, not over until 0.45 s of silence: z +0.7628, p 0.4465
  others listen, not over until 0.3 s of silence after three clicks: z +0.0412, p 0.9710
```
