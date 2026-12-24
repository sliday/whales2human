# T02 · Directed burst history did not improve which Kogia track appeared next

**Failed the registered prediction on reused annotations.** @SeiOkami with OpenAI Codex, 2026-12-24, [#2448](https://github.com/DenisSergeevitch/whales2human/pull/2448). [Frozen plan](https://github.com/SeiOkami/whales2human/blob/37de43beab6bf021705c16c294583a07258196a2/experiments/kogia-directed-history/plan.md). At a focal track's third distinct detected click, candidate recency, activity, recurrence and undirected pair history gave equal-file log loss **0.75335** on 140 choices. Adding earlier directed transition history raised it to **0.79386**. Reversing the signed feature with the same coefficients gave **0.73331**.

## What was compared

[Austin et al. (2026)](https://doi.org/10.1038/s41598-026-84413-2) released bearing-based Kogia sima tracks from St Vincent and the Grenadines. Credit Maia Austin, Jeremy J. Kiszka, Ilaria Coero Borga, Michelle Caputo, Leslie M. Paredes-Torres, Laura J. May-Collado and the field, detection and annotation teams. Use only the two checksum-pinned releases described in [S1313K](../../SOURCES.md#s1313k-kogia-burst-timing-calibration). The article is CC BY-NC-ND 4.0. The source ledger identifies no separate repository data license. Keep source rows and detailed outputs private.

The choice set comprised all foreign labels with confirmed three-click prefixes in the preceding 30 seconds of recorder time. The outcome was the first unique prefix confirmation within three seconds, conditional on a candidate label winning. The cue compared how often earlier A→B transitions occurred against B→A transitions, while the baseline retained their sum as a measure of mutual activity. Coefficients were fitted on other numbered blocks and losses averaged within files, then across files. The files have no date or animal crosswalk. All are exploratory reuse. [#1313](https://github.com/DenisSergeevitch/whales2human/pull/1313) asked whether retrospective pairs still lay ahead after endpoint confirmation, and [#1346](https://github.com/DenisSergeevitch/whales2human/pull/1346) predicted a mark from one nominated track. This comparison concerns competing labels and historical order.

There were 1,895 raw bursts in 31 files. Five files failed the duration-warning screen. In 26 accepted files, 51 bursts had repeated timestamps and five had fewer than three distinct in-file timestamps. Of 1,465 prefixes, 175 had insufficient clock coverage and 239 had fewer than two available candidates. There were no tied issue or target groups. Of 1,051 issues, 590 had no next released prefix within the horizon, 223 had a winner outside the candidate set and seven had the focal label next. Of 231 issues won by a candidate label, 91 had no variation in the signed cue. The remaining 140 choices across 21 files and eight numbered blocks passed all support floors. Candidate sets contained two to six labels.

## Performance and failures

| Conditional choice model | Equal-file log loss (nats) | Most probable label correct |
| --- | ---: | ---: |
| Candidate and symmetric pair history | 0.75335 | 83/140 |
| Add signed outgoing history | 0.79386 | 82/140 |
| Same extended fit with sign reversed | 0.73331 | 84/140 |

Gain over baseline was −0.04051 nats, against the required +0.02000. The block-resampled descriptive interval was [−0.10463, −0.00432]. Six of eight held fits had a positive directional coefficient, while only nine of 21 files improved. The largest file supplied 28 choices. Omitting it left a gain of −0.03693 overall, and all single-block omissions remained negative (−0.05908 to −0.01112). Two of the baseline's correct choices became wrong and one baseline miss became correct. Both models missed the winner on 56 choices. The scorer can save the full choice and miss list outside Git.

In 81 scored choices the winning burst had already started by the issue time. For the 49 whose first click was more than 100 ms later, held loss was 0.82201 with the baseline and 0.88472 with directed history. Recorded order of confirmation is an annotation outcome. Local track labels can split one animal, as considered by [#2381](https://github.com/DenisSergeevitch/whales2human/pull/2381). The recorder clock supplies neither independent source identity nor timing of receipt and the annotations have no coverage mask. The fixed reversal was a diagnostic for the registered update. Its lower loss does not establish a new reversed rule. No discovery or progress change.

## Replay

Obtain `all_bursts_revised.csv` and `encounters_social_timing.csv` from `results/` at the [pinned source revision](https://github.com/austinmaia/kogia_click_timing/tree/2cfb8ddf1ad918893fdce27f6d3c4c0144a30a85/results) and put them in a directory outside the checkout. Both programs verify their hashes. Verified with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. From the repository root, substitute the directory containing the inputs for `INPUT_DIR`.

```sh
python -I -X utf8 experiments/kogia-directed-history/score.py INPUT_DIR
python -I -X utf8 experiments/kogia-directed-history/check.py INPUT_DIR
```

Expect 140 choices and the three losses in the table. The independent check reconstructed the clock using Decimal parsing and scanned past and future groups separately for every choice. Altering the later labels left the frozen inputs unchanged. An independent optimizer with an explicit likelihood Hessian reproduced each of the three losses within 6×10⁻⁸ nats per choice. For private audit, the scorer accepts `--details PATH` and writes all choices, winning-label losses, and counts of wrong and tied decisions by file.

**Next test.** Use independently localized sources across uninterrupted recordings, and verify movement and receipt for any claim about listener behavior. Prespecify any reversed-history test on new recordings.
