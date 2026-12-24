# A fixed gallery costs hits under the distance gate

The [planned](id-audioprovenance-plan.md) stability test fails. With January 23 enrollment frozen, distance accepts fewer hidden labels than median probability in aggregate, at a cost of 9–25 correct answers across four variants. Raw full loses 1–13 hits on every evaluation-date omission and 1–17 on every calibration-date omission. Raw profile even accepts four more hidden labels after dropping February 17 from evaluation.

All 253 available slots match audioprior (150 known, 103 hidden across 103 clips and four dates). January 26 has no earlier calibration and adds 18 refusals per variant outside this table. Entries count hits / wrong known / false hidden / refusals on common support.

| January bank | Probability median | Nearest score median | Probability ≥ .90 |
|---|---|---|---|
| Raw full |76 / 15 / 58 / 104|67 / 13 / 37 / 136|31 / 3 / 21 / 198|
| Purge full |78 / 14 / 63 / 98|63 / 13 / 40 / 137|31 / 3 / 21 / 198|
| Raw profile |87 / 20 / 66 / 80|62 / 14 / 59 / 118|28 / 2 / 33 / 190|
| Purge profile |87 / 21 / 70 / 75|62 / 13 / 61 / 117|25 / 2 / 29 / 197|

Compared with rolling enrollment in audioprior, freezing changes 39–64 forced winners per variant. Raw full distance falls from 88 hits to 67 while false hidden decisions fall from 40 to 37. Freezing also removes later classes such as 5130 from fitting and from eligible known calibration. The contrast cannot isolate scaling drift. Acceptance rates differ and masks reuse clips.

## Chronology check

Using all 362 mono dates from the [S07 join](s07-join-audit/clip-rows.csv), all 116 frozen pcmshort edges lie within dates. This covers bridges outside the 231 labelled clips. Rebuilding the graph strictly before each of seven forecast dates gives exactly the same prior connected sets and purge across four masks. Zero training changes imply zero decision changes from the graph restriction alone. For January enrollment, direct plus indirect removals by hidden label are 11+0 (5560), 17+2 (5561), 8+1 (5703), 6+0 (5727). Only 97, 141 and 62 require transitive paths.

The mask is stipulated in advance for each hypothetical run. Test labels define evaluation slots and outcomes. Only after scoring a whole date do labels determine its eligibility for later calibration, including the component exclusion. This assumes prompt annotation and correct date linkage. It does not validate real caller identity or rule out other dependence. A stronger next check needs independent enrollment and repeated calibration dates with unchanged class support.

## Local replay

[Code](id_audioprovenance.py) · [Graph by mask](id-audioprovenance-graph.csv) · [Forecasts](id-audioprovenance-forecasts.csv) · [Slot decisions](id-audioprovenance-slots.csv) · [Common support](id-audioprovenance-common.csv) · [Day and omission results](id-audioprovenance-summary.csv). Inputs are pinned by digest from [pcmshort 99ebd0950](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv), audioprior a9edfdd74 and audioindependence 6f8401570.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioprovenance.py ../inputs ../inputs/id-pcmshort-all.csv experiments/id-audioprior-slots.csv experiments/id-audioindependence-components.csv
```
