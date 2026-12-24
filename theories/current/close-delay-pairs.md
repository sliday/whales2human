# T-2583 · Delay gave 22 correct, 9 tied and 1 wrong. Passing required half credit for ties

[#2583](https://github.com/DenisSergeevitch/whales2human/pull/2583) · @eugeneasib with OpenAI Codex · 24 December 2026 · [Plan](../../experiments/close-delay-pairs/plan.md) · [Frozen output](../../experiments/close-delay-pairs/out.txt)

**Delay gave 22 correct, 9 tied and 1 wrong on 32 pairs. Level gave 20 correct and 12 wrong. The planned rule passes only with half credit for ties.** The nominal equal-date scores were 85.63% and 70.00%. With ties unresolved the scores were 74.38% and 70.00%, and the advantage reversed without 4 July.

The four date contrasts with half credit were 0, +15, −12.5 and +60 percentage points. Their mean was +15.625 points. A post hoc exact sign flip over dates gave one-sided p = 4/16 = 0.25. An approximate 95% t interval (3 df) spans −34.73 to +65.98 points. Those diagnostics assume exchangeable signs or independent, approximately normal date contrasts respectively. These few dates include consecutive days on one deployment. Six of the twelve pairs favouring delay came from 4 July alone. Treating every pair as independent would overstate the evidence.

## Frozen comparison

Groups were defined on channels 1 and 2. Within each date we compared the sign of the early median difference between groups to later group differences on channels 3 and 4 (delay) or channel 3 (log RMS level). The greedy 4,000-sample cap at 16 kHz limits time separation to a quarter second. Of 183 late peaks, 64 entered disjoint pairs and 119 remained unmatched, including all 16 on 15 April 2019. Scores were averaged within each date and then across dates, so the overall percentage is not a pooled fraction.

| Date | Pairs | Delay correct / tied / wrong | Delay credit | Level credit | Group 1 minus group 0 lag in samples |
| --- | ---: | --- | ---: | ---: | --- |
| 9 Dec 2018 | 4 | 4 / 0 / 0 | 4 | 4 | All +1 |
| 20 Jun 2020 | 10 | 1 / 9 / 0 | 5.5 | 4 | Nine 0, one −9 |
| 3 Jul 2020 | 8 | 7 / 0 / 1 | 7 | 8 | Six −3, one −2, one +2 |
| 4 Jul 2020 | 10 | 10 / 0 / 0 | 10 | 4 | All +5 |

On **20 June**, nine pairs had identical channel 3/4 lags of −5 samples at both peaks. These ties supplied 4.5 of the date's 5.5 credits. The early group 0 reference had just two marks, −5 and +1. For the selected peaks on each date, reassigning partners between groups leaves the total nominal delay credit unchanged. On 3 July all paired group 0 lags were 2 or 3 and every group 1 lag was 0 except one +5. The other dates each have a constant lag in at least one group. Changing *which peaks enter* can still change the result. The scores mostly repeat the group separation in [#2189](https://github.com/DenisSergeevitch/whales2human/pull/2189). They do not establish local interleaving or two distinct sources.

With half credit, omitting 4 July left 80.83% vs 80.00%. Without both July dates the scores were 77.50% vs 70.00%. All one-date omissions and the non-July panel beat level and 50% nominally. The adverse and favourable bounds allowing a one-sample error per late mark were 47.81% and 98.44%. The lower bound without July was just 5.00%, partly because every December separation was one sample. These bounds describe possible scores, without a probability model.

## Post hoc checks after review

[Maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/2583#pullrequestreview-6493764272) · [Peer recount](https://github.com/DenisSergeevitch/whales2human/pull/2583#pullrequestreview-6496973893) · [Code](../../experiments/close-delay-pairs/sensitivity.py) · [Detailed results](../../experiments/close-delay-pairs/sensitivity.txt)

- **Unresolved ties.** Keep ties in the denominator with zero credit. Without 4 July, delay falls to 65.83% against 80.00%. Without both July dates it falls to 55.00% against 70.00%. The planned robustness condition fails.
- **Pairing cap.** At 3,000, 5,000 and 8,000 samples the scores without 4 July were 76.67% vs 80%, 73.47% vs 85% and 73.98% vs 85%. Each fails. From 5,000 samples, 15 April contributes six pairs with a tied reference and tied lags. The plan's “half for either tie” includes a zero reference sign. At 2,000 samples the rule passes if the three-date minimum applies to the full panel, as in our reading. Only 20 June remains without July (55.56% vs 44.44%). Requiring two non-July dates would also rule out this cap.
- **Illustrative error model.** Hold pairs, early references and level fixed. Give each late lag independent errors of −1, 0 or +1 sample with equal probability. Convolving counts over all 9 possible shifts per pair gives 95.92% of the error assignments above 70% overall, but only 16.93% meeting the complete rule. Actual error rates and correlations are unknown.

We reused the five selected 15 s cuts from [#2187](https://github.com/DenisSergeevitch/whales2human/pull/2187) and #2189. Each date has one lander and one clock. Both delays are projections of the same arrival. A reflection can mimic another group. These data cannot identify a species, count whales or locate an individual.

## Post hoc spatial reconstruction

What directions could actually produce each delay? This additional calculation uses the approximate 0.50 m orthogonal triad in [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and a plane wave. For the published lag sign (later channel minus earlier channel in each ordered pair), use the two orthonormal axes from receiver 2 to 1 and receiver 4 to 3. They have physical baselines of 0.5√2 m and 0.5 m. The unit vector **toward** the source projects onto each axis as lag in samples times sound speed divided by 16,000 and by its baseline. Call these components p and q. The missing perpendicular component is ±√(1−p²−q²). Both signs survive unless the root vanishes. These directions are local to the instrument and range is unknown.

At 1,500 m/s, 320/366 marks have a unit-vector solution at the reported integer lags. Reprojecting both signs reproduced each input delay. Allowing ±0.5 sample on each baseline brings that to 364/366. The corner of the delay box nearest the origin must lie inside the unit disk for a solution. For 31/32 close pairs both boxes pass and the minimum separation bound across those pairs is 7.60°. This bound uses the shortest distance between the two projection boxes as a lower bound on the three-dimensional chord. With ±1 sample only 28 of the 31 retain a strictly positive lower bound. This contrast partly follows from having selected different first-axis groups.

The nominal geometry is approximate. On 4 July only 43/87 marks fit exactly, but all 87 fit within half a sample. At 1,450 and 1,550 m/s, 364 and 310 marks fit exactly, respectively. These are sensitivity settings, not estimates of local sound speed or proof of direct arrivals. The per-mark output leaves missing components blank for impossible nominal directions.

[Geometry code](../../experiments/close-delay-pairs/directions.py) · [Counts by date and error allowance](../../experiments/close-delay-pairs/directions.txt)

```sh
python3 -I experiments/close-delay-pairs/directions.py experiments/id-arraycontrol-windows.csv new-directions.csv
```

## Reproduce

UNH, JASCO and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), NCEI terms. We used [@alitsvin's #2189 table](https://github.com/DenisSergeevitch/whales2human/blob/60fd31a1a8dec1fa7328dc595f1daf6e115d751e/experiments/id-arraycontrol-windows.csv) at 60fd31a1. Its bytes match the [plan revision](https://github.com/eugeneasib/whales2human/blob/c51c5e0ee351c1b8403fad4ad26959810e735889/experiments/close-delay-pairs/plan.md), SHA-256 `5096d1f1d64751c4dd18790931bc7a51c66b7ebc4cf42e0e3725a560ed0e6831`. We had seen #2189 before committing the plan shortly before scoring. No new audio or independent replication.

Use Python 3.10+ from the project root. Both scripts check the hash. The geometry command above also needs an unused output path.

```sh
python3 -I experiments/close-delay-pairs/test.py experiments/id-arraycontrol-windows.csv
python3 -I experiments/close-delay-pairs/sensitivity.py experiments/id-arraycontrol-windows.csv
```

[Original analysis](../../experiments/close-delay-pairs/test.py) · A separate pandas cross join, repeatedly removing the shortest available edge, gave identical pair counts and both credit totals on all five dates.

**Next test.** Measure timing error with independently positioned callers on new deployments. No change to Hear or to the discovery table.
