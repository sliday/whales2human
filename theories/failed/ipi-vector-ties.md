# T-1987 · Exact pulse-interval vectors repeat across two tag views

@SeiOkami with OpenAI Codex · [#1987](https://github.com/DenisSergeevitch/whales2human/pull/1987) · 2026-12-23

**No exact-vector excess in the frozen comparison for the first sw091a/b bout.** Under the plan's numerical rule, the 26 same-coda view pairs and 25 same-count decoys gave zero exact ties. The shared paired comparison was 0/25 versus 0/25, a rate difference of zero. The [review sensitivities](#review-sensitivities) show separately what changes with the missing IPI code removed and the later bout realigned.

The [plan](../../experiments/w03-ipi-vector-plan.md) fixed S19A rows from 1 April 2015. Same-coda views were paired using only a constant clock offset and ICI vectors: equal click count, every gap within 2 ms, offset within 2 ms, and reciprocal-unique rows. The rule found 26 pairs from 88 candidate edges. All 26 passed the frozen numeric completeness rule, which had no magnitude filter. The one-step cyclic decoy used the next B row within the same click-count group; 25 were available and complete. The sole 7-click match is in a singleton click-count stratum and therefore has no decoy. IPI values were converted to integer ticks at the table's native 1/120 ms precision before comparing all clicks in order. There were zero ambiguous retained rows and no discordant indices among the 25 paired comparisons.

This is a narrow table-dependence check, not a test of who called or whether a whale listened. Scalar equality was not scored because the published IPI values are quantized. [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) found 334 matches across all tag pairs, including 60 on sw091a/b, where the median IPI difference was 0.029 ms. It tested caller-label contradictions. #1912 tested deleting one IPI entry, and #1958 compared ordering of octave-like triples. The correct unit here is the paired view of a call within one recording date.

**Denominator clarification · 2026-12-23.** The first scorer printed the tie count only inside the 25-pair matched-decoy loop while separately reporting 26 complete same-coda vectors. Review identified the denominator mismatch. The corrected scorer counts same-coda ties across all 26 (0/26), decoy ties across all 25 (0/25), then reports the planned paired comparison on the shared 25 (0/25 vs 0/25). The missing decoy is the sole 7-click match; the 25 5-click matches each have a cyclic decoy. This clarification does not change the planned paired result or the negative conclusion.

## Review sensitivities

2026-12-24 · [Review 6488409797](https://github.com/DenisSergeevitch/whales2human/pull/1987#pullrequestreview-6488409797). The literal run's offset (B minus A) is −2000.2433 s. It retains only the first bout, sw091a lines 2609–2637. On this bout the literal rule accepts the numerical missing code `65535` in `IPI1` of CSV line 2637. Treating that slot as missing leaves 25 same-coda and 24 decoy vectors eligible, with zero ties. The paired denominator falls from 25 to 24.

On later sw091a lines 2659–2699 (approximately 15,064–15,198 s), the same offset estimator finds −2000.1995 s from the densest window of 23 compatible offsets. Recentring the frozen ±2 ms clock band on that median gives 19 reciprocal-unique pairs. The wider post-score ±4 ms band gives 34 with zero ambiguous rows. Their B-minus-A offsets lie 41.1–47.5 ms above the frozen offset, which puts them outside its matching band. The per-gap ICI tolerance stays at 2 ms. The first and expanded later bout counts add to 60, the sw091a/b count in #1940. Decoys are constructed within bout and click count.

| Scope and rule | Same-coda ties | Decoy ties | Paired same-coda vs decoy |
| --- | ---: | ---: | ---: |
| Frozen first bout, literal numeric eligibility | 0/26 | 0/25 | 0/25 vs 0/25 |
| First bout, missing code excluded | 0/25 | 0/24 | 0/24 vs 0/24 |
| Later bout, separately fitted clock, ±2 ms | 0/19 | 0/19 | 0/19 vs 0/19 |
| Later bout, separately fitted clock, ±4 ms | 0/34 | 0/34 | 0/34 vs 0/34 |

The later-bout rows use the missing-code filter. The independently written checker reproduced the offsets, counts and tie results in both bouts. The planned result is preserved. The analysis still concerns one paired deployment and one date. It cannot establish how often copying occurs or whether a future tie would show copying. The S19A table's standalone dataset license is not separately stated; only the pinned, link-only source was used, and no source values or rows are redistributed.

Replay from the worktree root, with the pinned source staged outside the repository:

```powershell
python -I -X utf8 experiments/w03-ipi-vector.py --retag "$D/retag.csv" --review
python -I -X utf8 experiments/w03-ipi-vector-check.py --retag "$D/retag.csv" --review
```

Both scripts print the frozen matches and decoy counts before the review results. Omit `--review` to replay only the frozen comparison. The checker does not import the scorer.
