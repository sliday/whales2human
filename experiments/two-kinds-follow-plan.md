# Follow-up plan: does the `a` sound itself rise with depth, in whales not used before?

Written after the [first test](two-kinds-plan.md) was scored (undetermined) and before the sound of any whale below was read for this question.

## Where it comes from

In the first test nearly all clicks "in the middle" carried the label `a`. A look at ATWOOD, FORK and PINCHY then suggested that `i` sounds alike at every depth where it occurs, while `a` rises with depth. Their loudest frequency in `a` codas rises by 0.040, 0.090 and 0.085 (natural log) for each unit of ln(1 + z/10), within coda types. The weighted mean is 0.071, about 13% from 10 to 100 m. That was found on those whales, so they cannot confirm it.

[Beguš et al. 2025](https://doi.org/10.1162/OPMI.a.252) give one correlation of depth with the spectral peak (r = .59) over both classes. That can come from more `a` at depth alone. Here the class and the coda type are held fixed.

## Test

**Whales.** Every other wearer in S58B with manual `a` codas and an S06 depth file: TBB (sw119b, sw091a, sw097a), FRUIT (sw106a), JOCASTA (sw114b, sw133a), SAM (sw091b), LAIUS (sw100a, sw134a), SOPH (sw100b) and LADYO (sw115b).

**Codas.** Rules 1 to 4 of the first plan, manual label `a`. Depth z at floor(rate × `TsTo`), with the rate in the file (12.5 a second for sw134a, else 10), below 0 set to 0. x = ln(1 + z/10).

**Sound.** y = mean over the coda's clicks of ln(frequency of the loudest of the 38 columns from 1 to 10 kHz).

**Slope.** Per whale, least squares of y on x with one level for each tag and coda type. S is the sum of squares of x inside those cells. A whale counts if S ≥ 0.5. T is the mean slope weighted by S, no whale above a third of the weight (the rest shared by S). The interval leaves out one whale at a time (t, whales − 1).

| Outcome | Rule |
| --- | --- |
| **Repeats** | lower end above 0, T ≥ 0.036 (half of 0.072), and all whales but at most one above 0 |
| **Does not repeat** | upper end below 0.036 |
| **Undetermined** | anything else |

By depth and labels alone six whales count: JOCASTA (S 20.1), TBB (4.0), SAM (3.3), FRUIT (1.9), SOPH (1.5), LAIUS (1.0). LADYO (0.1) does not.

**Controls on made-up sound.** Real depths, types and order. Noise SD 0.06 with correlation .7 between successive codas of one cell. The three known whales show SDs of 0.03 to 0.07 and correlations of .15 to .75. 2,000 tables each.

| True slope | Whales differ by SD | Repeats | Does not repeat | Undetermined |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0.7% | 31.5% | 67.8% |
| 0 | 0.03 | 1.8% | 24.4% | 73.8% |
| 0.036 | 0.03 | 19.6% | 1.8% | 78.5% |
| 0.072 | 0 | 78.6% | 0.0% | 21.3% |
| 0.072 | 0.03 | 62.0% | 0.1% | 38.0% |

False alarms are rare. A true slope of 0.072 is missed in a fifth to a third of tables.

**Checks after the score.** The same with the frequency centroid. Only codas at 30 m and deeper. Only `1+1+3`. Equal weights. Without each whale. FORK on two other days (sw078a, sw090b). `i` codas where depth varies.

## What this cannot show

Depth, time in the dive and state change together. A rise fits an air sac that shrinks under pressure, but this names no cause. It says nothing about choice or meaning.
