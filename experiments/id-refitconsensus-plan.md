# Does a stable winner under training-day omissions identify safer calls?

Exploratory following [#2215](https://github.com/DenisSergeevitch/whales2human/pull/2215)
on the same chronological probes. #2130 removed reference dates from
a different classifier, #2145 asked for support on individual gallery
days, #2207 removed PCM components or specific positive pairs and
#2210 withheld pairs involving a name. Here remove one earlier date
from pair fitting at a time while always scoring against every original
reference. Keep the original winner throughout.

## Support and refits

Replay #2198 natural and single-mask folds separately, requiring the
same baseline decisions and #2213 score and gap rankings. Keep the
same strictly earlier, PCM-purged gallery per fold. From metadata
alone both February 1 folds lose all refits, including every naturally
absent clip. February 2 has two valid refits in three per fold. Later
folds have four to eight each. Natural absence safety therefore cannot
be tested by refitting. Report every unsupported trial separately.

Refit #2141 feature scaling and balanced cross-day verifier with the
remaining training clips, weighting and total weight as in the original
fit applied to those clips. Require both pair classes. Preserve all
gallery clips, weights and date aggregation including the removed day.
Per omission count names left in training, names still supplying
positive pairs and agreement with the baseline unique winner, ignoring
the .80 threshold in refit votes and counting ties as disagreement.
Report loss of positive support for that winner. No alternative labels.

## Rules and falsification

Primary gate on the unique .80 baseline calls requires at least two
valid refits and unanimous winner agreement among valid refits.
Invalid fits give no evidence. Show the cost of default abstention
on unsupported folds separately. Within each date and mask pool all
statuses. Compare gate calls with the same number of original calls
selected by highest original score or highest top-minus-second gap.
Separately rank all unique winners in supported folds by agreement
fraction then baseline score, compared with score alone and gap alone
at the original .80 volume. Resolve remaining ties by ascending clip,
report ties. These matched comparisons require batches.

Report hits and wrong names on enrolled clips, issues on hidden and
naturally absent clips, abstentions, both precision and hit coverage,
per date and pooled. Count changed selections and repeat omitting each
test date from summaries. Repeat after excluding refits with fewer
than two positive-pair names, still requiring two valid votes.
Require fewer hidden issues with no more wrong enrolled and no fewer
hits than both equal-volume controls on masked folds and after each
date exclusion to call the gate promising. No tuning. Repeated masks,
PCM links, shared histories and overlapping refits preclude independence.
Catalogue annotations provide no source or behavior verification.
