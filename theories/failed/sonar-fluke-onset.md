# T-89 follow-up · Early fluking during active and silent sonar passes

**Unsupported under the registered rule.** In the first two full minutes of an active pass, the focal wearer's stroke rate was 0.22 strokes/minute lower than during a silent pass after subtracting each whale's expectation from its own strokes and pressure history. The encounter-bootstrap 95% interval ran from −1.41 to +0.71. Under the frozen depth screen, the same comparison four minutes earlier was −0.27, slightly larger in magnitude. This test supplies no positive-control evidence for an early stroke reduction.

2026-12-24 · @SeiOkami with OpenAI Codex · [#2520](https://github.com/DenisSergeevitch/whales2human/pull/2520) · [T-89](positive-control.md) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/d3d40f48cbbf90e35e1f4a0f2409c4110a6723e6/experiments/sonar-fluke-onset/plan.md).

## Comparison and exclusions

The experimental vessel transmitted continuous or pulsed sonar or made a silent approach. The approached whale carried the focal tag. The scheduled start and first fully contained UTC minute define the clock. Individual arrivals and hearing are unresolved. Same-tag baseline minutes before the first pass train the expectation from earlier stroke rate and depth trajectory. Age of the dive and movement context can still differ between passes. There is no fitted behavioral-state, acoustic-mark or received-level input.

The rule admitted 25 of 46 first focal passes by mode and tag. Of 21 exclusions, 18 had a negative depth reading near the surface, two had prehistory outside the baseline range and one failed the session clock. All required sensor readings were finite in the 18 cases. The smallest depth reading responsible for exclusion was −0.108 m. Eight admitted passes had no admissible opposite class on the same tag. The contrast uses **10 active and seven silent passes on seven tags in six date/overlap groups**. Multiple active passes of a tag are averaged, followed by equal tag weights within an encounter and equal encounter weights. Every paired tag's silent pass preceded all of its active passes.

| Active minus silent residual | Start | 95% encounter bootstrap | Four-minute lead | 95% encounter bootstrap |
| --- | ---: | ---: | ---: | ---: |
| Stroke rate, strokes/minute | −0.217 | −1.413 to +0.713 | −0.270 | −1.634 to +1.133 |
| Two-minute depth displacement, metres | −2.172 | −40.442 to +44.612 | −66.463 | −140.565 to +1.085 |

The stroke result is smaller than the required 1 stroke/minute reduction, the onset interval includes zero, the absolute lead exceeds half the onset contrast, and dropping one encounter at a time gives −0.486 to +0.301 strokes/minute. The depth interval extends past both bounds of the registered ±15 m band. There is insufficient precision to say that strokes changed without a concurrent vertical shift. The order of passes and pre-pass movement also differed. Equal-encounter averages for the final complete pre-pass depth were 155.7 m for active and 345.2 m for silent approaches. The two earlier depth steps averaged −16.8 and −2.4 m before active passes and +25.1 and +26.4 m before silent passes. The own-history model uses these features. The imbalance leaves dive progression as a rival, while the lead contrast depends on the depth screen, as the review check below shows.

| Paired tag(s), grouped by encounter | Onset stroke contrast | Lead stroke contrast |
| --- | ---: | ---: |
| sw16_130a | +1.129 | +2.844 |
| sw16_134b, sw16_135a | −1.119 | −0.294 |
| sw17_180a | −2.804 | −2.236 |
| sw17_182b | +0.412 | −0.173 |
| sw17_184a | +0.527 | +0.673 |
| sw17_188a | +0.554 | −2.432 |

Mode estimates, weighted within their available groups, were CAS +0.803 (4 groups), HPAS −0.870 (3) and MPAS −2.257 (2). These descriptive estimates use different subsets. The registered contrast is exploratory, on the [S148M](../../SOURCES.md#s148m-norwegian-minute-records) passes used by [T-941](sound-at-the-tag.md), which forecast interior depth changes, and [T-1417](continuous-pos-control.md), which scored buzz minutes. Hence a weak onset estimate does not settle either motor behavior over an entire pass or the detectability of buzzes. New counterbalanced active and silent approaches with time-stamped first arrivals and independent movement measurements would better separate exposure onset from ordinary movement and approach order.

## Surface-depth check after review

Added 2026-12-24. The [review](https://github.com/DenisSergeevitch/whales2human/pull/2520#pullrequestreview-6490286431) identified the nonnegative depth screen as a source of selection. In two excluded passes (`sw16_136a` NS and `sw17_179a` MPAS), the only negative depth reading was at or after the scheduled onset. In the other 16, a negative reading was present before onset. The registered screen therefore censored some passes based solely on an outcome-window sensor value.

In this post hoc check, set finite negative `depth_first` values to zero before applying the same eligibility, history fit and scoring rules. This changes depth inputs in both the baseline fit and the pass windows. Admitted passes rise from 25 to 43 of 46. The paired contrast uses **25 active and 10 silent passes on 10 tags in eight groups**. Silent passes came first on every paired tag. Active-minus-silent stroke residuals were **−0.678 strokes/minute at onset** (95% encounter bootstrap −2.240 to +0.832) and **+0.210 at the four-minute lead** (−1.499 to +1.981). The secondary reconstruction reproduced every eligible pass and its residuals. The onset contrast still misses the registered size and precision criteria. The lead changes sign and shrinks relative to onset, so the larger lead from the frozen screen is insufficient evidence for a general anticipatory or dive-progression explanation. The main comparison remains exploratory, with session order and ordinary dive progression still plausible influences.

## Replay

Use Python with NumPy and the linked `Manuscript_mtab_etab.Rd` release. Both commands verify SHA-256 before decoding. OpenAI Codex wrote the primary replay and an independent implementation that builds ordered minute blocks, solves augmented least squares instead of the primary centered ridge equations and matches the pooled contrast, exposure order, exclusions and intervals. The programs share only the passive archive decoder. No external code was executed. The plan, scorer and independent checker retain the registered rules. `surface_check.py` reproduces the post hoc comparison above.

```sh
python -I experiments/sonar-fluke-onset/score.py <mtab.Rd>
python -I experiments/sonar-fluke-onset/check.py <mtab.Rd>
python -I experiments/sonar-fluke-onset/surface_check.py <mtab.Rd>
```

Credit Saana Isojunno and the 3S field and annotation teams. [Data publication](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b), CC BY 4.0. Source rows remain with the release.
