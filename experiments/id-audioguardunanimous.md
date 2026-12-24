# Unanimity costs 227 broad hits and retains four unmixed errors

Including every historical threshold alternative leaves exactly the same selective decisions as requiring unanimity only at evaluation. On the broad panel **368 of 595 original issues survive**, across eight of 14 previously answered clips. Slot coverage falls from 33.94% to 20.99%. Neither policy makes a broad catalogue error. The original marked baseline already made none.

| Panel and rule | Slots | Hits | Outsider errors | Refusals | Answered clips | Maximum PCM-disjoint issues |
|---|---:|---:|---:|---:|---:|---:|
| Broad original |1753|595|0|1158|14|11|
| Broad fixed-cut unanimity |1753|368|0|1385|8|8|
| Broad recalibrated unanimity |1753|368|0|1385|8|8|
| Unmixed original |34|11|6|17|5|3|
| Unmixed fixed-cut unanimity |34|11|4|19|5|3|
| Unmixed recalibrated unanimity |34|11|4|19|5|3|

All 227 lost broad hits were on February 3, 2005, including 82 each on queries 235 and 236 and 37 on 243. The 365 retained that day come from clips 216, 218, 237–241. On February 7 clip 278 retains all three hits. The eight distinct answered clips support eight disjoint triples. A maximum of seven belong to February 3.

All unmixed slots occur on February 3. The two withheld errors involve query 235. Queries 241 and 243 retain one false offer each, and 244 retains two. **All four assign 5561 and reuse reference 201**. At most one of these errors is PCM-disjoint, compared with two originally. At most two hits are disjoint under any policy. Including the calibration components drops maximum disjoint issues to one in each panel under every policy.

## Why recalibration gives no extra veto here

The calibrated rule checks whether every admissible assignment issues the same nonempty name. This is a different estimand from audioguardrecal feb924400, where any one assignment could replace the baseline and introduce errors on otherwise withheld slots. Here the original assignment also has to agree. No recalibration removes an issue already unanimous at the fixed threshold. On the separately calibrated unmixed panel, unanimous errors show that stable offers need not be correct.

## Replay

[Plan](id-audioguardunanimous-plan.md) · [Code](id_audioguardunanimous.py) · [Slot decisions](id-audioguardunanimous-slots.csv) · [Clip and date counts](id-audioguardunanimous-summary.csv) · [Disjoint witnesses](id-audioguardunanimous-witness.csv). The duration panel is broad. Each slot uses only the current query, earlier pair, and calibration triples from strictly earlier dates after excluding both reference components. Within history each clip takes one lag across all roles. The code checks that history and current triples share no component, so the exact product of attainable cuts and evaluation assignments is valid. No other query on the same day informs selection. Eligibility and labels remain inherited from the paired study.

Binary set packing permits each PCM component at most once across queries and both references. The stricter history check includes every component contributing to the historical medians. Hits, errors and all issues are maximized separately. No statistical independence or biological identity follows from this constraint.

Use [markambiguity b5058e110](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) (save in `../inputs/`), audiopeakcut e169736df, audiolink 10b8baa60, audioscreen d85428cce and audioguardties bb42491ca locally.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardunanimous.py ../inputs
```
