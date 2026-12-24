# Eight dual-credit links affect the late 5R1 roster

[Plan 87b086c3e](id-pairlabels-plan.md) · [Code](id_pairlabels.py) · [Audit](id-pairlabels.txt) · [Day and ID](id-pairlabels-days.csv) · [Gate results](id-pairlabels-summary.csv) · [One-view sensitivity](id-pairlabels-oneview.csv)

Of 511 post-2010 [S01](../SOURCES.md#s01-dominica-dialogues) 5R1 rows, 267 lack an ID. Sixty-four have a repeated day/gap key, including 20 unnamed and 44 named. Removing all unnamed rows and those 44 leaves pairnovel's **200 calls on ten dates**. All have a positive [S19A](../SOURCES.md#s19a-retagged-deployment) focal flag, role 1, corresponding IDN and matching timing within 1 ms. Both copies of S19A are byte-identical. Both [S58B](../SOURCES.md#s58b-spectral-labels) tables agree on positive focal credit and type. Names agree for 195. Five have blank spectral names, all ID 6052 in S01. No placeholder 9999 enters the 200.

## Linked observations

Reusing [#768 and #1424](id-retag.md), require reciprocal unique matches with at least four clicks, all gaps within 2 ms and a neighboring clock-consistent link. Of 200, 152 have no supported second view and 32 have a complementary focal flag. **Sixteen have competing focal names in eight likely shared events.** Five links join 5759 and 6052 on April 29, 2014, two join 5151 and 5560 on March 31, 2015 and one joins 5726 and 5759 on April 1, 2015. The five blank names are among these. Eleven conflicting rows still have internally consistent release metadata. The wider [#1057](shortlist.py) gap-only screen flags 26 including the 16. It can match unrelated calls.

## Effect on the gate

Counts are right / wrong catalogue suggestions. The remainder are withheld. Frozen rows retain original earlier templates. Refits remove excluded late records from all later histories and retain the original pre-2011 gallery.

| Retained panel | Calls | Frozen local | Refit local | Frozen global | Refit global |
|---|---:|---:|---:|---:|---:|
| Original |200|3 / 5|3 / 5|1 / 16|1 / 16|
| Named metadata agreement |195|3 / 5|7 / 5|1 / 16|3 / 17|
| Also exclude dual credit |184|3 / 4|8 / 3|1 / 16|1 / 16|
| Agreement without any supported link |152|3 / 4|5 / 2|1 / 13|1 / 12|
| Agreement without wider disputes |174|3 / 4|8 / 3|1 / 13|1 / 15|
| Neither links nor wider disputes |142|3 / 4|8 / 3|1 / 10|1 / 10|

Only one original local error, a 5151 query, lies on a dual-credit link. No original global errors do. Removing both ends changes access to earlier names. On the 184 retained calls missing templates increase from 101 to 121 with refitting.

**Post hoc one-view check.** Enumerate all 256 ways to retain one label and its timing per double-credit event. Among 192 retained calls frozen local results are 3 right and 4–5 wrong, global 1 and 16. After refitting, local results span 3–10 right and 3–12 wrong, global 1–5 and 15–23. These are separate extrema. No assignment has been preferred or treated as equally probable.

As in sourceledger and sourceconflict, deployment names can persist on nonfocal calls. Timing links are candidates, agreement can reflect reused annotations, and no emitter is independently verified here. No conflict rate from other events was applied. A conclusive check requires independently localized and identified sources for these actual calls.

Replay with the included pairnovel script. Supply both S19A CSVs (retagged.csv and dswp-2014-2016-retagged-maor-2025.csv) and S58B/codamd.csv and S58B/codasp.csv under ../inputs.

```sh
python3 -IB experiments/id_pairlabels.py ../inputs experiments/id_pairnovel.py | diff - experiments/id-pairlabels.txt
git diff --exit-code -- 'experiments/id-pairlabels-*.csv'
```
