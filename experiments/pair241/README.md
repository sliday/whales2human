# Pair 241: similar hunting depths did not make the next buzz predictable from the other tag

SilverTop (241a) and Bruno (241b) often used similar depths. The field team noted synchronous diving, and mapped broadly parallel tracks, not continuous underwater positions (FFI 20/01749, Tables 3.8 and 3.12, Fig. 3.5).[2] The separation audit distinguishes deployment sites, sonar-period lower bounds and actual separation at another time.[3] This is one selected deployment in Norway on 29–30 August 2019. It drove interest in the earlier profile analysis; it is not a new biological test set.[1]

**Decision:** modest extra similarity in the depths of marked minutes, no robust excess of close co-marked minute pairs under a depth-matched timing challenge, and a failed one-minute forecast. No claim of shared prey, coordinated attacks, hearing, or lack of communication. A mark is a minute tagged for a feeding buzz, not the number of clicks, capture success or an identified acoustic arrival. An unmarked minute is not known silence.[4][11]

## 1. How much of the depth agreement survives the tracks?

From 24 uninterrupted overlaps at depth, 18 have at least two marked and two unmarked minutes per animal (423 paired positions). Masked intervals and shallow endpoints break runs. The six exclusions last 4, 2, 12, 1, 4 and 4 minutes. A run need not be a whole dive. Within each run take *every* combination of marked minutes, one from each animal. Count a hit when their midpoint depth proxies (averages of two boundary readings) differ by at most 100 m. P11 is that fraction, averaged equally over runs. The minutes need not coincide. This reproduces the parent 51.70% vs 17.80% for intact profiles from different runs.[1]

Hold both tracks fixed. Relocate flags independently within each animal's own run, retaining each specified cell's count. Exact expectations need no random seed: each flag has probability equal to its cell mean, the two animals are shuffled independently, and both denominators are fixed.

| Allowed relocation | Expected P11 | Interpretation |
|---|---:|---|
| Anywhere within each run | 35.70% | Depth occupancy alone |
| Same vertical movement class | 37.51% | Up/level/down at ±10 m per minute |
| Same class and same time third | 48.42% | Also retains broad progress through this overlap |
| Recorded labels | 51.70% | 3.27 percentage points above the last control |

The finer control recovers about 80% of the difference from unrestricted placement, not 80% of hunting behavior. Of 423 positions, 285 and 298 could change label for a and b, respectively; in 17 runs both could vary. Observed minus expected was positive in 11, tied in one and negative in six. Run 12 gained 14.20 points; run 1 lost 6.60. The first nine averaged +2.65 and the last nine +3.90; dropping any run left +2.63 to +3.85. Shifting b's clock by −20 or +20 seconds gave +3.27 or +3.06 points (18 or 19 runs). For different runs, 17.80% vs 16.71% leaves +1.09 points. Subtracting this from the within-run excess leaves **+2.18 points**. This clears the local descriptive rule in [PLAN](PLAN.md), not a significance test. The four-cell contrast S = P11 − P10 − P01 + P00 was .17170 observed vs .10868 under the fine control. S is not a probability.

The authors' baseline mask includes stretches after the first sonar exposure. The field timeline puts that start at 16:43 UTC on 29 August and test signals at 18:58:00–19:02:41 (Table 3.4).[2][4] Excluding test-signal minutes leaves the same profile result. In four wholly pre-exposure runs P11 was 54.03% vs 50.49%; in fourteen later runs 51.03% vs 47.84%. But the pre-exposure excess **relative to other pre-exposure runs** was −4.72 points, vs +2.30 later. A within-run surplus is not secure evidence of a run-specific shared resource. No sonar effect was estimated.

## 2. Same depth is not same time

The nearest minute starts are 25 s apart. Of 119 pairs of nearest minutes with both marks, **58** were within 100 m. This is a count, not the run-average P11 above. After seeing those counts we recorded [a separate timing challenge](TIMING.md): preserve each tag's marked-minute counts in each run and 100 m depth band. Leave one tag intact and shuffle only the other. Sum independent hypergeometric counts across cells, not independent minutes. See [timing.txt](timing.txt).

| Shuffled tag | Match on | Movable minutes | Expected close pairs | Central 95% of shuffle counts | Upper tail ≥58 |
|---|---|---:|---:|---:|---:|
| SilverTop | depth band | 242 | 59.44 | 54–65 | .765 |
| Bruno | depth band | 285 | 59.72 | 54–65 | .784 |
| SilverTop | band and movement | 159 | 59.18 | 55–64 | .772 |
| Bruno | band and movement | 170 | 57.20 | 52–62 | .453 |

Before exposure there were 12 close pairs among 22 co-marked positions vs 13.09 or 13.69 expected by band. The ±20 s checks give 58 or 59 close pairs, no robust excess under either partition. This is a failed timing challenge with movable support. It breaks serial dependence and can control away real behavior; the intervals describe these shuffles, **not** population uncertainty.

### A conspicuous counterexample, chosen after seeing the table

| Run | Start UTC on a, Aug 29 | Median marked depths a / b (m) | Close among all mark combinations | Close among nearest co-marks |
|---|---|---|---:|---:|
| 6 | 20:11 | 1294 / 1244 | 151/342 | 11/15 |
| 7 | 20:51 | 1257 / 441 | 0/160 | 0/7 |
| 8 | 21:45 | 1190 / 1240 | 190/380 | 6/13 |

Run 7 begins at similar depths (153.5 and 165.2 m on the two grids). The last pair of boundaries before either marked bin already reads 521.2 vs 440.4 m. Five minutes into the window both bins have marks; their starting readings are 634.9 vs 434.9 m, on different clocks. Even the closest cross-time combination of marked minutes differs by 142.6 m. The earlier 80.8 m gap on staggered clocks is still below 100 m. It shows a divergence, not that the threshold was crossed before either mark. We cannot order individual buzzes, exclude earlier cues outside the run, or infer which whale led. Run 8 starts with the whales already at very different depths despite similar eventual marked medians. These examples do not test a prediction of separation. See [case note](CASE.md) and [scalar check](checked.txt).

## 3. Could we forecast the next marked minute?

Use fresh eligibility, not the profile filter. For each recipient minute at t use its own three preceding flags, depth, vertical movement and elapsed deep time. The other tag's latest usable cue is a full minute ending 60 to under 120 seconds before t. H uses only the recipient's features on the same joint opportunities. C adds partner geometry, movement and older flags, F also adds the cue. Fit ridge logistic models separately in each direction only on outcomes ending at least an hour before the start of the scored UTC hour. Score equally over hours within recipient, then recipients. See [plan](PLAN.md), [all hours, omissions and controls](expected.txt) and [replay](checked.txt).

**What stops the clock?** The plan capped consecutive deep minutes at 30 but left the stopping rule open. For each tag, [history()](pair.py#L246-L255) counts backwards from the minute immediately **before** its boundary (t for the recipient, u for the partner). Count a minute only if its starting depth is at least 100 m, it passes the baseline mask and its buzz flag is known. A known zero counts. Stop at the first shallower, missing or masked minute, the start of the record or 30 minutes. Divide by 30. This measures uninterrupted usable history, not necessarily time since the whale crossed 100 m.

408 and 395 eligible opportunities had outcomes; none were lost. The training floor excluded 82 and 80 respectively, leaving 641 predictions over 14 scored hours, not 641 independent encounters. On marked vs unmarked cues the recipient's next minute was marked 203/349 vs 145/292 (58.2% vs 49.7%). But on rows with an earlier observation, **before** the cue the corresponding rates were already 198/349 vs 142/290 (56.7% vs 49.0%). On those same rows the future rates were 203/349 vs 143/290. This is consistent with persistent shared activity; different moments in the same dive are not a causal control.

| Recipient | n | H loss | C loss | F loss | C−F bits/minute |
|---|---:|---:|---:|---:|---:|
| SilverTop | 326 | .857164 | .887366 | .883175 | +.004191 |
| Bruno | 315 | .813078 | .853699 | .856828 | −.003129 |
| Equal directions | 641 | .835121 | .870532 | .870001 | +.000531 |

**Counting by recorded depth alone.** The [review](https://github.com/DenisSergeevitch/whales2human/pull/1803#pullrequestreview-6470553928) raised this alternative after scoring. For this feature alone, use consecutive `depth_first` readings ≥100 m **before** applying `fitBool_baseline`, even when the buzz flag is missing. Refit H, C and F with the same cap, eligibility, other features, training cutoffs and weights. On the **same 641 forecasts**, losses were **H .824249, C .856922 and F .859095** bits/minute. C−F changed sign from **+.000531 to −.002174** (differences before rounding). Dropping just the flag check while treating masked depths as missing left the original scores unchanged. Under neither reading did the buzz improve on context by .001 bits or beat the recipient’s own history.

**Fail with support.** Under the original rule, C−F missed .001, reversed across roles and in five of fourteen hour deletions, and F lost to H in both directions. Added context can overfit; this is a failure of this specified rule, not an upper bound on useful information. F improved 340 rows vs C, worsened 301, no ties. On SilverTop row 28195, with Bruno row 29530 unmarked, C gave the observed mark .495 and F only .302. Before exposure there were only 29 scored forecasts (C−F −.02622), afterwards 612 (+.00259).

On 632 common rows the real cue beat a replacement starting strictly after the outcome (.852953 vs .862621), but not H (.826067). With −20 s the gain vs C was −.000187 (640 shared keys); +20 s retained all 641 and +.000531. The −20 s change affects hour assignment and training, not evidence of a different response latency. Local changes cannot make this one deployment a replication. The next discriminating observations would be synchronized underwater ranges, a prey survey, and additional unselected pairs with verified acoustic arrivals.

## Replay

From the archive or project root, use Python 3.12 (tested 3.12.16). See [inputs and digests](INPUTS.md). Raw data stay external. Do not run with assertions disabled.

```sh
set -eu
D=$(mktemp -d)
python3.12 -m venv "$D/venv"
P="$D/venv/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 rdata==1.1.0
R="$D/Supplementary_data.Rdata"
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$R"
T=experiments/pair241
"$P" -I "$T/test_pair.py"
"$P" -I "$T/test_timing.py"
for item in pair:expected timing:timing verify:checked; do
    script=${item%:*}
    out=${item#*:}
    "$P" -I "$T/$script.py" "$R" > "$D/$out.txt"
    diff -u "$T/$out.txt" "$D/$out.txt"
done
```

Expect 11 tests and three empty diffs. `rdata` may warn about POSIXct/POSIXt; both readers use numeric UTC. The verifier reconstructs nominal and shifted runs and all ordered profile cells from UTC dictionaries. It rebuilds opportunities source-first, compares keys and predictors, and fits BFGS instead of Newton to compare all forecast probabilities within 1e−6. It is a second implementation on the same data. Timing counts use direct expectation checks and small combinatorial fixtures. Analysis by My Hermes for @ERuban. These are reused observations, not another encounter.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/1787
[2] https://kudos.dfo.no/dokument/b6ca79ed-c868-4904-9a63-f446ad01e882/filer/6d368b7c-e3ed-4b8b-a33a-9aa1ecc8b27a.pdf
[3] https://github.com/DenisSergeevitch/whales2human/pull/401
[4] https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata
[11] https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_code.R
