# What do the two old rules predict on the list?

Use the [T-678 plan](../sparring-clock-plan.md) and [decision rules](../sparring_clock.py). The figures left both behavioral questions unresolved. Keep their results visible. We test the H0 times exactly as printed, not the unknown times of sound production. All thresholds in ms unless noted. Use exact decimals or fractions.

## Intake and alignment

Use [pinned](sources.sha256) validated clicks, named by session. Require the row's numeric session to match the file. Allow leading zeros. For the scene, remove the leading word `scene`. Parse the remainder and track as integer-valued numbers. Ignore blank or nonnumeric labels for track selection. Keep every validated row with the required labels even if another field excludes it from automated analysis. Order by `T_H0` (seconds), then line number. Require strict time order within each track. Use only the two strongly assigned scenes from the original plan. Human-corrected tracks are the inputs. No other labels can replace a failed scene.

| Scene | Session | Ali track and count | Daren track and count | PDF page | First tick x, s | Last tick x, s |
| --- | --- | --- | --- | ---: | --- | --- |
| 3 | 081356 | 3, 102 | 4, 95 | 37 | 91.5, 34 | 834.5, 48 |
| 8 | 085452 | 8, 82 | 9, 53 | 16 | 38.5, 0 | 800, 22 |

The [T-130 selection](../sparring-plan.md) requires ≥90% reported clustering recall and ≥60% reported horizontal concordance for each track. In track order 3, 4, 8, 9, Table II gives 95.10, 94.74, 92.68 and 96.08%. Table III gives 64.44, 62.07, 100 and 65.85%, on subsets of 90, 58, 72 and 41 marks. These are properties of the reported tracks. No individual mark qualifies on that basis alone.

Check counts and time origin against [T-137](../sparring_tempo.py). On each page use the single 1946 × 2149 RGB image. At zero-based row 420, columns 964+x, x=35,…,835, solve 38a−51d=r−g and 30a+14d=g−b for each RGB triple. On each profile (a Ali, d Daren) use SciPy find_peaks with height .16, prominence .10 and wlen 5, other settings default. Require the table counts above **before clipping** on both sources. Convert x to time by a straight line through the two ticks. Pair marks in time order within a track. Give signed differences (list minus plot) in columns and the largest absolute difference. Require at least 95% of each track within two columns. Also check ≥95% within one, absolute median ≤½ and absolute difference between medians of first and last thirds <½, using floor(n/3) per end. A miss on this tighter check precludes calling it a precise transfer of panel timing but does not change the list rule. No fitted offset.

Use only the list marks between the ticks inclusive. Require none at the right tick. Report omissions at both ends. Check clips of the plot and list separately. Subtract the left tick and write E for the span in ms. No outside marks in histories, outcomes or controls. A failed required check means stop the forecasts and rotations for that scene. The published detector comparison is separate.

## A. Next track

At 1,500, then every 250 through E−500 inclusive, use each track's last four marks at or before that instant. Require each latest age ≤600 and each of the six gaps in [50,600]. Require the three latest pooled marks to be separated by positive gaps. The reference chooses the earlier of the two projections, last time plus median of the last three gaps, even when overdue. Abstain on a tie. Change to the partner only if the projected winner made the last two clicks and leads by **less than 50**. On the lists a distinct time counts as distinct. Repeat with the original A cutoff as a sensitivity. Both gaps among the three latest pooled marks must then exceed one column strictly, 14,000/743 ms in scene 3 and 44,000/1523 ms in scene 8.

First count changes before knowing winners. Then target the first mark strictly afterward within 500 inclusive. Skip missing or tied winners. Require **at least five scored changes** and at least **five percentage points** gained over the reference across all scored times in each scene. Give both counts correct, including unchanged decisions. Report each change by grid index, first index zero, both forecasts and the winner. Report how often consecutive scored times share at least one history mark. With too few changes neither accuracy decides anything.

## B. A long gap one click after a close pair

Take each track as recipient B. At a B mark t require four previous consecutive gaps all in [50,600] and t≤E−600. The target is 1 when the next B gap exceeds 1.5 times their median (mean of the middle two), else 0. There is no upper bound on the target gap. Censor missing next marks. Probability p=(1+long)/(2+resolved) from all such earlier resolved **own** histories in that scene and direction. Start at ½. Update as soon as the next mark is known, before a new decision. Even histories without a qualifying partner enter this count.

Require an A mark strictly before t, the most recent no more than 600 earlier. Among all such strictly preceding marks, measure the smallest absolute distance from the **previous** B click. Choose the earlier A in a tie. A may follow that previous B click. At distance ≤40 (near) increase p to min(p+.10,1). At ≥80 (far) keep p. Omit the middle. Give counts and long outcomes in every class including no recent partner, by direction. Score mean squared probability error over all resolved near and far cases pooled in each scene. Saving is reference loss minus updated loss.

Rotate the partner by jE/100 modulo E for j=1,…,99. Hold all B histories, probabilities and targets fixed. Apply the same recent and near conditions. Sum savings over both directions at the same j, assigning zero to any history without a near update. Use totals, not means, for this comparison. Require the original total to exceed at least **95 of the 99** totals by more than 10⁻¹². Also require **five near and five far** or more and mean saving **at least .005**, all in each scene.

## Decision

Judge each rule separately. Too few decisions or a required intake failure in either scene leaves that question unresolved. Report any supported miss in the other. Otherwise a missed target in either scene retires that exact rule **for the list**. A full pass supports only the stated comparison. Overlapping histories share outcomes and the baseline already includes earlier near cases. A miss cannot exclude a biological effect of ten points.

Check whether the rotation result changes if only for shifted cues one wraps from the first to the last retained pooled mark. Use the exact difference as period, keep ties after wrapping and use the unwrapped train at zero. Retain the original histories. If only the rotation threshold decides against B and the two spans give different decisions, mark it unresolved. A miss on the saving threshold stands independently. No sensitivity can rescue the original rule.
