# Does an earlier coda help identify the next caller?

**Too few verified sequences.** Six of eight consecutive eligible pairs changed catalogue label. On the six known targets, averaging costs left three correct. Only when we supplied groups using the answer labels did triples show a substantial gain. No discovery changes.

[Plan 7cd63284b](id-sequence-plan.md) · [All links and date results](id-sequence.txt) · [Independent count](id-sequence-check.txt)

## Recording order

We reused [#1802](https://github.com/DenisSergeevitch/whales2human/pull/1802) and its four-name reference set from 23 January 2005. These are exploratory checks of catalogue agreement. Catalogue assignments can use acoustic evidence. No independent localization, recipient attribution or evidence about behavior. The calendar date cannot establish order. We used [exact shared audio](lead-runs/chain.py) of at least 50 ms to align crops, allowing intervening clips without scores. Each connected set provides its own clock. Matching clocks establishes recording continuity only. Other calls can be missing.

At crop end, take the latest unique earlier eligible start whose last click precedes the target's first, assuming half a second of padding on either side. Use the unique lowest mean #1802 profile cost across the pair. For selective calls retain the current clip's adjusted rank and membership checks and veto disagreement. Masking removes the true name from both choices and from calibration. The unpaired baseline reproduces 72 correct, 11 wrong and 66 masked errors on 137 known clips.

| Previous call rule | Known targets | Single → pooled hits | Selective hits | Masked errors | Absent targets |
|---|---:|---:|---:|---:|---:|
|Nonoverlapping click intervals|6|3 → 3|1 → 1|1 → 1|2|
|Entire crops disjoint|1|1 → 1|0 → 0|0 → 0|0|
|Earlier start and end, overlaps allowed|20|15 → 10|6 → 4|7 → 6|11|

Neither method issued a wrong selective name on these known or absent trials. Five strict known targets came from 3 February and one from 18 February, across four components. Both absences were 5130 on 1 February. Only 8/153 later 2005 targets qualified and 0/13 in 2007. This misses the planned minimum of 30 known across three dates and ten absent. Relaxing order to allow overlapping calls changed labels on 29/31 links. A separate byte search rebuilt all eight strict pairs while excluding every crop ending after the target.

## What if someone already separated the callers?

Like [#1204](id-selective.md), this diagnostic uses privileged grouping. We averaged over all same-label, same-date pair or triple choices with distinct audio components. Future clips can participate. With two calls, forced accuracy averaged across dates rose from 82.87% to 88.76% on 134 eligible targets. For triples the gain remained between 5.09 and 8.12 percentage points when omitting each of seven dates. We then added [two controls](id-sequence-control-plan.md) at 45df2c65d on the same 132 triple-eligible known targets. [Complete results](id-sequence-control.txt).

| Group | Forced accuracy | Selective hits | Wrong names | Masked names |
|---|---:|---:|---:|---:|
|Single|82.71%|54.05%|8.30%|52.75%|
|Any two from that day|78.20%|48.24%|4.79%|47.68%|
|Two nearest acoustic matches|83.06%|54.05%|8.30%|52.75%|
|Two with known matching label|89.67%|52.62%|4.43%|48.51%|

All columns average per-target rates within day then give days equal weight. Wrong and correct selective rates use all targets, with the balance withheld. Nearest uses Euclidean distance on the four per-name costs, recomputed on three when masked. Both companions matched the target label on 107/132 trials, yet total forced hits stayed at 105/132 and masked errors at 64/132. Matching on the same scores can preserve the same mistakes. Even privileged grouping lost selective hits.

No rule named any of the 16 absences from 5130. Of 13 later clips, only 11 from one animal qualified. Nearest preserved 5/11 false names on each channel. Privileged grouping averaged 30.30% false calls versus 45.45% alone. Channels repeat the same events. Overlapping groups, repeated animals and few dates preclude treating these trials as independent. Test grouping by independent receiver directions on continuous recordings before relying on pooling.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0. Python 3.11 from repository root with the derived [clock and score table](id-sequence.csv). Compare stdout to the linked reports.

~~~sh
python3 -IB experiments/id_sequence.py
python3 -IB experiments/id_sequence_control.py
~~~

For regeneration use [S07 audio setup](id-outsiders.md#offline-replay) with 1–362 and 777–816 in ../inputs/S07, NumPy 2.3.5 and SoundFile 0.13.1. The script checks WAV and score hashes. [Parent derivation](https://github.com/alitsvin/whales2human/blob/29d01155a1047489e7403550528a59baa1c81a67/experiments/id-tailgate.md#replay).

~~~sh
git clone --branch id-tailgate https://github.com/alitsvin/whales2human.git ../research-id-tailgate
git -C ../research-id-tailgate checkout 29d01155a1047489e7403550528a59baa1c81a67
python3 -IB experiments/id_sequence.py ../inputs ../research-id-tailgate/experiments
python3 -IB experiments/id_sequence_check.py ../inputs
~~~
