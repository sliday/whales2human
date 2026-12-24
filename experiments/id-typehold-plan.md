# Does removing a query's coda type change verification beyond a matched deletion?

Exploratory on the reused [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
single-name exclusions. #1414 and #1544 tested adults within one type.
Here remove a type from the entire remaining gallery and model fit.
Use the supplied type only to construct stress folds, never as input
to verification. Baseline outcomes known. Only support inspected.

## Availability before scores

Hold out each entire test date as in #1538, including future dates
in training. Keep the four remaining names. Starting with 190 missing
and 393 dependent enrolled queries across 15 exclusion folds, omit
32 and 62 queries with NOISE codes. Removing 1+1+3 eliminates a name
(5130 has only that type), costing 81 and 174. Another 40 and 9
already lack the requested type. [Support](id-typehold-support.txt)
leaves 37 missing and 148 enrolled trials with some control variation.
The strict comparison below has only 23 missing and 58 enrolled.
No generalization to the dominant type or real absent animals.

## Comparisons

Reproduce the #2144 block_base verifier and check every original
decision. Remove whole #2141 PCM components touching a retained example
of the query type in training. For each removed component delete a
different component with the same date and exact multiset of retained
names including multiplicities. Primary requires all removed components
replaceable by untouched components, sampled without replacement per
cell. Secondary on all 37/148 delete as many untouched components as
possible then fill the balance from the targeted ones. Report separately
as partial control where overlap is forced. Use 32 draws per date,
omitted name and type in sorted order, default_rng(2144), sorted cells
and component pools, shared between feature sets. Controls use no scores
or query outcomes. Average over draws, never count as additional data.

Refit with unchanged unique top .80 rule. Compare full features against
pulse profile and peak alone (x9–39). Report intact baseline, targeted
and matched on identical cases, with false missing issues, known right,
wrong and withheld, per date and omitted name. Drop each date's results
in turn. Repeat strict eligibility after first purging all training
components containing omitted-name audio, still requiring the original
candidate names. Use a fresh RNG with the same seed. No retuning.
Require >=5 percentage points loss of known hits on strict full versus
matched and positive loss after each date omission and in the purged
rerun to support dependence on type. Report all failures. The shared
clips, repeated masks and small number of dates limit interpretation.
