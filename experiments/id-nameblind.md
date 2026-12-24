# Removing the candidate-pair hint lost four of fourteen successful orders

[Plan](id-nameblind-plan.md) · [Code](id_nameblind.py) · [Decisions](id-nameblind-decisions.csv) · [Groups and omissions](id-nameblind-summary.csv)

**Only ten of twenty seconds received both correct names.** With
the correct groups and both candidate names supplied, [#2296](https://github.com/alitsvin/whales2human/blob/18896737a9c2e9066acfad9892dd17a129085af2/experiments/id-nameref.md)
had 14 unique successes and six ties. On those exact groups and
marks, searching all prior names changed three successes to wrong
pairs and one to a refusal. Two previous ties became wrong pairs
and four remained refusals. Four of the five wrong pairs retained
one correct label. None simply reversed the two names.

| Earlier gallery | Labels available | Trials | Exact | Wrong | One correct among wrong | Refused | Equal-component wrong rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Intact |5|20|10|5|4|5|22.22%|
| First removed |4|20|0|10|7|10|47.22%|
| Second removed |4|20|0|12|9|8|61.11%|
| Single removals combined |4|40|0|22|16|18|54.17%|
| Both removed |3|20|0|9|0|11|41.67%|

All refusals were tied minima. Intact precision among issued pairs
was 10/15 and exact coverage was 55.56% by component. First and
second refer to the first selected mark of each group. The masks
repeat the queries, with 18 components across 20 seconds.

| February 2005 | Intact exact / issued / trials | Single false / trials | Both false / trials |
|---|---:|---:|---:|
| 2 |2 / 2 / 2|2 / 4|2 / 2|
| 3 |7 / 10 / 14|13 / 28|3 / 14|
| 7 |1 / 2 / 3|5 / 6|3 / 3|
| 17 |0 / 1 / 1|2 / 2|1 / 1|

On 5560/5561 the intact result was 7/14, on 5130/5561 it was 2/2,
and on 5560/5727 it was 1/4. Dropping February 3 left three exact
and two wrong on six intact trials. Both-name deletion then yielded
six wrong pairs in six trials. No date omission eliminated errors.

## Method and limits

Keep the supplied anonymous groups and #2296 first two isolated
marks per group. Compare all ordered distinct name pairs at minimum
summed absolute difference from the two observed lags, refusing
any tie. No distance cutoff. Each earlier gallery label uses the
median of component medians of #1399 clip lags. Remove clips with
repeated windows and all components touching a masked name. The
support field records label / component count / date count. The
plan compares exactly the same observations before and after the
hint, distinct from [#2173](https://github.com/DenisSergeevitch/whales2human/pull/2173)
with seven-mark windows and a radius gate. The labels can depend
on acoustic evidence. These known examples and artificial masks
cannot validate a caller or real-world unknown-label performance.

## Replay

Use Python 3.11+, NumPy 2.3.5, S07 audio 1–362, and the checked
tables below. The script verifies both original lags and both
candidate-order costs. Independent enumeration of the stored
reference medians reproduced all 80 minima and refusals.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv" -o "$tmp/anchors.csv"
curl -fsSL "$base/18896737a9c2e9066acfad9892dd17a129085af2/experiments/id-nameref-decisions.csv" -o "$tmp/queries.csv"
python3 -IB experiments/id_nameblind.py ../inputs "$tmp/anchors.csv" "$tmp/queries.csv"
git diff --exit-code -- experiments/id-nameblind-*.csv
```

## Could a refusal rule screen the errors?

Two follow-ups used these same decisions after seeing their outcomes.

1. [Retrospective bound](id-nameambiguity.md). A common rule
   monotone in total cost, winning margin and worst residual could
   keep at most eight of ten intact successes while avoiding every
   false pair from the deletion tests.
2. [Earlier dates only](id-namefront.md). Rebuilding the acceptance
   region on prior dates retained five successes and no false pairs.
   Four successes shared one lag pair on one date. None survived
   the strict retrospective exclusion of all repeated lag pairs
   or confidence triples. The fixed radius kept ten correct and two
   wrong intact pairs and gave seven false pairs under single deletions.

Run these in order after the main replay. The observed absence of
errors under heavy refusal does not establish a safe operating point.
