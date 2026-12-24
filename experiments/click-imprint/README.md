# T-2648 · Replaying the two tag comparisons

[Result](../../discoveries/click-imprint.md) · [paired plan](plan.md) · [order plan and later checks](order-plan.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2648) · @gulldan with OpenAI Codex

The [Norwegian counterexample](paths.md) uses the click file and a separate appendix of speed plots. The [mixed-stream replay](mixed.md) uses these same inputs to test which recorder listed each mark. The [rising-tag replay](phase-free.md) adds one checked coda table for 106a on 16 April 2014. All references to raw A or M here mean the tag-frame fields of the released MAT files. The original high-rate measurements and exact filter history are unavailable here.

The [slow-click comparison](attribution.md) uses the same OSF release on different dates. [Replay it without OSF](attribution.md#replay) with two PDFs, the S23 minute series and [84 SC starts](slow_clicks.csv). Expect three complete rows on 199c, 39 marks in all, and two losses on 199a. The caller labels come from published hydrophone angles.

The [published names](illustration.md) give 45 paired examples across three dates. [Replay](illustration.md#replay) the sensor comparison with S19A, S06 and S429C. A separate search for the unnumbered illustration also needs the supplement and click spectra.

## Inputs and commands

To check the Norwegian first-mark sides and ship-signal medians with just clall.txt and [two small tables](review.md), stop after the clall.txt download below. The [compact replay](review.py) writes the click times and interval brackets side by side outside the checkout.

Run from the repository root. The programs read original observations and the checked-in [estimates of attachment](../../SOURCES.md#s1821w-wear-estimates). No retraining decisions or hand annotation. Set D to a directory outside the checkout. For a fresh copy use the download instructions below. For an existing copy skip to the analysis commands.

```sh
D="$(mktemp -d)"
mkdir -p "$D/S429C" "$D/S06"
repo=https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377
curl -fsSL "$repo/SpermWhaleCueRatesSuppPub1.Rmd" -o "$D/source.Rmd"
url=$(sed -n '69p' "$D/source.Rmd" | tr -d '"\r' | sed 's/dl=0/dl=1/')
curl -fsSL --retry 2 --max-filesize 420000000 "$url" -o "$D/S429C/clall.txt"
uv run --no-project --python 3.12 python -I experiments/s06_host_check.py --out "$D/S06" --download \
  sw14_119aprh10.mat sw14_119bprh10.mat sw15_061bprh10.mat sw15_061cprh10.mat \
  sw15_078aprh10.mat sw15_078bprh10.mat sw15_090aprh10.mat sw15_090bprh10.mat \
  sw15_091aprh10.mat sw15_091bprh10.mat sw14_106aprh10.mat sw14_106bprh10.mat \
  sw14_114aprh10.mat sw14_114bprh10.mat sw15_085aprh10.mat sw15_097aprh10.mat \
  sw15_100aprh10.mat sw15_100bprh10.mat sw16_103aprh10.mat sw16_115bprh10.mat \
  sw16_133aprh10.mat sw16_134aprh13.mat
```

The [S429C download](../README.md#depth-at-click-times) reads a link in the Marques supplement. No R code runs. If the link changes use the original *Related Files* entry. [S06 version 2](../../SOURCES.md#s06-depth-and-posture) comes from the Jacobs et al. deposit. Both scripts check hashes before scoring, including each used [sensor file](../behaviour-labels/inputs.sha256). Use the original MAT files, no automatic correction wrapper. We exclude doubtful ends and correct the 091a time step ourselves. An axis reflection cancels within a tag. We report both signs for the exchanged templates.

```sh
export OPENBLAS_NUM_THREADS=1
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I experiments/click-imprint/score.py "$D/S429C/clall.txt" "$D/S06"
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I experiments/click-imprint/order.py "$D/S429C/clall.txt" "$D/S06"
uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I experiments/click-imprint/locate.py "$D/S429C/clall.txt" "$D/S06"
```

## What to expect

[Keep one frequency band in time](bands.md#replay) using exactly the order inputs. Expect 50.20% when moving the faster part of the accelerometer record at a 0.9 Hz split, 65.17% moving the slower part. The magnetic control shows a similar dependence.

[Paired output](paired.txt) uses 119, 061, 090, 091, 078 in that order. Each forecast row names the measured tag B. SSE is the sum of squared lengths of error vectors. Gain is in percent. Accuracy below the forecast is a fraction. A missing five-date comparison prints `nan` and the omissions use the four complete dates only.

- 3,559,017 grid samples across both directions, 2,551,882 inside padded joint wear and clear of the skip, 2,539,878 outside the split buffer, 1,098,049 after the search screen, 1,049,058 after the past copy veto. Of those, 428,237 calibrated, 559,369 scored (277,373 wins, 281,996 losses, no ties) and 61,452 lacked training. No other missing follow-up. The cutoff check deletes marks at and after the first eligible test decision and reinserts one exactly there on both lists in each of ten directions. It checks the mark-based inputs and eligibility on fixed clocks. It does not test causality of the original sensor filters.
- The forecast gain on four complete dates is −0.02021467%. Own timing gives +0.02199412%. The [five-date rule](plan.md) cannot pass. These are repeated measurements within dates.
- For list recovery, 254,215 unique marks lose 53,815 at run ends. Of 4,175 blocks, 110 were near a shared chain, 567 failed wear, one touched the skip and 13 touched the split buffer. The four complete dates contribute 3,069 blocks, 2,071 right, 998 wrong. With equal directions and dates, 0.67719862. Of 415 remaining blocks on 078, 31 could be scored one way and 384 could not. The initial program abstained on all 415. The one-way count was added after the gap was found, with no change to the four dates.
- Reversal on these 3,069 blocks was added after the nine-date test. With each tag's own template the listing tag gave 2,045 hits, against 1,530 and 1,540 shifted. The other gave 1,570 against 1,565 and 1,553. Removing one date gives 63.12–69.91% on the listing tag and 50.54–52.13% on the other.

[Order output](order.txt) uses the nine other dates in [plan order](order-plan.md). The six triples show original, −17 s and +17 s hits, first for the full reversal on acceleration, magnetic field, field strength and field direction, then the local swap on acceleration and field. First miss counts scored blocks from 1. The last two triples and the decomposition were added after scoring.

- 268,425 marks, 53,145 run leftovers, 4,485 blocks, 18 outside padded wear, 17 at the time split, 2,005 calibration and 2,445 test blocks on 12 tags. No tag abstained. Expect 1,610 correct, 835 incorrect, zero ties on acceleration, 1,193 and 1,232 correct after shifting. The equally weighted rates are 0.65258311, 0.49369676, 0.50335085. The full magnetic sensor gave 1,431 hits. For example on 085a the first test block lost and the whole tag gave 141/274 against 131 and 153 shifted.
- Exchanging neighbouring gaps gave 1,334 acceleration hits against 1,219 and 1,253 shifted. The magnetic sensor gave 1,233 against 1,208 and 1,227. The equal-date advantage was 2.49 and 4.07 points respectively, with 47 and 69 of 512 date sign flips as large.

## Finding the time of a train

[First search plan](https://github.com/gulldan/whales2human/commit/367d6a471d93f084da7dc110085c8354d060f6a2) · [calibration challenge](https://github.com/gulldan/whales2human/commit/47e67fd71cbce30dfa977276bed5537e4c4eb6ef) · [method](locate-plan.md) · [full output](locate.txt). Same 2,005 early and 2,445 late blocks and input pins as the order test. No additional losses. Each pair of columns below gives original then reversed gaps. A hit means the archive alignment alone scored highest out of 341 shifts by tenths of a second over ±17 s. Counts pool observations. Percentages weight tags within date, then dates equally.

| Test | Acceleration | Magnetic field |
| --- | ---: | ---: |
| Single train, exact | 49 vs 8 | 57 vs 7 |
| Exact, equal dates | 1.81% vs 0.34% | 4.08% vs 0.32% |
| Within 100 ms | 76 vs 21 | 72 vs 18 |
| One shift for all late trains per tag | 9 vs 0 of 12 | 5 vs 0 of 12 |
| All tags on a date aligned exactly | 6 vs 0 of 9 | 4 vs 0 of 9 |
| Refit at each shift, exact | 2 vs 0 of 12 | 0 vs 0 of 12 |
| Refit at each shift, within 100 ms | 4 vs 0 of 12 | 4 vs 0 of 12 |

**One train.** No top ties. The acceleration difference was positive on 7/9 dates, 1.25–1.80 points on omissions, 8/512 sign flips at least as large under exchangeability. Combining May 12 and 13 gave 1.87% vs 0.38%. This passed the narrow advantage test but missed both 25% and a five-point lead. On 085a reversed gaps actually won more often, 5 vs 2. The magnetic difference was positive on only 4/9 dates (32/512). Two May dates supplied 47/57 original magnetic hits. The 12.5 Hz tag 134a alone gave 30/111 vs one on acceleration. No evidence that acceleration was the better single-train sensor.

**One shift per tag.** With known early times the acceleration test met both alignment requirements and led the magnetic sensor by four tags. On 106a none of 147 individual trains won, yet the average score peaked at zero. The failures were 106b, 085a and 115b with ranks 168, 33 and 6. Omitting one date leaves 7–9 exact successes across 10–11 tags. On removing 10 April, which includes the possible shift on 100b, the count is 7/10. All tags aligned on 6/9 dates, falling to 5/8 when the two adjacent May dates count as one.

**Remove the aligned calibration.** In the follow-up, only 114a/b on the same date recovered the exact shift on acceleration. Removing that date leaves zero, and even accepting ±100 ms recovers only four tags. This test does not estimate a correction for clock drift.

**Why refitting can hide a clock error.** Consider a noiseless 10 Hz record with 40 trains of 48 unit impulses exactly on samples, 1.5 s apart within each train. Start the first at 50 s and the others every 120 s, alternating the first and second sensor axes between trains. All other samples are zero. Use 20 early and 20 late trains. The nonzero second differences around each impulse are (1, −2, 1). A one-sample shift either way keeps all three in the five-sample window. Both 17 s controls still see zeros. The shift just permutes coordinates in both halves. Means and fitted weights undergo the same permutation, leaving the score unchanged in exact arithmetic. We checked all three placements numerically (12.247448714 to nine decimals). This example explains one ambiguity of the method. It does not identify the cause of any particular miss.

In the output, `pooled k` maximizes the mean late score with early alignment given. `refit k` fits a different early template at each displacement. The first miss gives the block number and the maximizing k. Ranks include ties against the archive time. A second implementation using a separate early fit and interpolation checked the counts from the pinned inputs.

## Shared trains

The [edge comparison](../click-maker/plan.md) names a list by continuity at the boundaries. Numbers here are **positions in the pair**, not whale identities. On 061 position 1 means b and 2 means c. Elsewhere 1 means a and 2 means b. A dash means neither or conflicting edges. Every retained train passed the wear check. The five acceleration votes are the real time, −17, +17, −0.25 and +0.25 s.

| Tag pair | Matching marks | Edge | Acceleration votes | Magnetic | Swapped |
| --- | ---: | --- | --- | --- | --- |
| 119 | 497 | – | 2 1 1 2 1 | 2 | 1 |
| 061 | 267 | 1 | 2 1 2 1 2 | 1 | 2 |
| 061 | 255 | 1 | 2 2 2 2 2 | 1 | 1 |
| 090 | 251 | 1 | 2 2 1 1 2 | 1 | 2 |
| 090 | 131 | 2 | 1 2 2 2 1 | 1 | 2 |
| 090 | 101 | 2 | 2 2 1 2 2 | 1 | 2 |
| 091 | 332 | 1 | 1 1 2 2 2 | 1 | 2 |
| 091 | 224 | – | 2 2 2 1 2 | 1 | 2 |
| 091 | 31 | 1 | 1 2 1 2 2 | 2 | 1 |

## Decisions and checks

1. [First plan](https://github.com/gulldan/whales2human/commit/9a1f3f863e12b530babd3bf88963888fbfddb0c1) and [numerical conventions](https://github.com/gulldan/whales2human/commit/9b09b89677d49f3ec3f4e35b7ff69a2e97bcf188) before scoring. [#429](../next_click.py) reads marks, [#1338](../click-maker/click_maker.py) supplies chains and edge votes and [#2470](../click_motion.py) supplies the pairs, sensor checks and second differences. One independent fit initially stopped on empty 078 training. It then reported the abstention. No alternative split was tried.
2. [Reversal plan](https://github.com/gulldan/whales2human/commit/7f07d1098a8c47e33e9deecf082d06fc66b24000) after paired results, before the other dates. The placement test could identify a rhythm. This test keeps the gaps and their mean.
3. After reversal scores, [field decomposition](https://github.com/gulldan/whales2human/commit/6d4b4dac6a760f9af4faddcb7993772b9701399e), [paired reversal](https://github.com/gulldan/whales2human/commit/5b41ff2e8212d8c8d5ce79b1182cd148daa9fbdd) and [local tempo control](https://github.com/gulldan/whales2human/commit/3b3e56c23afa349ef6a430b58bc4276df9ddf501). These are descriptive on the same data.
4. Codex agents independently read the pinned sources and implemented the checks locally. A separate interval construction and QR factorization of the augmented regression reproduced every direction's calibration and test counts and primary error sums to six decimals. A separate block and chain reconstruction reproduced the list counts, shared votes and paired reversal. A third calculation using a separate interpolator and matrix inverse reproduced every tag's reversal hits, the magnetic decomposition and adjacent swaps. These are numerical checks on the same recordings. Only the main implementations and derived summaries are distributed.
