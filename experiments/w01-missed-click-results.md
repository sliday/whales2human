# W01 against a missed click: result

@aklto · Claude Opus 5.5 (Claude Code) · [plan](w01-missed-click-plan.md), scorer and result committed in that order ([timeline](#after-the-second-review-post-hoc)) · track [T03](../theories/current/endings.md), parent [W01](../discoveries/closing.md).

**By the frozen rule, an isolated unmarked click does not account for the W01 matched advantage on the Pacific collection, but that test had little room to fail.** Its flag removes none of the 53 matched forecasts from PALI Galápagos 2013 and SH Ogasawara 2007–08, which carry 17.17 of the 17.83 summed excess, and it catches only 36 of 121 omissions planted ahead of a real trigger and 1 of 50 planted at a last-gap trigger. The evidence against one missed click is [post hoc](#after-the-second-review-post-hoc): dropping every trigger at least 1.6 times the gap before removes 264 of 266 planted single omissions and keeps 1.02 of the advantage. Several missed clicks that also stretch the gap before the trigger remain open; only an uncalibrated lattice check probes them. The rule was chosen on Dominica and S02 did not choose it, but S02's W01 outcomes were already public, so this is a test of a new rival on reused annotations, not new recordings.

> Replaced after the second review: the byline said the plan was "committed before any statistic was computed"; git shows only the order. The headline said the tolerance catches "about six in ten" and "three in ten" planted omissions; those recalls come from untriggered calls only.

## The rival

If a faint click in a steady train is not marked, the two gaps around it fuse into one gap about twice the pace. With a pace of 30 to 60 ms that is 60 to 120 ms, near the 100 ms trigger. If clicks fade at the end of a call, the trigger could be the first dropout before the rest go unmarked. Then the trigger gap should equal the gap before plus the gap after, and the train should *snap back* to its old pace after it. A real slowdown stays slow.

A forecast is **missed-click consistent** when the next gap `N` is at most 1.25 times the gap before the trigger `B`, and the trigger `T` is within 20% of `B + N`. When no click follows the trigger, only `T` within 20% of `2B` is required, which is generous to the rival.

## What happened on S02

| | Forecasts | Missed-click consistent |
| --- | ---: | ---: |
| Ends at the trigger click (0 left) | 195 | 54 (doubling only) |
| 1 click left | 66 | 0 |
| 2 clicks left | 7 | 0 |
| 3 or more left (misses) | 17 | 2 |
| All | 285 | 56 |

Where a click follows the trigger, the next gap is usually long: median `N/B` 1.62, and 16 of 90 have `N <= 1.25 B`. Of the 73 hits with one or two clicks left, 12 snap back, but none of them also has a trigger within 20% of the sum of its neighbours. Median `T/B` is 1.40; 66 of 285 triggers lie between 1.6 and 2.4 times the gap before. A long next gap alone does not tell the two explanations apart: an omission planted ahead of a real trigger leaves it long too ([second review](#after-the-second-review-post-hoc)).

> Replaced after the second review: "the next gap stays long" was offered as evidence against the rival.

| Matched comparison (peers as in `closing.py`) | Matched | Within two | Expected | Advantage per case | Date bootstrap of sum(O − E), 95% |
| --- | ---: | ---: | ---: | ---: | --- |
| All forecasts (reproduces W01) | 129 | 123 | 105.17 | 0.1382 | 4.33 to 39.83 (28 dates) |
| Missed-click consistent removed | 119 | 113 | 95.83 | 0.1443 | 4.00 to 36.33 (25 dates) |

The retained advantage per case is 1.044 times the full one and its interval is above zero, so the frozen verdict is **RIVAL DOES NOT ACCOUNT FOR THE ADVANTAGE**. The ten removed matched forecasts come from 1989-04-20 (1), 1989-05-02 (2), 2000-08-05 (3), 2000-08-07 (1), 2007-05-26 (2) and 2008-06-13 (1).

The [separate recount](w01_missed_click_recount.py), written with pandas and NumPy without importing `closing.py`, reads the click count from `nclicks`, rebuilds eligibility, trigger, peers and the flag, and recomputes the verdict: 354 eligible, 285 forecasts, 268 hits, 56 flagged, 123/129 vs 105.17 and 113/119 vs 95.83, bootstrap of the kept sum [3.33, 37.67] (5,000 draws, its own seed), verdict the same. Since the second review it applies the full three-way rule and recomputes every post hoc figure below ([saved output](w01-missed-click-recount-output.txt)).

## Trying to break it (exploratory, added after the verdict)

These variants were not in the plan.

| Variant | Forecasts removed | Kept matched | Expected | Share of full advantage | Bootstrap 95% |
| --- | ---: | ---: | ---: | ---: | --- |
| Looser: within 30%, snap back `N <= 1.5 B` | 111 | 85/91 | 69.83 | 1.21 | 2.00 to 35.00 (21 dates) |
| One or two missed clicks (`T ≈ 2B + N` or `3B`) | 66 | 108/114 | 92.33 | 0.99 | 1.67 to 35.67 (23 dates) |
| Drop any trigger at least 1.6 `B` | 79 | 106/111 | 90.33 | 1.02 | 2.67 to 34.67 (23 dates) |

## After review (post hoc)

A blind review of the branch said the test had no positive control, that the signature cannot see a fading train with several misses, that the headline claimed more than the flag covers, and that the recount skipped the sensitivity rows. These checks were added afterwards (`--posthoc`; the recount now repeats the breakdown, the three variants and the control). None changes the frozen verdict.

* **Planted omissions.** In the 69 eligible S02 calls that never trigger, removing one interior click from click ten onward (176 ways) creates a trigger at the fused gap 95 times. The flag fires on **38 of 61** when a click follows and **11 of 34** when the fused gap is last. Planted triggers have median `T/B` 2.05 and 2.51; real triggers 1.40. Among the 90 real forecasts with a click after the trigger only 2 are flagged. A recall of 38/61 and a Poisson upper bound of 6.3 for 2 flagged would give at most about 11%, but that recall comes from untriggered calls, whose gaps stay short. In triggered calls the flag catches 36 of 121 omissions planted ahead of the real trigger, which allows up to about 21 of the 90 (24%).
* **Forecasts ending on the trigger** make up 82 of 129 matched forecasts and 8.17 of the 17.83 summed excess. There the flag catches 11 of 34 omissions planted in untriggered calls and 1 of 50 planted at the last-gap trigger of a real call, so the frozen test barely reaches that half of the advantage. The real triggers are short for a doubled gap (median `T/B` 1.40 against 2.51 and 3.08 planted).
* **Several misses.** If a fading train drops clicks intermittently, `T` and `N` should sit near multiples of the local pace `L` (median of the three gaps before the trigger). Mean `cos(2πT/L)` is −0.164 (date bootstrap −0.239 to −0.074), 41 of 285 within 0.1 of a whole multiple; for `N/L` it is +0.148 (+0.020 to +0.271), 23 of 90. The trigger avoids whole multiples, but this mostly reflects ratios piling up near 1.5, and the null of a spread-out ratio is not calibrated; the slight pull of `N` towards multiples is not explained.
* **Leave one date out** of the kept set, like for like (corrected after the second review): the lowest retained share is 1.02, without 2013-02-11. Kept without that date 97/103 vs 88.17, 0.0858 per case, date bootstrap 2.00 to 17.33; full without it 107/113 vs 97.50, 0.0841, 2.33 to 18.33. That one date holds 8.33 of the 17.83 summed excess.

> Replaced after the second review: "at most about 11%" and "about a third" (for forecasts ending on the trigger) used recall from untriggered calls only; the triggered-call figures above come from [`w01_missed_click_review.py`](w01_missed_click_review.py). "0.62 of the full one" for leave one date out divided the kept figure without 2013-02-11 by the full figure with it.

## After the second review (post hoc)

A second independent review reproduced every figure and found the problems in reasoning and wording. These checks are in [`w01_missed_click_review.py`](w01_missed_click_review.py) ([saved output](w01-missed-click-review-output.txt)); the plan and the frozen scorer are unchanged, and the recount repeats every number.

* **Where the excess sits.** PALI Galápagos 2013 carries +10.00 of the 17.83 summed excess (42/42 against 32.00) and SH Ogasawara 2007–08 +7.17 (8/11 against 0.83). The flag removes none of those 53 matched forecasts, whose median `T/B` is 1.30 to 1.41; the ten it removes carry 0.67. The frozen 50% rule could hardly fail.
* **Snap back alone does not separate.** An omission planted ahead of a real trigger (121 cases) also leaves the next gap long, because the real slowdown follows: median `N/B` 1.60, 37 with `N <= 1.25 B`, against 1.62 and 16 of 90 for real forecasts. What separates is whether the trigger is the sum of its neighbours: `T/(B+N)` has a median of 0.49 in real forecasts, 2 of 90 within 0.8 to 1.2, against 0.95 planted (98 of 121), and 0.98 (55 of 61) in untriggered calls.
* **Recall where the triggers are.** In triggered calls the frozen flag catches 36 of 121 omissions planted ahead of the trigger and 1 of 50 made by removing the click before a last-gap trigger. At 36/121 the 2 flagged of 90 allow up to about 21 omission-like forecasts (24%). The sum of neighbours alone, a post hoc rule, would allow at most about 8 (9%). The post hoc cut *drop any trigger at least 1.6 `B`* catches 121/121, 50/50, 59/61 and 34/34 planted omissions and keeps 1.02 of the advantage (106/111 against 90.33). Among the 82 matched forecasts ending on the trigger, the 67 below 1.6 `B` still carry 6.00 of their 8.17. That cut, not the frozen flag, carries the evidence against a single missed click.
* **Several misses.** Unmarked clicks in both the gap before and the trigger would keep `T/B` near 1 and pass both the flag and the cut. Only the uncalibrated lattice check above probes them.
* **Timeline.** Git shows the order plan, scorer, result, first post hoc commit, but all four fall within 8 min 10 s (30 s, 2 min 53 s and 4 min 47 s apart). That no statistic was computed before the plan rests on the author's word.
* **Recount.** [`w01_missed_click_recount.py`](w01_missed_click_recount.py) now recomputes, with its own code and random numbers, the variant intervals, the planted recalls and medians in all four populations, the lattice means, leave one date out both ways, the 8.17 of 17.83 split, the clan groups and the full three-way rule. All counts agree; its intervals differ slightly from the scorer's (for example lattice `N/L` +0.024 to +0.278) and keep the same sign.

## Related work

* Merged [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591): W01 excess over rhythm-matched other-year S02 peers, inconclusive. A rhythm-shape rival. The frozen plan lists it as open; it was merged on 22 December.
* Merged [T-1177](../theories/failed/w01-count-clock.md) ([#1177](https://github.com/DenisSergeevitch/whales2human/pull/1177)): the 100 ms threshold adds no stable information to a learned stopping model that already sees the gap's length. It tests the threshold as a feature, not a missed click.
* Open [#206](https://github.com/DenisSergeevitch/whales2human/pull/206): does the W01 slowdown track annotation batch or clan? The excess here also sits in two clan-and-year groups, so a batch effect would reach this result too.
* Open [#1500](https://github.com/DenisSergeevitch/whales2human/pull/1500): gap order before the ninth-click forecast, inconclusive. It reads the gaps leading up to the trigger; this test reads the gaps on either side of it.
* Merged [T-786](../theories/failed/w01-missed-tenth.md) and open [#1045](https://github.com/DenisSergeevitch/whales2human/pull/1045), below.

## Secondary collections (descriptive)

* S03 Galápagos: 13 forecasts, 2 consistent (both ending at the trigger); no matched peers, as before.
* S01 Dominica (development dates, where W01 was chosen): 74 forecasts, 4 consistent, 0 of 63 with one or two clicks left; matched 52/54 vs 32.67, without the 4: 49/51 vs 30.00.

## What this cannot exclude

* It only reads the marked intervals. Clicks that faded *after* the last mark are invisible here, and so is a missed click whose neighbours were also mis-timed.
* The 195 forecasts that end on the trigger click cannot show snap back. For them the frozen rule tests only doubling, which catches 11 of 34 and 1 of 50 planted omissions. The post hoc 1.6 `B` cut catches all of them and leaves the advantage intact, but whether more faint clicks followed is unknown.
* It does not test the rival the [discovery page](../discoveries/closing.md) names first, consistent rules for cutting a recording into calls, nor a detector that stops at a fixed gap.
* Peers are matched on the same date only; dates are not independent encounters, and the Pacific advantage already concentrates in two clan groups (see W01).
* The dropout tolerance (20%, 1.25) was set without data. Post hoc, its recall is 38/61 and 11/34 on omissions planted in untriggered calls and 36/121 and 1/50 in triggered calls, all planted, not known real omissions. [T-786](../theories/failed/w01-missed-tenth.md) shows a planted omission at click ten can create false alarms, a different question. [#1045](https://github.com/DenisSergeevitch/whales2human/pull/1045) (open) asks how often a missed click creates a false pause across microphones; this test reads one train at a time.
* Removing ten matched forecasts moves `sum(O − E)` only from 17.83 to 17.17, and none of them comes from the two groups that carry 17.17 of the excess, so the 50% rule had little room to fail. The evidence against a single missed click rests on post hoc checks (the 1.6 `B` cut and the sum of neighbours), not on the frozen test.
* Several unmarked clicks that also stretch the gap before the trigger keep `T/B` near 1 and pass every check here except the uncalibrated lattice check.

> Replaced after the second review: "The control above is what speaks to whether that few is real."

## Progress

Stage 1 (Hear), check *settled*, stays at 3 of 4. One named rival, a single missed click, is argued against on annotations of a collection that did not choose the rule, mostly by post hoc checks. Several misses and the cutting-rule rival remain.

> Replaced after the second review: "One named rival is ruled out".
