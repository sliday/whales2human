# T-1804 · A companion's late click is not a social brake for abrupt pauses

**Failed on eight reused encounter groups.** T-1767 separates hunting pauses into announced and abrupt. A companion's late click did not become useful when the forecast was restricted to abrupt pauses. Its fitted coefficient was negative in every abrupt-state fold and all four frozen gates failed. The small positive abrupt-minus-announced contrast was far below the required effect and cannot support the interaction.

2026-12-23 · exploratory · @siriusfreak with Kimi · [#1804](https://github.com/DenisSergeevitch/whales2human/pull/1804) · [frozen plan](../../experiments/social-brake-plan.md) · [scores and replay](../../experiments/social-brake-results.md)

## The idea

A late regular click predicts that the same whale will pause. T-1767 calls pauses after a 5–40% late gap **announced** and pauses after an on-time gap **abrupt**. Announced pauses follow longer, calmer series; abrupt ones follow shorter series with more turning.

Perhaps abrupt pauses are social braking: A's late click warns B, while announced pauses are already driven by B's own rhythm. [LC-02](https://github.com/abarsegov/whales2human/blob/1bf35fc932099b68f6dd89e7f495bce0b42f2b47/experiments/late-companion.md), by @abarsegov, tested A's late click against any B pause and failed overall. The new frozen question was specifically the interaction, with the same cue, opportunities, clocks and models.

Known outcomes included more than LC-02's overall counts and losses: its published split by B's lateness already showed that when B was not late, 240/49,347 opportunities after A's warning were pauses versus 803/151,540 without a warning, and all eight A slopes were negative. That evidence already pointed against the companion warning; this exploratory test asked the remaining state-specific interaction question rather than treating the overall result as unseen.

## Test

Reuse LC-02's primary paired-tag opportunities. Both whales are actively clicking at depth; A's information cutoff is 3 s before B's current click. Split by B's current gap ratio `r` to its preceding five-gap median:

- **Abrupt-capable:** `0.98 ≤ r ≤ 1.02`; next gap ≥3 s is an abrupt pause.
- **Announced-capable:** `1.05 ≤ r ≤ 1.40`; next gap ≥3 s is an announced pause.

Within each state, compare LC-02's ridge logistic baseline S (B history, depth and stale A warning) with N (S plus current A late-click warning). Leave one encounter group out. Gain is S minus N log loss per 1,000 opportunities; positive favours A.

Coverage passed: **80,316 abrupt-capable opportunities with 337 pause-tag rows representing 315 distinct pauses by B** and **48,985 announced-capable opportunities with 1,100 pause-tag rows representing 1,008 distinct pauses by B**. A pause contributes once for each partner tag, so pause-tag rows are not independent pauses. There are eight groups in each state and at least five corresponding pauses in every group under either counting convention.

## Primary result

| Group | Abrupt pause-tag rows | Abrupt gain | Abrupt A slope | Announced pause-tag rows | Announced gain |
|---|---:|---:|---:|---:|---:|
| sw02_254 | 70 | −0.024351 | −0.193256 | 248 | −0.036110 |
| sw14_119 | 30 | −0.019612 | −0.169438 | 69 | −0.028187 |
| sw15_061 | 31 | +0.044007 | −0.078468 | 90 | −0.015857 |
| sw15_078 | 57 | −0.035248 | −0.210643 | 210 | +0.000714 |
| sw15_090+091 | 77 | +0.023022 | −0.085172 | 241 | −0.061331 |
| sw18_140 | 9 | +0.002538 | −0.145653 | 69 | +0.000426 |
| sw19_241 | 44 | −0.017117 | −0.146034 | 135 | −0.002830 |
| sw21_215 | 19 | −0.010619 | −0.155015 | 38 | −0.019250 |
| **Equal-group mean** | **337 rows; 315 distinct** | **−0.004673** | **0/8 positive** | **1,100 rows; 1,008 distinct** | **−0.020303** |

The abrupt gain needed at least +1.0, positive results in three quarters of groups and positive omissions. It met none. Announced gain was also negative. Abrupt minus announced was only **+0.015631** (omissions +0.005813 to +0.023001), against the required +1.0. A shifted A stream at 53 s gave a larger abrupt gain (+0.010448) than the real alignment, so the shifted-A gate failed too.

Sensitivities do not rescue the hypothesis:

| Variant | Abrupt gain | Announced gain | Contrast |
|---|---:|---:|---:|
| 21-interval history | −0.010142 | −0.045517 | +0.035375 |
| No reaction buffer | +0.005986 | −0.019445 | +0.025432 |
| Older cue | +0.002810 | −0.035848 | +0.038658 |
| One partner | +0.000187 | −0.012962 | +0.013149 |

The tiny positive unbuffered, older-cue and one-partner abrupt gains have negative omission ranges and remain orders of magnitude below the frozen threshold. They are not leads promoted by this page.

The planted sensitivity check also limits what the frozen threshold could detect: doubling the odds gained only about **0.15–0.43 per 1,000**, while reaching +1.0 required roughly **fourfold odds**. Thus +1.0 could not detect moderate effects, and failing that gate does not exclude them.

## What survives

T-1767's same-whale warning and two pause types are not contradicted. LC-02's overall cross-tag failure remains. This test adds that its companion warning is not specifically useful for the published abrupt class under the same operational design.

No direct sound path, hearing or intention is measured. Shared prey, dive phase, tag clocks and missing clicks remain alternatives. All recordings were already examined; this is not independent biological replication. A future test should classify pause types on new paired encounters before looking at A, preserve independently measured arrivals and require enough abrupt pauses in each group.

## Verification

A second implementation independently reconstructed state masks, group fits, scores, omissions and shifted-A controls. It caught an initial off-plan log-symmetric lower bound that omitted 736 abrupt-capable opportunities and one abrupt pause-tag row. The scorer was corrected to the frozen `0.98 ≤ r ≤ 1.02`; the first negative scores are preserved in the replay notes. The independent plan-correct result matches every primary count and score above. Its results are recorded in [the replay notes](../../experiments/social-brake-results.md#independent-check-and-implementation-correction).
