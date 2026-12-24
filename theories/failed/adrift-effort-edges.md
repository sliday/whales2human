# T-397 · ADRIFT effort edges did not show the predicted start-and-stop pattern

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2423](https://github.com/DenisSergeevitch/whales2human/pull/2423) · [Frozen plan](../../experiments/adrift-effort-edges-plan.md)

Regular-click starts were more concentrated than ends at entrances to a run of full recording effort. The exit comparison went in the opposite direction from the prediction. The combined contrast was **+0.02348 net endpoints per edge-hour** (95% interval −0.00845 to +0.06289), below the planned +0.05. The result is inconclusive. It neither establishes the predicted pattern nor rules out the planned effect size.

## The comparison

An effort run is a contiguous series of hours that report full effort. The comparison takes the first or last hour of a run and uses the next two hours inward as its control. All three hours have to lie on one UTC date and avoid logged masks. For each endpoint type subtract the mean per interior hour from the count in the edge hour. At entrances the score is the excess of starts minus the excess of ends. At exits the sign is reversed. A broad local change in recorded activity can raise both rates and cancels to the extent that it affects both equally. Rates average cases within drifter/date/direction, then drifters within date/direction and dates within direction. The primary score gives each direction half the weight.

| Edge | Cases | UTC dates | Starts at edge | Starts per inner hour | Ends at edge | Ends per inner hour | Oriented excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Entrance | 108 | 45 | .09259 | .05463 | .03148 | .05741 | +.06389 |
| Exit | 83 | 32 | .00000 | .00781 | .01042 | .03516 | −.01693 |

The entrance hours contained 12 starts and 4 ends, versus 9 starts and 7 ends across their 216 control hours. The exit hours contained 0 starts and 1 end, versus 1 start and 5 ends across their 166 control hours. At entrances 9 cases favored the prediction, 4 opposed it and 95 tied. At exits 1 favored it, 4 opposed it and 78 tied. Some cases shared drifters, dates or hours.

| Edge | Adjacent effort row | Cases | Oriented excess |
| --- | --- | ---: | ---: |
| Entrance | Incomplete | 68 | +.09896 |
| Entrance | Absent | 40 | +.02000 |
| Exit | Incomplete | 80 | −.01806 |
| Exit | Absent | 3 | .00000 |

There were 191 cases on 87 drifters and 70 UTC dates. The first applicable exclusion removed 8 entrances and 8 exits for short runs, then 15 entrances and 8 exits for crossing midnight, then 7 entrances and 39 exits for logged masks. The dates formed 28 connected groups through shared drifters, of which 12 contributed at least one endpoint (10 at entrances and 6 at exits). That clears the registered support floor. The 10,000 group bootstrap draws all retained both directions. Omitting one date at a time gave +.01663 to +.02847. Omitting one drifter at a time gave +.01642 to +.02979. Both sensitivity ranges are below the planned +.05.

## What the records can establish

The analysis reuses the [NOAA SWFSC ADRIFT 2021–23 annotations](../../SOURCES.md#s441a-adrift-encounters) from [#441](adrift-hours.md). The earlier analysis excluded partial and masked hours to test an hourly slow-click forecast and audited detections missing from the hour grid. This comparison uses full-effort run edges as the exposure and examines regular interval endpoints against local controls. It has no held-out encounters.

The location of incomplete effort inside an hour is unknown, as is coverage in missing rows. A run edge marks the published effort grid. If recording stops partway through the following hour, an annotation ending at that cutoff falls outside the scored last full hour. A weak or negative exit excess in the last full hour is therefore compatible with real truncation. Acoustic conditions, the launch and recovery schedule, and whales moving into or out of detection range can all move endpoints. The annotations may bridge quiet gaps, and they carry no individual caller or recipient identity. To test whether recording actually cuts off a sequence, use recorder on/off timestamps and spectrograms spanning both sides of those timestamps where another receiver supplies continuous coverage.

## Post hoc coverage check

An immediately adjacent partial hour occurred at 80 of 83 scored exits and 68 of 108 scored entrances. Those following partial hours held two marked ends. Those preceding partial hours held six marked starts. All eight endpoints were outside the scored full hours. Separately, eight annotated intervals started before and ended after the first-full-hour entrance boundary. We inspected the same eligible cases and counted endpoints with the original hour conventions. These counts place omitted marks relative to the effort grid. The recorder's exact start and stop times remain unknown. [Owner review](https://github.com/DenisSergeevitch/whales2human/pull/2423#pullrequestreview-6489450751)

## Replay

Use Python 3.11.9 and rdata 1.0.0 with the [three pinned files](../../experiments/adrift-effort-edges-plan.md#inputs-and-eligibility) in an external directory. From the repository root, replace DATA_DIR with that directory.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -X utf8 experiments/adrift_effort_edges.py DATA_DIR
python -I -X utf8 experiments/adrift_effort_edges_check.py DATA_DIR
python -I -X utf8 experiments/adrift_effort_edges_review.py DATA_DIR
```

The [scorer](../../experiments/adrift_effort_edges.py) prints the coverage, rates, group bootstrap interval and verdict. The [independent check](../../experiments/adrift_effort_edges_check.py) builds maximal runs directly and counts endpoints by testing timestamps against each hour. It obtains the same 191 case records and the exact primary contrast `541/23040`. Both print the case SHA-256 `65158c21ea38564ecad225e50c51394489d9fa4581a123a5bb68665d323e5656`. The [post hoc check](../../experiments/adrift_effort_edges_review.py) counts endpoints in the adjacent partial hours and intervals strictly spanning entrance boundaries. The scorer option `--cases FILE` writes the complete local case table, including zeros and misses, for replay. No manual decisions or source rows are needed in the repository.
