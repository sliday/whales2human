# Requiring robust historical support removes every 5703 hit

[Plan](id-markcoverage-plan.md) · [Past rosters](id-markcoverage-rosters.csv) · [Queries](id-markcoverage-queries.csv) · [Dates and omissions](id-markcoverage-summary.csv) · [Totals](id-markcoverage-results.txt)

**Reject this veto on these folds.** It loses 27 correct natural
calls to prevent one error. On masked trials it loses 27 hits and
prevents no errors. Ranking calls by score or gap gives the same
counts at the same volume within each date and mask.

## Which queries could ever be correct?

Allow a winner only when its earlier records would still cover
two dates after any single PCM component deletion. Components
do not cross dates here. Thus three earlier dates suffice, or
exactly two dates with two or more components on each. The code
also enumerates every deletion to verify the criterion. It never
substitutes another label, changes the rank or refits for this veto.

| Natural query label | Enrolled | True label robust | Correct calls retained |
|---|---:|---:|---:|
| 5130 |4|0|0|
| 5560 |62|45|0|
| 5561 |33|26|3|
| 5703 |27|0|0|
| 5727 |6|6|1|
| Total |132|77|4|

The 12 additional 5130 queries on Feb 1 are newcomers. The four
Feb 2 returns have one past date. Only 5727 is robust for the
29 Feb 1 queries. It receives both remaining false calls, clips
187 and 192. On Feb 2 there are two robust alternatives, yet no
query's own label qualifies. Of 144 natural queries 115 have at
least two eligible candidates, 29 one, and none zero. The actual
first-stage leader qualifies on 83. The Feb 18 5703 label loses
its second date if component 161 is omitted, as in
[mark161](https://github.com/DenisSergeevitch/whales2human/pull/2336).

In 305 masked trials, 123/161 enrolled queries retain their actual
label. The other 144 trials include 132 hidden and 12 naturally
absent labels. There are 276 trials with at least two eligible
names and 29 with one. Counting only single-label historical
components leaves these true-label counts unchanged and reduces
the eligible leader count from 235 to 223. The primary gate calls
remain identical. Shared audio is only one dependency among clips.

## Frozen .80 verifier and direct-pair agreement

| Filter | Natural hits | New errors | Masked hits | New errors in masks | Hidden errors |
|---|---:|---:|---:|---:|---:|
| Original |31|3|38|3|13|
| Two prior dates |31|2|38|3|13|
| Three prior dates |2|0|0|0|2|
| Two daily scores ≥.80 |27|1|32|1|6|
| Robust to one component loss |4|2|11|3|13|
| Only single-label components for support |4|2|11|3|13|
| Equal-volume score |4|2|11|3|13|
| Equal-volume gap |4|2|11|3|13|

No filter in this table issues a wrong enrolled name. Natural
retained hits span Feb 3 (two), Feb 7 and Feb 17 (one each).
Dropping Feb 18 removes the entire hit penalty of the robust
veto. Each matched ranking exchanges one natural query for
another, with identical outcomes, and selects exactly the same
masked queries. There are no boundary ties. Volume matching
uses the observed batch. On .80 alone the robust veto keeps
five hits, two wrong enrolled and two newcomer errors, down
from 32, three and eight. Full details are in the summary.

[Three dates](https://github.com/DenisSergeevitch/whales2human/pull/2142)
and [daily confirmation](https://github.com/DenisSergeevitch/whales2human/pull/2145)
are earlier rules applied here to #2221 calls. Unlike the
[scoring-day veto](https://github.com/DenisSergeevitch/whales2human/pull/2320)
or [component refits](https://github.com/DenisSergeevitch/whales2human/pull/2336)
only the candidate's historical coverage changes for the new veto.
Repeated fits and masks reuse clips. Neither historical support
nor a catalogue match confirms a physical caller.

## Replay

As in [#2221](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoff.md)
at 72e6cb5dc, place id-pcmfolds-edges.csv, id-shortlist-decisions.csv
and id-frontier-witnesses.csv in ../inputs. Use Python 3.11,
NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. The script
checks the released decisions and reconstructs first-stage daily
scores once per historical fold, checking each winner, score and
gap against the original. It reads the direct agreement calls
unchanged.

```sh
PYTHON=python3 sh experiments/id-markcoverage-run.sh | cmp - experiments/id-markcoverage-results.txt
git diff --exit-code -- 'experiments/id-markcoverage-*.csv'
```
