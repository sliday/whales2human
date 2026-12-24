# Historical ranges stop three natural substitutions but miss hidden names

Requiring both lags to lie inside the respective past ranges
blocks all three natural substitutions. With one historical name
hidden it still accepts **3/20 wrong pairs** using full history
and **2/20** using unmixed history. The tests reuse selected clips
and the three natural cases all lack 5130 on February 1.

[Plan](id-audioguardrejectpair-plan.md) · [Template limits](id-audioguardrejectpair-galleries.csv) · [Pair audit](id-audioguardrejectpair-pairs.csv) · [Counts and omissions](id-audioguardrejectpair-summary.csv)

## Fixed assignments

Entries for 13 unmasked tests give correct / incorrect rosters.
Withholding accounts for the remaining cases. The last three
columns count wrong rosters after one name is removed, with
20 repeated challenges per row.

| Query and history | Base | Range | Exact | Hidden base | Hidden range | Hidden exact |
|---|---|---|---|---:|---:|---:|
| Blind, full |8/3|6/0|1/0|10|3|0|
| Blind, unmixed |10/3|7/0|0/0|13|2|0|
| Marked, full |8/4|7/0|1/0|11|2|0|
| Marked, unmixed |9/4|7/0|0/0|13|1|0|

For blind full history the gate removes five decisions and leaves
two pre-existing roster ties. Assigned matches fall from 40 to 23,
including loss of 12 marks from the valid halves of wrong pairs.
Unmixed matches fall from 59 to 35. Exact template equality gives
seven and zero marks respectively. A fractional template can never
equal an integer lag. No rounding or second assignment is used.

## Dates and dependence

On February 1 the proposed 5561 substitutes peak at 139–140
against a component range of 147–151. February 2 retains its one
correct pair only with full history. On February 3 both history
screens preserve five of seven correct pairs. February 7 gives
two roster ties before gating with full history and two correct
pairs with unmixed history. Both false substitutions after hiding
5560 on that date survive either history screen. The third full
history error occurs on February 2 after hiding 5561.

Removing January 23 from training creates another missing-name
case on February 2. Full history then accepts a false 5560 for
5561 and seven correct rosters. Unmixed retains only two correct
rosters. Across individual history omissions, full history retains
5–8 correct blind rosters and unmixed 2–7. The three original
missing cases can also lose gallery support. The planned robustness
criterion fails. Absence of issued errors is sensitive to support.

The marked control supplies the target groups themselves. It
preserves seven complete pairs under the range rule on both
screens, versus zero and one blind. Some hidden-name errors
still pass even with this localization advantage. Marked groups
can reuse waveform samples. This diagnostic cannot establish
independent voices. Testing transfer needs new dates with both
known and missing names in comparable galleries.

## Replay

[Code](id_audioguardrejectpair.py) verifies baseline decisions
against audioguardopen 0f97aa486 and checks that gates only remove
answers. Additional local studies are audioguardpartition b80deac60,
audioguardassign 92351bd77, audioguarddual fc5950989,
audioguardduplicate f278ebda7 and audiopeakcut e169736df.
Credit to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardrejectpair.py ../inputs
```
