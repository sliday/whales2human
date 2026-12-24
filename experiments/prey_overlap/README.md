# Similar hunting depths do not identify a shared prey patch

Local exploratory follow-up to T-1636 by @ERuban with My Hermes (OpenAI), 23 December 2026. [Plan](PLAN.md) · [Full results](expected.txt) · [Later challenge](SWAP.md) · [Intact-run results](swap.txt) · [Cross-check](checked.txt).

**Comparing different stretches of the same records retained about 80% of the four-pair mean profile score S, but only 25% of the excess depth matches for buzz minutes.** S also rewards matches when neither whale had a marked buzz. Pair 241 accounted for most of the advantage of comparing the same stretch. Neither comparison identifies a shared prey patch. A second test could not establish whether a buzz tells the other whale *where* to hunt.

## Same depths or the same place?

Take all deep stretches when both tags have valid readings. Inside each, compare **every minute on one tag with every minute on the other**, not just simultaneous minutes. A hit means that the two estimated depths are within 100 m. Use the mean of the minute's boundary depths, not a measured click position. A mark is at least one annotated buzz start. We neither count prey nor identify successful captures. The minute tables contain no contemporaneous prey map.[2][3][12]

Of 52 uninterrupted deep overlaps in 2019, 31 met the minimum of two marked and two unmarked minutes per tag. They cover 779 paired minutes but only four deployments. Each deployment gets one vote, and each eligible run within it gets equal weight. A run can be part of a dive. A pair here is a pair of records, not a claim of companionship.

| Mark on first tag | Mark on second | Fraction within 100 m |
|---|---|---:|
| Yes | Yes | 22.65% |
| Yes | No | 10.98% |
| No | Yes | 18.74% |
| No | No | 19.79% |

The marked-marked fraction exceeds the all-minute rate of 18.55% by **4.11 percentage points**. Those are rates, not the prespecified score. The score S adds the two same-status rates and subtracts the mixed rates. It compares how each whale’s marked depths differ from its own unmarked depths. **S = +12.73 points, not a 12.73-point rise in the probability of finding prey.** Shared depths of *unmarked* minutes can also raise S. On 244/245 the marked-marked fraction was just 1.65%, below its all-minute rate by 9.86 points, even though S was positive.

| Deployment | Runs | Minutes | S (points) | S after movement adjustment | S vs other runs¹ | Same minus other |
|---|---:|---:|---:|---:|---:|---:|
| 241a/b | 18 | 423 | +17.17 | +12.01 | +7.87 | +9.30 |
| 244a/245a | 4 | 69 | +2.58 | +2.91 | +1.57 | +1.01 |
| 255b/c | 5 | 120 | +21.13 | +14.29 | +22.25 | −1.12 |
| 259a/b | 4 | 167 | +10.03 | +8.37 | +9.21 | +0.82 |
| **Equal pair mean** | **31 total** | **779 total** | **+12.73** | **+9.40** | **+10.22** | **+2.50** |

¹ The last two columns are a later, exploratory challenge, not part of the original decision. Differences use unrounded values.

**Original decision: a lead for shared vertical profiles.** All four groups had at least two qualifying runs. Both tags had within-phase variation on all 31. Omitting any one group left S between +9.92 and +16.11 points. Centering marks separately within ascending, level and descending minutes left +9.40. Smooth proximity gave +13.50; starting depths alone +11.63. Moving the second clock −20 s changed no 2019 joins; +20 s gave +12.28. In 9,999 draws, no independent within-run circular rotations of the two mark sequences reached the observed S (add-one .0001). This control disrupts the relationship with dive phase; its tail is not a population p-value. The deep overlap and baseline selection are retrospective.

**Stronger rival: persistent profiles.** After seeing the above, I fixed a second comparison before making it. Keep each whale’s marks, depths and movement intact but compare the first whale’s run with every *other* eligible run of the second on that deployment. The [four-pair means](swap.txt) tell different stories depending on what we count:

| Depth matches within 100 m | Same run | Different runs |
|---|---:|---:|
| Profile score S, including unmarked minutes | +12.73 points | +10.22 points |
| Both minutes marked | 22.65% | 13.72% |
| All minute combinations | 18.55% | 12.68% |
| Both marked minus all combinations | +4.11 points | +1.04 points |

About 80% of S remained, but only 25% of the marked-minute excess over all combinations. Differences use unrounded rates. Without 241 the **same-run excess** was just **+0.14 points** (mean of the last `same` column, `P11-all`, for 244, 255 and 259). That is a different quantity from the **same-minus-other advantage in S**, which fell from +2.50 to +0.24 points without 241.

The [later rule](SWAP.md) for same-run specificity narrowly passed and depends on 241. S favored the same run on three pairs. The mean advantage stayed positive after omitting each pair in turn, after adjusting for movement (+2.32 points), and when comparing only with the two circular neighbors (+1.44 points). Of 1,440 joint cyclic offsets, 66 equaled or exceeded the true alignment, including the identity (.0458 against a .05 cutoff). These offsets are not independent observations or a randomized experiment.

On 241 alone, less than half of S remained (+17.17 to +7.87 points). The unadjusted marked-marked rate fell from 51.70% to 17.80%. That pair had the strongest prior evidence of sustained proximity.[16] Time of day, water depth, shared dive geometry or a changing prey layer can all favor the true alignment.

**Replay correction (23 December 2026).** The first local run and its checker both used the archive order 199, 182, 186 for the earlier panel (646/9,999; add-one .0647). Review caught that the plan lists 182, 186, 199. Assigning the same random stream to runs in that order gives 617/9,999 (.0618). Only the earlier panel's simulated tail changes. The observed contrasts, 2019 draws, exact intact-profile comparison and decisions are unchanged.

**Counterexample to inferring proximity.** The earlier three deployments gave S +5.32 points over 11 runs (617/9,999 rotations at least as high; add-one .0618). In 2005, 199 gave −1.71. The two 2017 deployments averaged +8.84; their same-minus-other advantage was +8.37. On 186 alone, S was +11.10, advantage +7.94, although the separate T-401 audit reports reconstructed baseline separations of 40.36–54.13 km, not direct fixes at our minutes.[16] Thus even the stronger comparison does not locate a common patch. Geography is not known well enough to classify every run as near or far. Earlier data are a check, not an untouched replication.

## Does a buzz predict a pursuit at this particular depth?

We reused the original approaches to the other whale’s **earlier depth**, not its current location.[1] At issue time B was already moving toward that depth. A’s reference boundary was 60 to under 120 seconds old. The cue is A’s flag in the minute ending there. Look for a B mark in the next two minutes, then ask if at least one such minute was within 100 m of the reference. This includes new buzzes during ongoing hunts. No claim that B switched from travel to hunting.

| 2019 pooled, not independent trials | A marked | A unmarked |
|---|---:|---:|
| B mark in a minute strictly before A’s cue | 70/110 (63.6%) | 29/131 (22.1%) |
| Any B mark in next two minutes | 92/110 (83.6%) | 44/131 (33.6%) |
| B mark near reference | 78/110 (70.9%) | 37/131 (28.2%) |
| Near among windows with any B mark | 78/92 (84.8%) | 37/44 (84.1%) |

Three more issues lacked depth follow-up (one marked, two unmarked); none of the remaining 241 lacked future flags. The pooled association was already strong before A’s cue. Compare within B, direction, recent activity and projected crossing as specified in the plan. The matched near difference was +39.01 points (+36.10 with nonoverlapping issues), but the four effective matched counts were 38, **1**, **4** and 15. Giving each deployment equal weight makes the singleton influential. Dropping 244/245 gives +18.68 points. Among windows with a B start, the matched difference was −9.17 points (counts 21, 0, 2 and 8). Restricting to future starts is descriptive, not a forecast or a causal adjustment. The earlier 171 approaches gave 5/25 vs 26/146 near, also short of support.

**Secondary decision: inconclusive.** Only two rather than the required three 2019 deployments had five matched units for either depth comparison. On 241a row 27915, following the marked 241b row 29250, both future minutes had buzzes but neither was near the reference (first such miss in tag/time order). The pooled association alone does not isolate targeting, communication, or a signal heard by B.

**What would discriminate:** new simultaneous tags with independent positions and synchronized prey-backscatter measurements spanning both whales before, during and after approach. Compare approaches to the same mapped prey aggregation with approaches at the same depth and dive phase but different aggregations. A broad layer or repeated use at different times need not generate the narrow pattern tested here.

## Reproduce

No new fit or threshold optimization. These dates were previously examined. T-273 and T-442 studied next starts; T-547 addressed within-dive timing.[8][6][7]

T-1401 and T-1566 addressed dive depths.[17][9]

Thanks to @weals-theater for the T-629 eligibility reader and to @antonakulov for the separation audit.[1][16] My Hermes designed and ran both calculations. See [the source manifest](INPUTS.md) for versions, dates, attribution and masks. The local plan predates these scores; the crossed-run check was added after the main result. Neither is a prospective field test.

From the root of the archive or patched repository, set `D` to a new writable absolute directory outside it. Python 3.12.16 was used. Only use trusted files matching the pinned digests; no supplied R code is executed.

```sh
set -e
python3.12 -m venv "$D/venv"
P="$D/venv/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 rdata==1.1.0
mkdir -p "$D/S148M" "$D/S160W"
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/S148M/Manuscript_mtab_etab.Rd"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/S160W/Supplementary_data.Rdata"
T=experiments/prey_overlap
"$P" -I "$T/test_study.py"
"$P" -I "$T/study.py" "$D" > "$D/main.txt"
"$P" -I "$T/swap.py" "$D" > "$D/cross.txt"
"$P" -I "$T/verify.py" "$D" > "$D/check.txt"
diff -u "$T/expected.txt" "$D/main.txt"
diff -u "$T/swap.txt" "$D/cross.txt"
diff -u "$T/checked.txt" "$D/check.txt"
```

Expect ten tests and three empty diffs. POSIXct/POSIXt warnings from rdata refer to reading UTC seconds. `verify.py` separately checks the masked data, depth runs under all three clocks, each scalar profile and the rotation matrices (via FFT), all crossed-run offsets, approach keys, component flags, strata and differences (tolerance 1e−12). It enumerates approaches from A rather than B. Both implementations use the same original archives and rdata library. A computational check is not new biological evidence. Outputs are aggregates; `i:j` are zero-based positions on the sorted tag grids, and the illustrative source locators are R row names.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/1636
[2] https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b
[3] https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata
[6] https://github.com/DenisSergeevitch/whales2human/pull/442
[7] https://github.com/DenisSergeevitch/whales2human/pull/547
[8] https://github.com/DenisSergeevitch/whales2human/pull/273
[9] https://github.com/DenisSergeevitch/whales2human/pull/1566
[12] https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434259/README.txt
[16] https://github.com/DenisSergeevitch/whales2human/pull/401
[17] https://github.com/DenisSergeevitch/whales2human/pull/1401
