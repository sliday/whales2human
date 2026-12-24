# Did the other whale follow a change in hunting depth?

**Too few usable changes to tell.** In 2019 the partner's buzz depths helped against simply repeating the receiver's last depth, but only because of one forecast outside pair 241. On the same occasions, using the partner's overall depth instead was more accurate on average. In the older recordings the buzz-based rule made six of seven forecasts worse than persistence. Neither panel met the planned minimum. Do not pool them, promote a discovery or infer that the animals ignored one another.

[T-1819](../../theories/current/layer-follow.md) is an exploratory follow-up to pair 241. It asks about *successive* excursions, not the similarity of two profiles in the same overlap.[1]

It differs from predicting a first pursuit or dive depth from a partner's recent level: the partner must already have **changed** levels and the receiver's last marked median must differ from that new level.[3][4][5]

The same recordings have been examined before.[1][7] No new independent validation sample is claimed. Both animals may already be moving toward the same resource; a different previous median does not establish that movement began after a buzz.

## What was knowable?

A and B are tags, not verified sender and listener. A deep excursion starts when the depth reading goes from below 100 m to at least 100 m, and ends at the first reading back below 100 m, no more than 120 minutes later. This need not be a whole surface-to-surface dive. In a minute with both readings at least 100 m, average its two depths. The median of these averages in minutes marked for a feeding buzz is our proxy for hunting depth, not a measured prey layer or depth at an individual click.

At B's crossing, use B's previous marked excursion H and A's last two completed marked excursions P then Q. A must have finished at least 60 seconds earlier. Check freshness, complete history and the clocks as in [PLAN](PLAN.md); the new minute's flag is invisible. Issue when Q is at least 200 m shallower than **both** P and H, or at least 200 m deeper than both. Score B's just-starting excursion Y if observed and marked. Do not silently substitute a later marked excursion. Report missing outcomes separately.

* **H:** repeat B's prior marked depth. **F:** predict halfway from H to Q.
* **C:** move halfway from H to the median of **all** A's deep minutes in the Q excursion. **O:** move halfway from H to P. All four use the same mark-selected cases. C removes the choice of marked minutes for the destination, not the choice of when to forecast.
* Errors are absolute metres, averaged first within recipient, then equally across recipients in a deployment, then equally across represented deployments. Smaller is better. Wins and proximity are raw counts. No minute-level independence assumption, significance test or training.

## The two opportunities on 241

Both names and the dates come from the parent analysis.[1] Times are UTC, rounded down to the minute. All values below are derived from the two pinned archives, with all issue keys and exclusions in [2019](expected.txt) and [earlier](earlier.txt).[2][9]

| Source → recipient, 2019 | P → Q | H → observed Y | H error | C error | F error |
|---|---:|---:|---:|---:|---:|
| Bruno → SilverTop, Aug 29 23:28 | 1219 → 808 | 1159 → 449 | 709.3 | 344.1 | 534.1 |
| SilverTop → Bruno, Aug 30 01:33 | 449 → 1232 | 457 → 532 | 75.5 | 221.9 | 311.9 |

SilverTop went shallower, but well past Bruno's marked median. Bruno later went only slightly deeper while SilverTop's marked median had moved much deeper. Neither recipient ended up with a marked median within 100 m of Q. A shift of at least 200 m in the predicted direction occurred once. Outside the trigger, seven of eleven scorable eligible crossings on 241 changed at least 200 m **in either direction**. That background is neither matched nor a directional success rate.

### Is the median even a useful layer? A post-score illustration

After scoring both panels we specified [this inspection](CASE.md) for every 2019 score. These are counts of **marked minutes**, not counts of clicks. The first column identifies B; the first two fractions refer to A's immediately preceding marked excursion. See [scalar replay](checked.txt) for ranges and order statistics.

| Recipient | A within 100 m of Q | A within 100 m of Y | B within 100 m of Y |
|---|---:|---:|---:|
| SilverTop | 7/10 | 2/10 | 6/7 |
| Bruno | 5/18 | 0/18 | 15/15 |
| 259b | 7/25 | 6/25 | 19/30 |

The miss for Bruno is not just the median hiding a cluster at Bruno's next level: **none** of SilverTop's 18 marked minute averages was within 100 m of it. The shallowest of those averages was 714.46 m. This does not exclude short visits between readings. In the other direction two of Bruno's ten marked minutes were near SilverTop's later level. This descriptive check cannot change the forecast or the sample size.

## What survived the checks?

| Panel | Issued / distinct source changes / scored | H | C | O | F | F wins/ties/losses vs H | Within 100 m of Q | Same direction ≥200 m |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 241 alone (included below) | 2 / 2 / 2 | 392.434 | 282.980 | 409.412 | 423.002 | 1/0/1 | 0/2 | 1/2 |
| 2019 | 6 / 4 / 3 | 357.636 | 222.305 | 318.764 | 248.086 | 2/0/1 | 0/3 | 2/3 |
| 2005 and 2017, separate | 9 / 6 / 7 | 142.592 | 345.586 | 232.497 | 443.532 | 1/0/6 | 1/7 | 1/7 |

* **Coverage first.** Of 141 crossings in 2019, 33 had eligible histories. Of the six triggers, three were for one source change on 244/245: two targets were unmarked and one had a gap. No triggers on 255. The only score outside 241 was 259b: H 322.838 vs F 73.171 m. Remove that deployment and the 109.550 m average saving reverses to a 30.567 m cost, calculated before rounding. The 241 minimum was four scores with both directions. The panel minimum was ten with at least two each in three deployments. Both missed.
* **Earlier check.** [EARLIER](EARLIER.md) was specified after the 2019 scores but before this transfer. Of 129 crossings, 68 had eligible histories. One issued target was unmarked, another censored. Scored cases came from 199a, 182b and 186b only. F lost to H on average in each deployment and after each omission. Restricting to the first issue per source change **before** outcome selection leaves four scores, H 281.760 vs F 503.685 m. Three 2019 scores remain under the same restriction. Both clock shifts (±20 s) retain all scored keys and the same results in each panel. Earlier coverage also misses ten. A tag pair need not be close enough to interact, particularly on 182 and 186.[6]
* **Impossible lead.** Use A's first eligible marked excursion starting strictly after Y ended, not a real predictor. On common cases F did not beat the future control: 534.109 vs 358.417 m on one 2019 case, 456.830 vs 452.761 m on five earlier cases. On those five H was just 18.162 m. This is a selected subset, not proof that future activity causes earlier movement.
* **Could we just change the weight?** After seeing 2019, we bounded every common fraction from zero to one along H → Q. Weighted absolute loss is piecewise linear, so the minimum is at an endpoint or an in-range `(Y-H)/(Q-H)` knot. Even with the answers, the minimum is 337.591 m on 241 and 227.047 m across 2019, both higher than fixed C. Earlier, a nearly zero weight (0.003902) reaches 142.217 m, beating C but barely improving on H. These are in-sample bounds, not estimates to deploy.

**Verdict: inconclusive, not a directional forecast.** Do not widen the gate after looking. A shared resource, habitual depth and location differences remain plausible. To distinguish following from parallel behavior, seek new paired tracks with horizontal range, local prey-depth observations, verified sound arrivals and several completed changes in each direction. Record first opportunities even when the receiver does not buzz.

## Reproduce

[Inputs, authors, terms, exact commands, versions and plan digests](INPUTS.md). `follow.py` reproduces earlier history from truncated tracks at every crossing. `verify.py` separately reads the same files with the same R decoder, scans UTC dictionaries for complete excursions, matches every eligible tuple and rejection count by direction, recomputes errors with explicit weights and checks the hindsight minima by weighted median. The independent part is the implementation, **not** the animals or the R decoder. Tests and checks use assertions; do not run Python with `-O`.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/1803
[2] https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata
[3] https://github.com/DenisSergeevitch/whales2human/pull/1369
[4] https://github.com/DenisSergeevitch/whales2human/pull/326
[5] https://github.com/DenisSergeevitch/whales2human/pull/331
[6] https://github.com/DenisSergeevitch/whales2human/pull/401
[7] https://github.com/DenisSergeevitch/whales2human/pull/1787
[9] https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd
