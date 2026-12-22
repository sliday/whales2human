# Does a late click distinguish a gap from a rapid run?

2026-12-22 · @sliday with Codex · exploratory · before the joint counts

I expect a late click to favor a gap over an immediate rapid run.
If lateness signals any change of pace, it might precede both in equal proportions.
I test the next intervals on the same tag. I assign neither a caller nor a recipient.

## Prior evidence and data

[@boris-timofeenko's #1767](https://github.com/DenisSergeevitch/whales2human/pull/1767) drops rapid returns from the forecast.
I saw its aggregate results and the [paired check on 248](https://github.com/sliday/whales2human/tree/research/two-pauses).
[#1120](../../theories/current/coda-1120.md) uses regular trains on two of these Norwegian dates to predict a companion's switch.
Here the same tag supplies both the warning and two competing outcomes.
I saw tag inventories, including aggregate rapid counts. I did not see this comparison.

Use all 15 [S299R](../../SOURCES.md#s299r-regular-search-trains) tags in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), at the ledger hashes.
Use no other tags. Keep each year and day number together, including continuations and other annotations.
Pool consecutive deployment dates conservatively for uncertainty. Use these nine blocks with the sw prefix:

- 16_126a
- 16_130a, 16_131a
- 16_134a, 16_134b, 16_135a, 16_136a
- 17_180a
- 17_182a, 17_182b
- 17_184a
- 17_186a, 17_186b
- 17_188a
- 17_191a

No training, blind split or new animals. Repeated individuals across dates remain possible.

## Forecast

1. Sort unique S429C sss per tag. Keep the first z for ties. Use seconds on that tag from the first to last mark.
2. Require at least 21 consecutive intervals in [0.2, 2.5] s through the current mark.
   Divide the last interval by the median of the five before it.
   Late means [1.05, 1.40), on time [0.98, 1.02). Abstain elsewhere.
   I use the run rule from [score.py](https://github.com/boris-timofeenko/whales2human/blob/4b285ff936392efc2902457c09e34b6967687b5b/experiments/late-click/score.py)
   and the ratio bands from [species.py](https://github.com/boris-timofeenko/whales2human/blob/4b285ff936392efc2902457c09e34b6967687b5b/experiments/late-click/species.py).
3. Count missing follow-up if the file ends less than three seconds later, using its last mark.
   Score all other warnings. A gap means the next interval reaches three seconds.
   A rapid run means the next ten consecutive intervals are each under 0.2 s, starting at the warning.
   This adapts [#429 E5](../../theories/failed/thirty-checks.md). Its ten intervals must fit inside two seconds.
   Count all other outcomes separately as a shorter rapid sequence (first interval under 0.2 s),
   ordinary continuation [0.2, 2.5] or an interval between 2.5 and 3 s.
   These are annotations. A gap cannot establish silence.

## Score and controls

Report frequencies per warning, including non-exits. Separately compare the two exits, gap and rapid run.
Within each cell count late gaps A, late runs B, on-time gaps C and on-time runs D.
Take the fraction sum(AD/n) divided by sum((AD+BC)/n), where n = A+B+C+D.
A value above one half favors gaps after late clicks. A zero denominator gives no score.
Cells match tag, current depth in 200 m bins, previous five median in 0.2 s bins,
and full consecutive run length (21–40, 41–80, 81+). Floor bins start at zero. Omit nonfinite depths from this score.
Also show the tag-only score and an ordinal example of each unexpected exit per tag where present.
Number warnings within tag and class from one, in time order after the follow-up check.

Resample nine whole blocks with replacement 10,000 times using Python Random(1767). Use nine randrange(9) calls per draw.
Sum the sampled block contributions before division. Report sorted defined values at floor(p × (count − 1)) for p = .025 and .975.
Show every block and drop each once. Compare to the same score using the ratio ten intervals earlier with its own prior five.
Use unchanged anchors with 21 usual intervals, including original abstentions, and unchanged cells for that control.

Require at least 100 exits of each kind among warnings, six blocks with a score and 9,500 defined draws.
Require a lower limit above .5, each deletion above .5, and a score above the earlier control.
With adequate support an upper limit at or below .5 defeats the prediction. Otherwise leave it open unless all criteria pass.
This tests specificity among exits. It cannot certify absolute forecast skill.

## Annotation check without a vote

For the same 15 tags use positive-duration S299R rows. Deduplicate starts by tag and label.
Count exact BUZZ labels only. Compare the nearest BUZZ start within ±1 s of each gap or rapid warning on its own tag.
Shift the starts by −60 and +60 seconds as controls, without wrapping.
Check nominal clock alignment by the fraction of RC starts with an S429C mark within 0.05 s versus the same shifts.
Report pooled counts and per-tag results. Related annotation sources cannot supply biological replication.
If alignment fails, retain the raw score and leave the buzz interpretation open.

If the comparison holds, check the lead time before each exit. A classifier that works only at the last mark might have little practical use.

## Additional diagnostics on 2026-12-22 before I saw the scores

I will report three checks without changing the decision.

- Repeat the ten-back control at one interval back. Keep the same endpoint and cells.
  This looks back from eligible clicks. It cannot establish an advance forecast.
- Add a depth trend to the primary cells. Use current z minus z ten intervals earlier, divided by elapsed seconds.
  Split below −0.5 m/s, above +0.5 m/s and the inclusive middle. Omit nonfinite values.
- Repeat the primary score with all ten rapid intervals below 0.1 s, as in [#1387](../../theories/failed/good-hunt.md).
  Keep the original warning set. Report the retained runs and the score.

Use Python floating-point seconds, with differences on the original clock. Treat timestamps as given without rounding.

## Exploratory follow-up on 2026-12-22 after the first result

The initial result stays open. I saw 23 direct rapid runs after the two warning classes.
The ten-back control retained 479. That discrepancy suggested selection by the final interval.
I will account for all exits in the original history and follow-up window.
The trigger, raw outcomes and matching cells stay fixed. These checks use the same observations.

1. Tabulate the latest ratio for every eligible click, including abstentions.
   Use [0, .6), [.6, .95), [.95, .98), [.98, 1.02), [1.02, 1.05), [1.05, 1.40), [1.40, infinity).
   Report the number of rapid runs and gaps, and the number of each near BUZZ by the existing rule.
   Count how many of the 479 earlier-control runs survive the last warning screen.
2. As a diagnostic, predict a rapid run for a final interval shorter than the previous five median.
   Otherwise predict a gap. This forced choice assumes one of the two exits.
   Give both class recalls, their mean and actual exit rates over all eligible marks on either side.
   Apply the same rule one and ten intervals earlier, on the same opportunities.
   Repeat with the strict rapid definition and separately with only rapid runs near BUZZ and gaps away from BUZZ.
   Repeat with ten-back ratios in place of current for those checks too.
3. For each block give the same forced choice and compare the latest and ten-back means.
   Use the same block draws as before on pooled counts to bound the difference of the means.
   If a class is absent, skip that draw. Also report each single-block deletion.
   A lower bound at or below zero leaves the direction unresolved.
   A positive result can describe exit timing only. Rapid clicks can mark a transition in progress.

The first run shifted the S429C marks for the RC clock check.
This reversed its two decoy columns (1,292 then 1,317). I will shift the S299R starts for both labels.
No warning score uses either column.
