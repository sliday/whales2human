# T-2493 · Can spaced photos cover more later companions?

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2493](https://github.com/DenisSergeevitch/whales2human/pull/2493) · [Frozen plan](../../experiments/photo-schedule/plan.md)

**Inconclusive.** Two spaced records covered **2 of 6** companions verified later, and the first two records covered **1 of 6**. Coverage averaged by date was 40% and 20%, respectively. Only five dates in three years qualified, short of the required 12 dates in four years. Both early lists missed the same three positively witnessed companions. Those are counterexamples to treating either early list as exhaustive through the follow-up.

## Comparison and coverage

We replayed the same 30 s early window with two schedules. Both retain the first identified record. One retains the second record, and the other retains the latest record with the same `Part` and `Q` categories as that second record. A later ID counts only if two images of the first whale bracket it within 60 s, inside the following 180 s and in the same date, encounter, cluster and field team. The comparison uses the first qualifying early window per cluster. It conditions on successful catalogue identifications and matches record count and the reported categories. The quality scale lacked local documentation, so no quality ordering was imposed.

| Screening step | Count |
| --- | ---: |
| Input photo-ID records | 25,001 |
| Excluded by clock, group, identity and category, in that order | 10, 1,922, 1,512, 3,433 |
| Further records excluded because their group had a repeated timestamp | 12,925 |
| Distinct early schedules | 202 |
| Windows with enough later timestamps for a bracket | 52 on 40 dates across eight years |
| Windows with a verified later companion of the anchor | 5 on 5 dates across three years, all DAL |

Three companion IDs were missed by both schedules, one was covered by the burst only, two by the spaced schedule only, and none by both. There was no covered companion in four burst windows and three spaced windows. Averaging across verified companions within each window, then equally across dates, gives a difference of +20 percentage points. The descriptive whole-year 95% bootstrap range is 0 to +100 points. Omitting 2005 removes the advantage. All five anchors tie at one evaluable date apiece, making the planned joint deletion empty. With a 30 s witness bracket the date-averaged rates are 25% versus 50% on four dates, and with at least 5 s separation between the two second-shot choices they are 33% versus 67% on three dates. These sensitivity checks retain the same coverage limit.

## What the five windows could cover

The [review check](https://github.com/DenisSergeevitch/whales2human/pull/2493#pullrequestreview-6489920622) counts every eligible record in each scored 30 s window. The `Calves` column gives the workbook's group count on the eligible early rows.

| Date | Early records | Early IDs | Later companions | Burst hits | Spaced hits | Second-record separation (s) | Calves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-04-09 | 5 | 2 | 1 | 0 | 1 | 9 | 2 |
| 2008-03-02 | 5 | 2 | 1 | 0 | 1 | 5 | 1 |
| 2008-03-03 | 3 | 2 | 1 | 1 | 0 | 11 | 1 |
| 2008-04-20 | 3 | 1 | 1 | 0 | 0 | 4 | 1 |
| 2010-02-07 | 3 | 1 | 2 | 0 | 0 | 4 | 4 |

On 20 April 2008 both schedules missed one later companion. On 7 February 2010 both missed two. Every eligible early record in these two windows showed the anchor whale, so no choice among those records could cover another whale. Only the other three windows had second-record choices at least 5 s apart. Coverage in that planned sensitivity was 2/3 for the spaced schedule and 1/3 for the burst schedule. All five groups included calves according to the workbook. The five windows give little evidence about how the schedules would perform in adult-only groups.

**Post hoc timestamp check.** Of 12,925 records in repeated timestamps, 12,562 were in ties where all records identified the same whale. Retaining one record from each such timestamp, with the lexicographically smallest `(Part, Q)` pair and worksheet order for any remaining tie, yielded 433 early windows and nine scored dates. That arbitrary category ordering served only to select a reproducible representative. Retaining the first or last worksheet row instead gave 426 or 427 early windows, each with nine scored dates. All three checks kept ten verified companion opportunities. The spaced and burst schedules covered 2/10 versus 1/10 with category ordering, 3/10 versus 1/10 with the first row, and 2/10 versus 1/10 with the last row. Each variant kept the original exclusion for timestamps with multiple IDs. Nine scored dates still fall short of the registered minimum of twelve.

## Limits

Early attendance can change before the later bracket. Boat follow, surfacing and successful identification also influence the observations. The replay estimates coverage among later witnessed companions under the observed field effort. It cannot establish attendance in the early window, the full roster, acoustic contact or hearing. [T-1645](unit-drift.md) uses yearly unit association and [T-1663](encounter-gap.md) measures how often separate dates share whales. Here the comparison changes only which two records are retained from one early window. The next decisive test needs independent, timestamped visual follows with more verified late brackets, full effort logs and a common acquisition protocol.

## Replay

Use the original [S1645B workbook](../../SOURCES.md#s1645b-dominica-sighting-records) released by Christine M. Konrad, Timothy R. Frasier, Hal Whitehead and Shane Gero from Dominica Sperm Whale Project observations ([Dryad, 2018](https://doi.org/10.5061/dryad.34j84c0), CC0). Both commands check the pinned SHA-256. The first used openpyxl 3.1.5. The independent checker reads the XLSX XML directly, enumerates candidate time triples and gives exact fraction scores. Both recover 202 early windows, 52 with later clock support, five evaluated windows, and coverage cells of 3 neither, 1 burst only, 2 spaced only and 0 both. Direct worksheet checks also verified the timestamps, bracket identities and coverage labels for all six opportunities. Only summaries are published here.

```sh
python -I experiments/photo-schedule/run.py /path/to/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
python -I experiments/photo-schedule/check.py /path/to/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
python -I experiments/photo-schedule/review_check.py /path/to/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
```
