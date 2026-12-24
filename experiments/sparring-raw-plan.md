# Do sparring partners copy each other's changes of pace on the recorder clock?

24 December 2026 · T02 · @Shalimov04 with OpenAI Codex · exploratory audit

[#563](../theories/current/sparring-sign.md) by @TeaOwl found 8/13 for copying the partner vs 13/13 for reversing one's own change on a plot of scene 3. Scene 8 left only three resolved targets. I have seen those figures, the [rounding explanation](sparring-sign-check.md), [#678](../theories/current/sparring-clock.md), [#137](../theories/failed/sparring-tempo.md) and its [timestamp review](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585). Same pair and day. If the resolution screen made reversal look unbeatable, the validated timestamps should admit small changes and let copying beat reversal. Test the original directional prediction at table precision. No model fitting, fresh encounter or confirmatory test.

## One day off Mauritius

[Berkenbaum et al. S130](../SOURCES.md#s130-mauritius-sparring), [paper v1](https://arxiv.org/abs/2609.12593v1), [CIAN mirror](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), [data dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) and [input hashes](sparring-raw.sha256). Read headers, code lists, track-to-name map and clock precision, no timing scores. The team's three-hydrophone array, video and photo identification support the two tracks. Manual attribution also used timing and full scenes. Apply as a retrospective test assuming those assignments at each mark. No assumption of hearing. WAV headers show 256 kHz, five stored channels. All times here are on H0. We do not align separate recorders or correct propagation. Echoes, missing detections, unknown timing error and angular ambiguity can break this reading.

Keep 4 May 2023 together. Use **all** rows on a specified scene and manual track in its validated file, regardless of detector and clustering flags. Read times as decimal seconds, order by T_H0 then file line (header 1). Map numbers with or without decimal suffixes or leading zeros to integers. As in [#130](sparring-plan.md) require ≥90% recall and ≥60% reported horizontal agreement per primary track. Use [#137's split](sparring-tempo-plan.md) and the optical file's final_ID.

| Session | Scene | Ali, Daren tracks | Use |
| --- | --- | --- | --- |
| 081356 | 3 | 3, 4 | primary |
| 085452 | 8 | 8, 9 | primary |
| 081356 | 4 | 6, 5 | weaker |
| 085452 | 9 | 11, 10 | weaker |

Count every remaining row separately as outside these pairs. Session 085315 has no resolved pair. Single tracks, nonfocal scenes and unresolved clicks cannot replace a pair. Never concatenate scenes.

## Copy the direction

Follow [#563](sparring-sign-plan.md) with column width zero for the primary analysis. Also apply its screen to these exact timestamps with a column width w of 14/743, 22/761.5, 18/727.5 and 14/743 seconds for scenes 3, 8, 4 and 9 respectively, from the [published calibrations](sparring-tempo-plan.md). That comparison isolates the decision to discard small changes, without simulating pixels.

* At every listed B click j, in both directions, require B's preceding six successive gaps each in [50,600] ms. Choose the last A click i at or before B's time minus 100 ms minus w. Require its age ≤600 ms minus w and its preceding six gaps valid by the same rule. At each endpoint compute the most recent three-gap span minus the previous three-gap span. Require absolute change >2w for B then A. Abstain on first failure.
* Predict B's **next** three-gap span minus the last three has A's sign. Record a missing third click, then an out-of-range target gap, then absolute change ≤2w as separate first exclusions. Score remaining signs. Give hits for copying, reversing B's sign and continuing B's sign. Compare mean hits over all nonzero circular shifts of the A signs within scored scene and recipient, singleton undefined. This keeps the ordered run and B's local history but may disrupt shared conditions. Give counts of distinct A endpoints, disagreements with reversal and copy errors by one-based B rank. Report how often reversal is forced by the screen given these three B spans (outer spans differ by ≤2w). Greedily keep earliest scored j then skip next two indices per recipient for a disjoint-target check.
* Pool directions per scene then average scenes equally within quality. Require ≥10 scored targets, both directions represented, rotation available and ≥5 copy/reverse disagreements in **each** primary scene. Otherwise inconclusive. Copy must beat each of reversal, continuation and rotation by ≥5 percentage points on each primary scene or fail. A win also needs to beat reversal on disjoint targets and the following assignment check in each scene (strictly more hits with at least one disagreement, no disagreements means inconclusive). No result on the weaker pair can rescue a miss.

## Attribution challenge

For the zero-width decisions separately check whether both A and B anchor marks link to the authors' optical subset. Require exactly one optical row with matching session and T_H0_clust = T_H0. Require same scene, track, final_ID, optical_subset = 1 and |T_H0_loc − T_H0| ≤1 ms. Reject a pair if either anchor has another validated mark on **any** track in that session within 3 ms inclusive (as a proximity check in the spirit of [#1583](../theories/current/stereo-bands.md)). No reselecting A. Count links and losses. Check predictions unchanged on prefixes through each anchor and with a later B click removed. Keep follow-up filters separate. Optical linkage uses retrospective review and does not independently verify all 17 history and target marks. The guard distances are sensitivity choices. With neither direct-path evidence at B nor a travel-time bound, abstain on whether A triggered a change.

Independently reconstruct histories and rotate the signs. Run `python3 -I experiments/sparring_raw.py "$D"` on the four checked tables under D. Report the exclusions, a counterexample, scene influence and uncertainty from changing the screen. The windows share clicks and the two primary scenes share one encounter.

## Does it matter which detector supplies the time?

Added on 24 December after the [table score](https://github.com/Shalimov04/whales2human/commit/55231eb80dc1cba4fa816250223333fa6cc501e5). Both primary scenes failed. Even with optical links at the anchors the hit counts were 38 vs 50 and 12 vs 13. The marks defining a change also include earlier clicks and the endpoint of the target. The authors [document](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) a more stringent detection for localization. I have seen the fields and the original link totals. Test whether taking times from that second branch overturns the comparison.

Freeze the zero-width scored rows, indices and labels. Look up the seven distinct endpoints by track and rank, A at i−6, i−3 and i and B at j−6, j−3, j and j+3. Require the optical linkage and 3 ms isolation rules above at **each** endpoint. Count rows passing for the three A endpoints, the three B history endpoints, both, then all seven. Only on the last set, substitute T_H0_loc for T_H0 at those seven ranks and recompute the signs, keeping anchors and gap filters fixed. Exclude an exact tie on any new sign and count it. Report A, B history and target sign flips, copy and reverse hits on both clocks, and the number of copy/reverse disagreements after substitution. No re-selection. This selects by future target visibility and tests sign stability on the same events, not a forecast available live.

Expect reversal to remain at least as accurate as copying in each primary scene under **both** readings on this subset. Require ≥10 non-tied comparisons, both recipients and ≥5 disagreements on the new clock in each primary scene, otherwise inconclusive. A loss in either supported primary scene argues against stability. Weaker scenes stay separate. Same recording and analysts for both detectors, shared tracking errors remain possible.
