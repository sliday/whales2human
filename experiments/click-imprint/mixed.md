# Which recorder listed the clicks in a mixed stream?

[T-2648](../../discoveries/click-imprint.md) · @gulldan with OpenAI Codex · 24 December 2026 · exploratory on the five previously used paired dates

**Once the two lists were mixed, rhythm and acceleration recovered the list for 61.86% of marks, against 49.72% when the sensors were shifted.** Acceleration used separately for each mark got just 52.00%. A correct answer means recovering a file label. It can include a click made by a third animal, a copy or an echo.

## What the decoder knew

We took the [original paired data](plan.md#same-five-records-no-reserved-dates), aligned clocks and removed the list labels before choosing any 30-second windows. Times became integer milliseconds on a single clock. The two published lists supplied the times. This task starts with recorded marks, after detection and clock calibration. We did not separate voices from raw audio.

We calibrated both accelerometers on the **same mixed stream** on the other half of their recording. We looked for the shape of a small change around the marks that repeated less often 17 seconds earlier and later. Then we searched for two streams with smoothly changing gaps that also fit those patterns. The [plan](windows-plan.md) specifies the exact tradeoff. The algorithm received no examples of who made a sound and no target number of marks per stream. This retrospective comparison needs the whole window. The recorded device identities become the answer key after sorting.

| Date and pair | Windows | Score / marks | Rhythm with acceleration | Mean at ±17 s | One mark alone | Keep rhythm groups fixed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119a/b | 252 | 17,995 / 28,662 | 62.78% | 49.29% | 51.51% | 59.46% |
| 2015-03-02 · 061b/c | 288 | 19,566 / 30,697 | 63.74% | 51.68% | 52.21% | 61.69% |
| 2015-03-31 · 090a/b | 374 | 19,769 / 37,571 | 52.62% | 49.88% | 50.73% | 52.64% |
| 2015-04-01 · 091a/b | 300 | 21,586 / 29,275 | 73.74% | 48.43% | 54.88% | 71.24% |
| 2015-03-19 · 078a/b | 113 | 6,951 / 12,318 | 56.43% | 49.33% | 50.66% | 54.47% |
| **Pooled counts, equal-date rates** | **1,327** | **85,867 / 138,523** | **61.86%** | **49.72%** | **52.00%** | **59.90%** |

We scored 85,739 marks correctly and 52,528 incorrectly, with 256 coincident marks at half credit. Date advantages ranged from 2.74 to 25.31 percentage points. One of 32 sign flips of whole-date advantages did as well, assuming exchangeability. The five dates can involve [the same animals](../../SOURCES.md#which-recordings-overlap). Marks in a train are strongly dependent. Joining 090 and 091 gives 61.53%. Leaving out each date gives a lead of 8.85–14.49 points over displacements. Removing 091 drops accuracy to 58.89%. Our 60% gate applied to the overall estimate, the omission gate to the lead over displacements.

## Where the sorting breaks down

* **Eligibility.** Of 4,814 whole windows counted from zero, 3 crossed the skip guard, 562 failed wear limits, 10 met pressure flags, 25 crossed the split guard and 1,488 had fewer than 20 marks. This left 2,726 calibration windows. For evaluation, 161 were too short by count, 105 by span, 912 had too few closely spaced marks, and 221 admitted no valid path. All five dates supplied both training halves. On 078 only late windows qualified for testing. The 36 early calibration windows there required no regular train on the second list. That is why this analysis covers a date the original paired forecast could not fully score.
* **Copies and timing.** Removing the 47 windows with a five-mark match after unblinding left 83,274 / 133,957 and 62.05% against 49.70%. This screen misses some copies. Restricting the full analysis to early fitting and late testing gave 48,093 / 77,381 and 62.68% against 50.67%. The retrospective clock estimates and attachment bounds still use other information. No new date was held back for confirmation.
* **The two-stream model is wrong in many windows.** Every selected window had both labels. In **628 of 1,327**, at least one list itself violated the permitted spacing. Even a perfect sensor could not reproduce that assignment with these rules. At 4,530 seconds on 119, the first eligible window, only 26 of 76 marks got credit. Faster clicking, breaks, missed detections or mixed sources may defeat the proposed streams.
* **Grouping versus naming.** If we let the answer key exchange the two stream names in each window, rhythm alone gets 82.35% and the joint model 81.58%. These are upper bounds for the respective partitions. Without that exchange, timing alone gets 48.27% with a largely arbitrary choice of which stream starts first. A stronger timing comparison learns from the actual labels which list tends to be slower. It gets 57.60% with the timing groups, giving half credit on 078 because early calibration contained 1,861 qualifying gaps on the first list and none on the second. The joint model leads this comparison by 4.26 points overall and by 1.55 on late tests. On 061 the pace rule gets **70.75%**, beating the joint model.

## Can the sensors simply name two fixed groups?

After seeing the joint result we [fixed the groups](orientation-plan.md) using only the timing and asked acceleration to choose their names once per window. **This failed both targets.** Its 59.901% fell short of 60% and beat supervised pace by 2.30 points, short of five. The apparent gain becomes only 0.31 points on late windows, 61.44% vs 61.13%. Removing possible copies gives 60.07%, which does not change the decision. With the true list paths inside the gap limits the fixed-group result is 61.79%, outside them 57.64%.

**One important limit emerged in review.** Date 078 contributes half credit to trained pace by default. Looking back at only the four dates with a usable early pace estimate, the joint model leads that baseline by just **0.33 percentage points** on late windows. The fixed groups trail it by 0.73 points. The comparison against shifted sensors supports a timing association. Practical benefit over a labelled pace history remains uncertain.

The ordinary clock ranked first against 322 common displacements of one to 17 seconds. Ranks by date were 1, 1, 19, 1 and 23. These shifts are correlated. Moving both sensors by −0.2 or +0.2 seconds gave 43.47% or 42.22%. Timing and the applied clock matter. This is no estimate of sound travel or response delay.

## Do the two tags choose different groups?

**In 627 of 1,327 windows both devices preferred the same group.** For this [separate check](separate-votes-plan.md) we kept the two timing groups fixed. We let each accelerometer pick its own group before comparing answers. Nothing forced the choices to be different. On 090 at 2,430 s, for example, both favoured group 1 among 105 marks. This check uses exactly the same observations as the fixed-group test.

| Date | Different choices / windows | Different choices | Correct / retained marks | List accuracy after abstaining |
| --- | ---: | ---: | ---: | ---: |
| 119 | 135/252 | 53.57% | 9,241/15,466 | 59.75% |
| 061 | 151/288 | 52.43% | 10,729/16,016 | 66.99% |
| 090 | 184/374 | 49.20% | 10,259/18,635 | 55.05% |
| 091 | 173/300 | 57.67% | 12,847/16,906 | 75.99% |
| 078 | 57/113 | 50.44% | 3,434/6,217 | 55.24% |
| **Pooled counts, equal-date rates** | **700/1,327** | **52.66%** | **46,510/73,240** | **62.60%** |

The first two columns of results require no answer key. We required 55% overall and above half on every date. Shifting the first sensor, the second or both by 1–17 seconds gave mean rates of 50.24%, 49.96% and 49.98%. The original clock ranked **8, 15 and 14** among 323 in the three comparisons, missing the required top four. Without 091 those ranks were 78, 61 and 75. Joining 090 and 091 gave 52.47%. The two records did not reliably support complementary assignments.

Only then did we check list names. Accepting just the 700 windows with different choices kept 52.79% of marks on average across dates. Accuracy rose 2.70 points over always deciding on the fixed groups (59.90%), missing both the five-point target and the two-thirds accuracy target. The rule that always decides scored 62.60% on the retained windows and 56.75% on those refused. With both sensors displaced by −17 or +17 s the abstaining rule scored 48.67% and 48.15%.

There is a simple reason to treat selection cautiously. When both tags want the same group, following one vote or the other gives opposite assignments. Their average accuracy on those marks is exactly 50%, even allowing half credit for simultaneous marks. Removing such windows can lift the average of the individual scores without establishing who made a sound. There were no tied votes at the original clock. An independent implementation reproduced the choices, ranks, retained counts and list scores. See the [program](separate_votes.py) and [output](separate_votes.txt).

## Review and replay

[Source instructions and exact versions](README.md#inputs-and-commands) · [Window output](windows.txt) · [Fixed-group output](orientation.txt) · [Separate control on a rising tag](phase-free.md)

After obtaining the paired inputs from the parent replay, run from the repo root. No visual decisions or model downloads.

```sh
export OPENBLAS_NUM_THREADS=1
for program in windows orientation separate_votes
do
  uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
    python -I "experiments/click-imprint/$program.py" "$D/S429C/clall.txt" "$D/S06"
done
```

The [joint plan](windows-plan.md) followed exploratory work on pairs preselected for 48 regular marks per list. That earlier screen used the labels to build balanced examples. It also exposed a potential shortcut through the decimal precision of clocks. Here both list times are rounded before integer offsets, with no original strings or floats available to the decoder. All results above use the new window screen. The joint, fixed-group and [rising-tag plans](phase-free-plan.md) were each committed locally before their respective scores and carried into this PR in separate commits. Other exploratory checks were not reserved evidence.

A second implementation reconstructed windows from the pinned files, checked short prefixes by exhaustive enumeration, and reproduced the five dates' joint, single-mark, shifted, trained-pace and fixed-group scores. It also exposed a disagreement in **counting identical partitions** between joint and fixed sorting. We found 817 and 814, respectively, if one compares the raw paths up to a whole exchange. Assignments of two marks at precisely the same millisecond can swap because of floating-point addition order. Fixing each such pair to 0 then 1 before comparing gives **815** in both implementations. Allowing any swap within identical times gives **847**. All these marks always get half credit. None of the reported hits changed. These are independent calculations on the same observations.

## Does each sensor contribute?

A final [clock check](lag-scan-plan.md) re-solved the whole two-stream problem on the same 1,327 windows for every displacement. Unlike the fixed groups above, marks could move between streams. The ordinary clock gave **61.86%**. Each row below uses 322 shifts from 1 to 17 seconds either way, ten per second, averaged with equal weight per date. The two last columns use separate 100 ms challenges.

| Sensor times moved | Mean over 322 shifts | Best shifted score | −0.1 s | +0.1 s |
| --- | ---: | ---: | ---: | ---: |
| Both | 50.03% | 53.44% | 54.78% | 51.08% |
| First only | 56.58% | 59.28% | 59.35% | 57.62% |
| Second only | 55.41% | 57.72% | 57.38% | 56.22% |

The ordinary clock ranked first in all three pooled comparisons and after omitting each date. Moving either instrument alone cost more than five points on average. **This pattern varied by encounter.** The ordinary clock ranked 24th, 25th and 194th on 090, and 9th, 25th and 45th on 078. On 090, shifting just the second sensor even gave a slightly higher mean than leaving it in place. A rank among related displacements is not a significance level.

A separate implementation checked the five dates at −17, −0.1, 0, +0.1 and +17 s in all three modes. Of 65 distinct date and shift combinations, 64 counts agreed. At −17 s on the second instrument of 091, one 102-mark window starting at 8,280 seconds had two assignments with the same objective to working precision. Reversing which calculation supplied the interpolated sensor inputs while keeping the solver fixed reproduced the two scores, 75 and 73. We kept 17,956 for that date, versus 17,954 in the check. This changed the five-date rate at that offset by under 0.002 percentage points and left the unshifted result intact.

Optional longer replay, [script](lag_scan.py) and [summary](lag_scan.txt). The program also prints progress and all 341 counts per sensor condition per date. The saved summary omits those lines. Profile columns are −17 s, then −0.5 through +0.5 s by tenths, then +17 s.

```sh
OPENBLAS_NUM_THREADS=1 uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I experiments/click-imprint/lag_scan.py "$D/S429C/clall.txt" "$D/S06"
```
