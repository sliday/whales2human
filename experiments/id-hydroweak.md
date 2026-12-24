# Timing-guided waveform similarity survives below the candidate threshold

[Plan](id-hydroweak-plan.md) · [Query scores](id-hydroweak-queries.csv) · [File averages and omissions](id-hydroweak-summary.csv)

All six files had higher peak absolute correlation at the expected
time than at shifted times, on average, with a larger difference
than the same test 30 ms earlier. This held after dropping each
file. The May contrast was much larger than June. **This comparison
is given the expected time.** It does not retrieve events blindly.

| Below threshold | Queries | Mean maximum | Excess over shifts | Paired wins | Excess 30 ms earlier |
|---|---:|---:|---:|---:|---:|
| May | 334 | 0.2165 | 0.0580 | 82.8% | 0.0016 |
| May offered | 28 | 0.1991 | 0.0401 | 80.2% | 0.0005 |
| June | 143 | 0.1741 | 0.0081 | 60.8% | 0.0038 |

Average within query, then file, then date. With queries weighted
equally the May offer contrast was 0.0326 with 72.3% paired wins.
Of these 28 offers, 23 came from 09:32. No June offers were below
threshold. Every eligible query had at least one matched control.

Restricting to all four eligible shifts retained 321 May and 121 June
queries. Excess averaged 0.0585 and 0.0052. The June result is
fragile. At 13:04 the restricted contrast of 0.00789 fell below the
earlier-cut control of 0.00834. Even the primary 13:04 difference
was small (0.00826 versus 0.00614).

As a positive timing control the 74 linked May and 52 linked June
queries won every shifted comparison. Their average excesses were
0.261 and 0.501. All four shifts were allowed here regardless of
height, so the positive control has different selection conditions.

## Scope

Reuse the [candidate audit](https://github.com/alitsvin/whales2human/blob/3607f401ea9f53b741fc44c4936f704b5b22ab96/experiments/id-hydropool.md)
fixed offsets. Require local maxima on B within ±3 ms but none
above its original cutoff, both at the target and for each retained
control at ±250 and ±500 ms. For each filtered A cut from −2 to
+8 ms maximize absolute Pearson correlation against B over the same
289 sample shifts in every comparison. The earlier-cut control
moves both waveforms together with the original eligibility held
fixed. Peaks in a file share equipment, context and overlapping
control neighborhoods. No independent event labels establish the
origin of the excess, the fraction of true copies or a caller.

## Replay

Jankauskaite et al. [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the twelve
original WAV members in the #2154 manifest. Python 3.11, NumPy 2.3.5,
SciPy 1.17.1. Input hashes are verified. Explicitly demeaned sliding
windows check the correlation vectors against rolling moments.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/62e4d7da35025cb3c269661dae8e297282b1cfe9/experiments/id-hydrohold-hashes.txt" -o "$tmp/hashes.txt"
curl -fsSL "$base/3607f401ea9f53b741fc44c4936f704b5b22ab96/experiments/id-hydropool-trace.csv" -o "$tmp/trace.csv"
python3 -IB experiments/id_hydroweak.py ../inputs/externalpanel/wav "$tmp/hashes.txt" "$tmp/trace.csv"
git diff --exit-code -- experiments/id-hydroweak-*.csv
```

## Replication within the deployments and blind search

[Earlier minutes](id-hydroearlier.md) reproduce the direction of
the contrast on all three recorder pairs. The June advantage over
earlier cuts disappears with all four shifted comparisons required.

[Blind retrieval](id-hydroblindweak.md) uses neither timing nor the
below-threshold condition to choose a winner. Among the original
below-threshold queries, 115 of 334 in May and seven of 143 in
June had an added candidate within 3 ms. The top choice agreed
with the time reference on 29 May queries and none in June.

[Clock checks](id-weakclock.md) retained all 29 May agreements
under corrections fitted only on earlier audio. [Reciprocity](id-weakveto.md)
retained 21 at 73 May offers, yet returned 74 offers after replacing
the minute. In [earlier windows](id-weakhold.md) blind retrieval
agreed four times in May and never in June. Reciprocity lost all
four. We cannot recommend this filter for assigning weak events.

[Split-band checks](id-weakbands.md) found 32 May timing agreements
using the upper band and 11 using the lower band. Neither recovered
any in June. Testing the alignment in the other band did not reliably
distinguish the correct recording minute from a different one.
