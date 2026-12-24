## T-1709 year-only date sensitivity for clan speed

Including the indivisible 1992 block moves the speed estimate less than the largest matched exact-day omission under both formulas. The last- and first-gap shifts exceed their corresponding controls by less than 0.00033. The gap measures remain descriptive under the unchanged [frozen plan and dated clarification](date-resolution-plan.md).

[Review 6488402037](https://github.com/DenisSergeevitch/whales2human/pull/1959#pullrequestreview-6488402037) identified omissions in the first report. This correction supplies the planned gap measures, additive clan contributions and centered era cells. Speed is the log of mean ICI. Each gap measure is the log of the respective end gap divided by the mean of the other gaps, as in [the parent implementation](rivals.py). The pooled cosine flattens shared clan points across unequal-length pairs after per-length centering. The plan-literal estimate averages Pearson correlations over length pairs with at least four shared clans.

Both date arms use the same six common clans and 42 ordered unequal-length pairs. Exact dates yield 866 eligible day-length-clan cells. Including the coarse SH block yields 868, with five four-click and four six-click calls in the added cells. The 720 one-sided clan-label permutations are descriptive.

### Full scores and matched day controls

| Measure | Estimand | Arm | Score | Null mean | Null 95th percentile | p |
| --- | --- | --- | --- | --- | --- | --- |
| Speed | Pooled cosine | Exact dates | 0.71869622 | -0.00031393 | 0.57558406 | 0.00416667 |
| Speed | Pooled cosine | Include 1992 | 0.71741670 | -0.00033004 | 0.57222917 | 0.00416667 |
| Speed | Mean Pearson r | Exact dates | 0.68406498 | -0.00000000 | 0.58450432 | 0.01805556 |
| Speed | Mean Pearson r | Include 1992 | 0.68296198 | +0.00000000 | 0.58409589 | 0.01805556 |
| Last gap | Pooled cosine | Exact dates | 0.49511304 | +0.00073273 | 0.53946561 | 0.07777778 |
| Last gap | Pooled cosine | Include 1992 | 0.49620740 | +0.00071981 | 0.54408058 | 0.08055556 |
| Last gap | Mean Pearson r | Exact dates | 0.50921883 | -0.00000000 | 0.54596661 | 0.07916667 |
| Last gap | Mean Pearson r | Include 1992 | 0.51071151 | -0.00000000 | 0.54809268 | 0.07916667 |
| First gap | Pooled cosine | Exact dates | 0.40490163 | -0.00010695 | 0.42305517 | 0.06944444 |
| First gap | Pooled cosine | Include 1992 | 0.40578581 | -0.00010805 | 0.42322842 | 0.06944444 |
| First gap | Mean Pearson r | Exact dates | 0.42370786 | +0.00000000 | 0.43519955 | 0.06111111 |
| First gap | Mean Pearson r | Include 1992 | 0.42483319 | -0.00000000 | 0.43468508 | 0.06250000 |

The three controls omit early SH days with 15, 15 and 18 otherwise-valid calls and 1, 3 and 2 qualifying cells in replay order. Each change is against the exact-date baseline for its own measure and estimand.

| Measure | Estimand | Include 1992 | Omit day 1 | Omit day 2 | Omit day 3 | Max absolute omission |
| --- | --- | --- | --- | --- | --- | --- |
| Speed | Pooled cosine | -0.00127952 | +0.00073530 | -0.00336725 | -0.00041281 | 0.00336725 |
| Speed | Mean Pearson r | -0.00110301 | +0.00067020 | -0.00322247 | -0.00037280 | 0.00322247 |
| Last gap | Pooled cosine | +0.00109436 | +0.00005388 | +0.00099949 | +0.00108595 | 0.00108595 |
| Last gap | Mean Pearson r | +0.00149269 | -0.00012520 | +0.00103887 | +0.00132656 | 0.00132656 |
| First gap | Pooled cosine | +0.00088419 | -0.00000838 | +0.00005730 | +0.00060864 | 0.00060864 |
| First gap | Mean Pearson r | +0.00112533 | -0.00000278 | +0.00015162 | +0.00079820 | 0.00079820 |

### Clan contributions and deletion checks

Each contribution sums the clan's cross-products over available length pairs. The pooled estimator divides by the shared global norm. The Pearson estimator first centers and normalizes within each supported pair and then divides by the number of supported pairs. Unrounded clan contributions sum to the full statistic. Clan deletion recomputes era centering and both scores. The last two columns compare including 1992 to exact dates after removing the named clan.

| Measure | Clan | Pooled exact | Pooled +1992 | Pearson exact | Pearson +1992 | Pooled change after deletion | Pearson change after deletion |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Speed | FP | +0.07906408 | +0.07863016 | +0.07053603 | +0.07015903 | -0.00187893 | -0.00160869 |
| Speed | PALI | +0.06354026 | +0.06421923 | +0.04731278 | +0.04784326 | -0.00108835 | -0.00075940 |
| Speed | REG | +0.01969124 | +0.01951400 | +0.02796984 | +0.02784013 | -0.00169496 | -0.00192080 |
| Speed | RI | +0.33719801 | +0.33850157 | +0.35358662 | +0.35462477 | -0.00327877 | -0.00295402 |
| Speed | SH | +0.01099137 | +0.00958434 | +0.01918793 | +0.01800094 | +0.00000000 | +0.00000000 |
| Speed | SI | +0.20821126 | +0.20696741 | +0.16547177 | +0.16449385 | -0.00053344 | -0.00044468 |
| Last gap | FP | +0.13759496 | +0.13703670 | +0.11369280 | +0.11312320 | +0.00138427 | +0.00145219 |
| Last gap | PALI | +0.02421582 | +0.02494060 | +0.03588868 | +0.03676107 | +0.00002898 | +0.00007319 |
| Last gap | REG | +0.16130326 | +0.16176322 | +0.17220806 | +0.17261733 | +0.00160723 | +0.00446713 |
| Last gap | RI | +0.06943814 | +0.06839518 | +0.08499874 | +0.08425234 | +0.00314746 | +0.00426135 |
| Last gap | SH | +0.01854469 | +0.01943903 | +0.01338226 | +0.01437451 | +0.00000000 | +0.00000000 |
| Last gap | SI | +0.08401617 | +0.08463268 | +0.08904829 | +0.08958308 | +0.00075015 | +0.00271881 |
| First gap | FP | +0.05112214 | +0.05105695 | +0.04438501 | +0.04438133 | +0.00110963 | +0.00105856 |
| First gap | PALI | -0.01008757 | -0.00990298 | -0.01153852 | -0.01144741 | +0.00050323 | +0.00058671 |
| First gap | REG | +0.30027861 | +0.30128723 | +0.32656451 | +0.32862437 | -0.00053979 | -0.00783373 |
| First gap | RI | +0.10196736 | +0.10159352 | +0.10546865 | +0.10421703 | +0.00240623 | +0.00630826 |
| First gap | SH | -0.02280211 | -0.02275189 | -0.02376990 | -0.02361447 | +0.00000000 | +0.00000000 |
| First gap | SI | -0.01557680 | -0.01549701 | -0.01740188 | -0.01732766 | +0.00075602 | +0.00204717 |

### Clan-by-era cell values

The ordered entries represent lengths 4 through 10 after averaging day cells equally and centering each length across the common clans with that cell, within its era. A dash marks an unavailable cell. The late values are identical under both date rules.

| Measure | Clan | Early, exact dates | Early, include 1992 | Late, both rules |
| --- | --- | --- | --- | --- |
| Speed | FP | +0.250055, +0.304996, +0.394316, +0.244641, +0.371086, —, — | +0.248186, +0.304996, +0.386336, +0.244641, +0.371086, —, — | +0.056198, +0.341451, +0.425448, +0.463115, +0.234562, -0.062549, +0.082454 |
| Speed | PALI | +0.087420, -0.222807, -0.525642, -0.375854, —, —, — | +0.085551, -0.222807, -0.533622, -0.375854, —, —, — | +0.103086, -0.160316, -0.286360, -0.327334, -0.234678, -0.401429, -0.491947 |
| Speed | REG | -0.070554, +0.047390, +0.266344, +0.264397, +0.152737, +0.321828, +0.354357 | -0.072423, +0.047390, +0.258364, +0.264397, +0.152737, +0.321828, +0.354357 | -0.131342, +0.038022, +0.065877, +0.101847, +0.086298, +0.168233, +0.165635 |
| Speed | RI | -0.576843, -0.490360, -0.378612, -0.576298, -0.634519, -0.135857, -0.229559 | -0.578712, -0.490360, -0.386592, -0.576298, -0.634519, -0.135857, -0.229559 | -0.467732, -0.387435, -0.441377, -0.497999, -0.540349, -0.415704, -0.433566 |
| Speed | SH | -0.047168, +0.057687, -0.051970, +0.057551, -0.109337, -0.134075, -0.125347 | -0.037824, +0.057687, -0.012069, +0.057551, -0.109337, -0.134075, -0.125347 | -0.075869, -0.245636, -0.141153, -0.098903, -0.050261, -0.063809, -0.151548 |
| Speed | SI | +0.357090, +0.303095, +0.295563, +0.385563, +0.220033, -0.051895, +0.000548 | +0.355222, +0.303095, +0.287583, +0.385563, +0.220033, -0.051895, +0.000548 | +0.515659, +0.413913, +0.377566, +0.359273, +0.504428, +0.775258, +0.828972 |
| Last gap | FP | -0.027459, +0.582574, +0.400729, +0.427548, +0.438635, —, — | -0.025755, +0.582574, +0.390715, +0.427548, +0.438635, —, — | +0.203063, +0.389087, +0.409080, +0.289033, +0.061234, +0.402811, +0.104210 |
| Last gap | PALI | -0.267414, +0.148518, +0.070184, -0.371233, —, —, — | -0.265710, +0.148518, +0.060170, -0.371233, —, —, — | -0.630304, -0.161532, -0.256667, -0.552322, -0.305915, -0.101228, +0.023631 |
| Last gap | REG | -0.083682, -0.466809, -0.393980, -0.334996, -0.438572, -0.401895, -0.327617 | -0.081978, -0.466809, -0.403995, -0.334996, -0.438572, -0.401895, -0.327617 | +0.016434, -0.419413, -0.419900, -0.198810, -0.057995, -0.438832, -0.119635 |
| Last gap | RI | +0.223936, -0.005713, +0.101929, +0.239416, +0.090132, -0.023452, -0.063784 | +0.225641, -0.005713, +0.091915, +0.239416, +0.090132, -0.023452, -0.063784 | +0.553847, +0.505970, +0.465519, +0.402271, +0.448362, +0.444287, +0.235171 |
| Last gap | SH | +0.084103, +0.043693, -0.013949, +0.225509, +0.152224, +0.667576, +0.571379 | +0.075582, +0.043693, +0.036122, +0.225509, +0.152224, +0.667576, +0.571379 | -0.016362, -0.120974, -0.069413, +0.202382, +0.032889, +0.109025, +0.227691 |
| Last gap | SI | +0.070515, -0.302264, -0.164913, -0.186244, -0.242419, -0.242229, -0.179978 | +0.072220, -0.302264, -0.174927, -0.186244, -0.242419, -0.242229, -0.179978 | -0.126679, -0.193139, -0.128619, -0.142555, -0.178575, -0.416063, -0.471069 |
| First gap | FP | +0.056636, -0.524620, -0.169757, -0.405994, -0.464700, —, — | +0.053631, -0.524620, -0.161561, -0.405994, -0.464700, —, — | -0.221969, -0.308962, -0.152742, -0.098335, +0.251776, -0.133790, -0.014908 |
| First gap | PALI | +0.166559, -0.327524, -0.150934, +0.024735, —, —, — | +0.163554, -0.327524, -0.142738, +0.024735, —, —, — | +0.321920, +0.057252, -0.024315, +0.197352, +0.084529, -0.118420, -0.033391 |
| First gap | REG | +0.203192, +0.441638, +0.318588, +0.323177, +0.509219, +0.646345, +0.566229 | +0.200187, +0.441638, +0.326784, +0.323177, +0.509219, +0.646345, +0.566229 | +0.153933, +0.407509, +0.444856, +0.222450, +0.052556, +0.543493, +0.307459 |
| First gap | RI | -0.391881, +0.231825, +0.067440, +0.066897, -0.065004, -0.589099, -0.427965 | -0.394886, +0.231825, +0.075636, +0.066897, -0.065004, -0.589099, -0.427965 | -0.484063, -0.267641, -0.230175, -0.228986, -0.171339, -0.239507, -0.439852 |
| First gap | SH | +0.004888, +0.047425, +0.180073, -0.011762, -0.133291, -0.426996, -0.564278 | +0.019912, +0.047425, +0.139093, -0.011762, -0.133291, -0.426996, -0.564278 | +0.184992, +0.193039, +0.234464, -0.055260, -0.003338, -0.147276, -0.208756 |
| First gap | SI | -0.039394, +0.131257, -0.245409, +0.002948, +0.153776, +0.369749, +0.426014 | -0.042399, +0.131257, -0.237213, +0.002948, +0.153776, +0.369749, +0.426014 | +0.045187, -0.081197, -0.272087, -0.037222, -0.214184, +0.095500, +0.389448 |

### Replay and scope

Run from the repository root against the hash-pinned S02 v2 CSV. The standard-library scorer prints aggregate JSON, including full deletion scores and centered cells. The independent NumPy/pandas recount matched all 742 fields, including both estimands, null summaries, controls, cell values and contributions, with absolute tolerance 1e-10 for floating-point values.

```sh
python -I -X utf8 experiments/accent/date-resolution.py PATH_TO_PINNED_S02_V2.csv
python -I -X utf8 experiments/accent/date-resolution-check.py PATH_TO_PINNED_S02_V2.csv
```

This is an exploratory sensitivity on reused [S02](../../SOURCES.md#s02-pacific-codas). Only aggregate results are reported. The [theory report](../../theories/failed/s02-date-resolution.md) records the speed conclusion and the scope.
