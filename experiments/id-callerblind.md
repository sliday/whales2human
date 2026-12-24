# Reranking survives date omissions but depends on label 5560

[Plan](id-callerblind-plan.md) · [gallery support](id-callerblind-folds.csv)
· [decisions](id-callerblind-decisions.csv) · [date and ID omissions](id-callerblind-summary.csv)
· [component checks](id-callerblind-counts.txt)

Replayed all 449 chronological #2221 decisions and verified scores and
winners against #2215's witnesses through the original reranking code.
No cross-date component was found. The remaining limitation is label
provenance and very uneven support, not a demonstrated copy crossing the
training split.

## Which labels are independent?

The [#1011 provenance table](s07-join-audit/README.md) lists the 362
44.1 kHz mono source crops as 2005 boat recordings. The [#1395 join](id-waveform.md)
used acoustic pattern matching to the S01 catalogue, followed by
a restriction to 231 labelled clips. This does not assign a caller
from the tag host. [Gero, Whitehead and Rendell](https://pmc.ncbi.nlm.nih.gov/articles/PMC4736920/)
describe a combination of photographic evidence and acoustic size.
[Pulse spacing](id-pulse.md) can therefore contribute to both attribution
and verification. No per-clip independent emitter confirmation was
verified here. Zero rows can be certified as independent source truth
from these tables. A catalogue ID also cannot establish the date of
an animal's first biological appearance.

#2141 and #2144 have 172 and 173 components respectively. The #2144
clock uses stricter crop alignment and allows paths through unlabelled
crops. Neither partitions a component across dates. No repeated 40-value
feature vector was found. Keeping only clips isolated among labelled
crops in both graphs leaves 126 on nine dates and removes every crop
touching a shared anchor. This is stronger than removing repeated
windows only, cleaning just the direct classifier, or filtering only
test queries. It cannot rule out partial acoustic reuse below both
detection criteria, correlated contexts, or unobserved label selection.

## Same queries, stricter fits

Keep 76 of the original 144 natural queries. One of the twelve natural
absences survives (5130 on Feb 1). Every original fold remained trainable
and every retained query kept its enrollment status. Refit the weighted
verifier and the pair classifier on strictly earlier isolated crops.

| Natural rule | Original fit on retained queries | Both fits isolated |
|---|---:|---:|
| Forced first / 75 enrolled |44|45|
| Forced direct / 75 enrolled |52|52|
| Original .80 hits / issued |28/31|26/28|
| Require direct agreement hits / issued |27/28|26/27|

The forced net gain of seven survived each evaluation-day omission
(range +2 to +8). Dropping queries with ID 5560 changed 34 hits to
33. Among 5560 queries alone there were eleven repairs and three
losses. Leave-one-ID summaries drop outcomes only. Training is unchanged.
At .80 with agreement 25 hits came from 5703 on Feb 18 and one from
5561 on Feb 17. The only natural absence received a false assignment.
The #2215 monotone ceiling optimizes after viewing the labels and is
not an independently calibrated policy. No ceiling was retuned here.

## Mask selection

The original 13 masks were exactly the prior labels also present on
the query day. This uses future membership to design a targeted stress
test, without showing outcome leakage into ranking. On the surviving
157 trials the isolated agreement rule retained 26 enrolled hits,
one wrong enrolled name, 4/75 hidden and 1/1 naturally absent errors.
Removing each other available historical name adds 21 masks with 216
trials but no actual hidden targets. These extra masks yield 81 hits
among 213 enrolled, two wrong enrolled and two of three absent calls.
All three absences repeat one clip. Adding these trials to a false
acceptance denominator would misstate the challenge.

## Replay

Credit Sharma et al. S01 and Paradise et al. / DSWP S07. Use the
[#2221 experiments](https://github.com/alitsvin/whales2human/tree/5fc3ec22f841bd774ed29ae34ca6d55ccd98e638/experiments)
and its pinned inputs for id_runoffmask.py. Also put id-runoffmask-decisions.csv
from that revision and [#2144 anchors](https://github.com/alitsvin/whales2human/blob/5147a3601437b1c708afe6a9a44d919919b4a486/experiments/id-sharedmarks-anchors.csv)
in ../inputs. Use the #2221 environment with scikit-learn 1.7.2.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_callerblind.py ../inputs experiments > experiments/id-callerblind-counts.txt
```
