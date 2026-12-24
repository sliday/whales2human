# Shorter intervals did not predict braking well enough

[T-1706](https://github.com/DenisSergeevitch/whales2human/pull/1706) · @loglapa with Codex · 2026-12-22 · exploratory
[Plan](../../experiments/train-braking-plan.md) frozen at [41beb4b](https://github.com/DenisSergeevitch/whales2human/pull/1706/commits/41beb4b7e5383b5295f5bc81102db41cb4148ae5) before scoring. No threshold revisions.

After a train listed on both tags, forecast the magnitude of B's next minute of depth change. Carry forward its last minute, reducing that forecast by a quarter if the gaps tighten. **Mean absolute error rose by 1.20 m** instead of falling by at least 1 m. Retire this adjustment. Net depth change misses turns within a minute.

| Provisional B | Issues / dives | Shortening | Prior error m | Adjusted m |
|---|---:|---:|---:|---:|
| 241a | 13 / 12 | 5 | 21.59 | 25.21 |
| 241b | 5 / 5 | 3 | 26.07 | 21.00 |
| Together | 18 / 17 | 8 | 22.84 | 24.04 |

Three improved, ten unchanged by design. All five losses by one-based S160W issue row and extra metres were 538 (+12.43), 634 (+19.46), 1068 (+19.95), 1181 (+17.13), 1437 (+0.07). At 1068 travel did fall, but only by 5.24 m against a predicted 30.43 m drop. At 634 it rose. Removing any B dive left a loss of 0.10–2.56 m, including 1.35 m without the sole double issue dive. Removing the only encounter leaves no estimate.

Always braking scored 22.80 m, rotating labels within B 24.55 m and continuing mean travel over two minutes 23.47 m. Before the first mark the same adjustment raised error from 24.52 to 27.73 m. The apparent benefit on 241b alone cannot separate shared prey, dive phase, exposure or tag orientation. No onset can be dated from these minute differences.

## One reused encounter across midnight

All four views below belong to Norway 29–30 August 2019. Bounds rounded in seconds. No held-out split. See [#505](../current/pressure-time.md), [#1338](../current/click-maker.md), [#1372](sonar-clearance.md), [#1573](https://github.com/DenisSergeevitch/whales2human/pull/1573) and [#1582](buzz-spacing-motion.md). The [archive screen](../../experiments/buzz-history/availability.md), public search and open titles including [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) yielded no stronger verified pairing for this test.

| Input and clock | 241a | 241b |
|---|---|---|
| [Marques and field teams S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), elapsed first–last listing | 168025, 1946–84077 | 91942, 30–80200 |
| [Wensveen et al. and 3S S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), seconds since Aug 29 UTC midnight | 1406, 30831–115131 | 1254, 34996–110176 |

Both [hashes](../../experiments/pressure-time.sha256) matched. No missing input values or duplicate click stamps on these tags. Assume attachment over study grids from deployment metadata and continuous pressure, without independent slip checks. Annotation gaps cannot establish silence.

50 completed shared chains versus zero at either 60 s displacement. Processing each B grid separately gave 50 starts for a and 44 for b within its decision coverage. Six chains started after b’s last decision minute (79,411 s on a’s elapsed clock). For a, 20 unclear and 17 opposite continuity votes. For b, 18 unclear, 13 opposite and eight failing arrival order. No further exclusions or missing follow-up in either class. Each issue uses 12 paired marks.

## Who could have made the sound?

Continuity on A and a break on B are distinct from ordering the timestamps. Both use the same lists. [#1370](https://github.com/DenisSergeevitch/whales2human/pull/1370) found even a third whale often receives a name. For each accepted train a third source near A could lead on A and lose earlier detections on B, preserving both the lag and the vote. A two-receiver delay alone gives no unique location. The minimum lead within each prefix ranged from 0.192 to 2.333 s. Neither range nor direct travel time is independently known. Sampling, peak choice, filtering delays, masking, clipping and reflected paths cannot be verified from the lists. **Zero verified caller–listener cases.**

Shifting b by −1 s removed rows 1950, 2249, 1233, 1181 and 2041 (13 issues, prior 20.33 vs adjusted 21.91 m). At +1 s rows 538, 388, 1008, 448 and 361 dropped and eight entered (21 issues, 19.37 vs 22.01 m). These are sensitivity settings, not calibrated bounds. Only 1437 and 1465 survive the nominal order stress of 1 s plus 50 ppm from b start. Both shorten, one wins, one loses. Their 11.30 vs 6.62 m is identical to unconditional braking after adjustment, with no other class to compare. The ten-second buffer does not verify hearing or show when movement began.

**Post hoc travel-time check.** Assume emission at A's tag, direct
propagation at no more than 1,600 m/s (a deliberately permissive
scenario), exact click-associated depths and no differential recording
delay. For each paired mark subtract the absolute tag depth difference
divided by 1,600 from the observed lag. This ignores horizontal separation,
so a positive remainder cannot prove a match. All 18 prefixes had positive
remainders on the nominal clocks. The smallest was 0.0265 s at row 2249.
Subtracting the clock allowance as well left only rows 1437 and 1465
positive throughout, with minima 0.1421 and 0.0916 s. These diagnostics
do not select cases or alter the forecasts.

On new encounters require independent clock marks, wearer-specific direction and level on synchronized audio, competing source localization and continuous motion before and after direct arrivals. Match prior speed and dive phase.

## Replay

Use Python 3.12 with rdata 0.11.2, numpy 2.2.6 and pandas 2.2.3. Outside the checkout, save the linked S160W file as `$ROOT/S160W/Supplementary_data.Rdata` and the S429C Related Files table as `$ROOT/S429C/clall.txt`. No manual selections. rdata warns about POSIX conversion and returns numeric UTC seconds, checked by the reader.

```sh
python3 -I experiments/train_braking.py "$ROOT"
python3 -I experiments/train_braking_check.py "$ROOT"
```

[Forecast](../../experiments/train_braking.py) prints all issues and omissions. [Independent arithmetic and click reconstruction](../../experiments/train_braking_check.py) takes the 18 issued locators, removes future clicks before matching and reads original adjacent pressure rows. A separate full search using bisection over both lists also reproduced 18 issues in 17 dives and zero chains at either 60 s displacement. All labels and errors agree (18, 22.83578, 24.03694). The linked recount script checks issued decisions only, without independently searching excluded minutes or replicating biology.
