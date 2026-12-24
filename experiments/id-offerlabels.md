# No detected dual credit behind the March 2 errors

On March 2, 2015 all 333 screened S01 calls carry ID 5586, absent from every eligible historical gallery. The full #2333 rule proposes 5719 on 36 calls and 5720 on 102. Removing disputed training pairs changes **zero** offers because neither prespecified screen detects such a pair in this history. This does not resolve source attribution.

## Where the templates come from

| Type | 5719 on Feb 5, 2009 | 5719 on Apr 16, 2014 | 5720 on Apr 16, 2014 | Queries | Offers 5719 / 5720 |
|---|---:|---:|---:|---:|---:|
| 1+1+3 |15|9|9|270|36 / 100|
| 5R1 |0|7|12|40|0 / 2|
| Other |0|3|7|23|0 / 0|

The 2014 templates conflate identity and recording. All 19 calls for 5719 come from sw106b and all 28 for 5720 from sw106a, four REC values each. S19A positive focal role 1, ID, date, unit, count and timing agree with S01 wherever checked on these rows. Both S58B releases carry the same positive focal names and agree on type ignoring case. S19A ELKI2name is empty here. The 15 earlier calls lack S19A coverage. No repeated day/gap tuples removed otherwise eligible records in these cells.

Post hoc, even before the S01 screen the 105 sw106a and 68 sw106b S19A rows yield zero cross-tag candidates with at least four clicks and every gap within 2 ms. Neither reciprocal links with clock support nor the separate wider double-focal check finds a disputed training event. There is no one-endpoint assignment to enumerate. Different tag start times and incomplete coverage limit this check. On March 2 only sw061b is represented. All 333 queries have the same internal metadata agreement as the 2014 rows. Concordant releases can copy labels. Neither a recording tag nor a missing second view verifies an emitter.

## Refitting and dependence

All three pair-based exclusions reproduce every original decision. Requiring metadata coverage instead removes the entire 2009 contribution, half the original daily weight for 5719 on 1+1+3. This increases false offers from 138 to 148 (38 for 5719 and 110 for 5720). Five disappear and fifteen appear, all on 1+1+3, with no direct switches. Removing the union gives the same answer. This is sensitivity to earlier history, without evidence those earlier labels were wrong.

The 138 errors come from 25 of 33 same-tag clusters formed by successive query onsets at most 30 seconds apart. Equal-cluster error rates are 36.21% full and 39.91% without 2009. Omitting one cluster gives 34.74–37.35% and 38.43–41.16%. There is one test date and one novel catalogue ID. No independent encounter count follows from this clustering.

Unlike #2510's paired assignment, the true name cannot be offered here. [Id-cepstrum](id-cepstrum.md) checked rejection on stereo excerpts of this deployment, with nominal focal agreement on a different subset. Channels share events. Pairlabels [audit](https://github.com/alitsvin/whales2human/blob/17b439ad8264634723ced57b8de92d801190aba3/experiments/id-pairlabels.md) examined late 5R1 conflicts elsewhere. No conflict rate has been transferred to this date.

[Plan](id-offerlabels-plan.md) · [Code](id_offerlabels.py) · [Derived audit by row locator](id-offerlabels-audit.csv) · [Refits](id-offerlabels-summary.csv) · [Individual offers](id-offerlabels-predictions.csv) · [Checks](id-offerlabels.txt)

Replay from this worktree with local S01, S19A and S58B, plus the repository's pulse_portability.py and shortlist.py in experiments.

```sh
python3 -IB experiments/id_offerlabels.py ../inputs | diff - experiments/id-offerlabels.txt
git diff --exit-code -- 'experiments/id-offerlabels-*.csv'
```
