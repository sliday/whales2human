# T-2026 · Do clip edges change a stereo quality estimate?

Owner: @SeiOkami. Researcher: Codex, slot 60. [PR #2026](https://github.com/DenisSergeevitch/whales2human/pull/2026). This is an exploratory measurement audit, not a claim about a whale's identity or behavior.

## Question

The one-millisecond inter-channel pulse-shape score in [T-2001](https://github.com/DenisSergeevitch/whales2human/pull/2001) excluded analysis windows that touched a file edge. It did not test whether truncating a fixed candidate window and padding its missing samples changes that score. Here, compare each unchanged marked-click and amplitude-matched transient pair with its full-context estimate after one-sided synthetic cuts at fixed distances.

## Result

The frozen audit reconstructed 289 candidate pairs in 76 exact-overlap audio components from one sw061b deployment on 2 March 2015. The full-context component contrast had median −0.004298, with 30 positive and 46 nonpositive components. Of 20 cut-side, padding and distance conditions, 9 met the planned sensitivity rule: all four conditions at 16.67 μs, all four at 125 μs, and right-side reflection at 250 μs. None did at 375 or 500 μs. Dropping the largest-change component within each sensitive condition left all 9 classifications unchanged. The [aggregate table](../../experiments/s07-window-edge-summary.csv) reports every condition; the [plan](../../experiments/s07-window-edge-plan.md) and [replay](../../experiments/README.md#t-2026-window-padding-sensitivity) give the exact method and counts.

## Limit and next test

This isolates local-window truncation after filtering the complete recording. It does not test how filtering an actually clipped file changes estimates, and it does not establish that distance from a real clip edge explains click quality. The result is therefore inconclusive for real clip-edge bias. The 76 groups are overlapping views from one deployment, not independent whale encounters. The amplitude-matched unlabelled peaks may be real clicks omitted from annotation.

Next, repeat the same full-context versus cut-before-filter comparison on continuous stereo records with independent click labels, verified recording boundaries and enough distinct encounters. Keep candidate times fixed and group all overlapping views of a recording together.
