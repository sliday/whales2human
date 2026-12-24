# Day-end photographs improve forced choice but lose 47 gated hits

[Plan b26552d35](id-sightfilter-plan.md) · [Code](id_sightfilter.py) · [Date, unit, type and name](id-sightfilter-cells.csv) · [Totals and equal-date rates](id-sightfilter-summary.csv)

On 2,676 named [S01](../SOURCES.md#s01-dominica-dialogues) calls
from 30 IDs on 56 dates the fixed-radius photo filter removes
**42 errors at the cost of 47 correct answers**. It fails the
planned count criterion. With equal date weights, hits fall from
7.46% to 6.03% of queries and errors from 6.04% to 4.36%.
The photo list retains more hits than size-matched random thinning
(107.12 expected hits, 5.72% by date).

| Roster | Forced right / wrong | Fixed #2333 right / wrong | Recomputed right / wrong |
|---|---:|---:|---:|
| Full | 898 / 1360 | 164 / 247 | 164 / 247 |
| Photo intersection | 1064 / 1168 | 117 / 205 | 144 / 233 |
| Random expected | 812.20 / 1419.80 | 107.12 / 203.02 | 126.09 / 250.49 |

All 47 lost hits occur where filtering leaves a singleton and
the two-candidate rule forces abstention. Of 1,943 competitive
queries, 1,700 retain competition. In the 731 where names are
removed but competition survives, forced hits rise from 282 to
403 vs 243.54 random. The fixed gate retains all 29 correct and
17 of 22 wrong answers. Enlarging radii adds 27 correct and 28
wrong. No query names were used to restore lost candidates.

## Coverage and open names

* The positive non-M [S1663B](../SOURCES.md#s1663b-dominica-photographs)
  list covers every named test date and contains the recorded ID
  on 2,673 calls. Only 5981 on March 30, 2010 is absent (three J
  1+1+3 calls). Of 1,610 previously enrolled queries 1,607 retain
  their name vs 1,297.54 expected at random.
* The other 1,066 named calls lack an earlier matching template.
  The fixed gate makes 180 wrong offers before filtering, 157 after
  and 154.27 in expectation under random thinning. Recomputing radii
  gives 161 errors. After 2010 across known and open labels the
  fixed filter keeps four hits and 150 errors on 1,168 calls.
* On another 5,169 eligible calls without unambiguous four-digit
  labels the fixed gate issues 390, then 318 suggestions. Accuracy
  is unresolved. Empty photo intersections always abstain.

Daily templates average strictly earlier daily means of interval
shares in the supplied unit/type/count. The random comparison
enumerates all subsets of the observed retained size in each
gallery, yielding marginal expected counts. The summary fields
initial and competitive refer to full and filtered support.

**Circularity is a serious risk.** Day-end lists from Konrad and
colleagues can include sightings after the call. Historical labels
from the Dominica Sperm Whale Project can themselves rely on
photographed presence plus acoustic evidence. Almost complete
agreement with those labels cannot verify a source independently
or establish a prospective name cue. The result conditions on
supplied unit, type and availability of a name.

[Prior photographs](id-sightprior.md) use the latest strictly earlier sighting day with a previously known unit member. Forced hits fall from 898 to 856 even though date-balanced accuracy rises from 36.18% to 39.37%. The fixed gate gives 87 correct and 67 wrong. Of 180 avoided errors, 176 come from abstaining with fewer than two candidates.

[Day-end veto](id-sightveto.md) cancels an already selected name if absent from the photographs. It retains 164 hits and 219 errors, including 171 errors on queries without a template. A size-matched random veto retains 130.62 hits and 219.10 errors in expectation.

[Equal-size historical rosters](id-sightcalendar.md) separate photo frequency from recency. Selecting by prior photo frequency scores 41.01% by date versus 39.37% with the latest prior list. Pooled hits instead favor the latest list, 856 to 843.

[Veto with prior photographs](id-sightpastveto.md) retains 116 correct and 115 wrong names versus 100.02 and 148.22 under random veto. On calls with missing templates the error rate averaged over dates is higher than random, 7.29% versus 6.64%.

## Replay

From the repository root use Python 3.11 with openpyxl. Provide Sharma et al. and DSWP's [S01](../SOURCES.md#s01-dominica-dialogues) at `../inputs/S01/DominicaCodas.csv` and the [S1663B](../SOURCES.md#s1663b-dominica-photographs) workbook from Konrad et al. at `../inputs/independentset/photo.xlsx`. The script checks both hashes. It regenerates the two CSV tables. Check with `git diff --exit-code -- 'experiments/id-sightfilter-*.csv'` after running.

Run `python3 -IB experiments/id_sightfilter.py ../inputs`.
