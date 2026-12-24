# T-1417 · Does the buzz-suppression power curve cover the predictive check?

@SeiOkami with OpenAI Codex · 2026-12-23 · exploratory methods follow-up to [#1417](https://github.com/DenisSergeevitch/whales2human/pull/1417) and its [recorded result](../../theories/failed/continuous-pos-control.md).

## Prediction and comparison

T-1417's intentionally narrower synthetic power test checks four count conditions. The exposure detection rule also requires that adding an exposure term improve forecasts for held-out clusters. Ask how many of the same known-suppression draws pass the count conditions but fail this predictive check. The rival is that a common suppression is sufficiently consistent across clusters for the extra condition to make little difference. The published 25.3% minimum detectable deletion, O/E 0.831, calibrates four conditions on short simulated windows. The observed exposure result failed its frozen rule on longer windows. Both results were known before this plan.

## Inputs and clock

Use the three data tables pinned in [the parent checksum file](../continuous-pos-control-archives.sha256). S23 is the Isojunno et al. Dryad table (CC0). Use S148M from Isojunno and the 2005 and 3S teams (CC BY 4.0), restricted to 2016–17 so S23's 2005 trio appears once. Use S160W from Wensveen et al. and the 3S-2019-OPS teams, whose article is CC BY 4.0. The separate data file's terms are unconfirmed. Link to it and share aggregate results only. Use the parent tag screens and assignments, including exclusion of the two redundant double-tag records by the fit masks. All archives and encounters were used previously. No reserve or biological replication.

Use the [parent loader and baseline-only forecasting model](../continuous_pos_control.py) at the base revision. S23 uses tag elapsed minutes, S148M and S160W use UTC minute starts. No between-tag time shift. At each minute's left edge, H0 uses buzz lags 1 and 2, average of lags 3–5, and the parent's depth features at completed lags. Use parent continuity (one-minute increments, ±1 s for R tables), baseline eligibility and missing-value exclusions. Select each tag's longest contiguous pure-baseline segment, earliest in a tie. Remove its first five minutes from scoring and keep its next 20–41 minutes, omitting segments with fewer than 20 eligible minutes. Fit the original per-collection standardized logistic model with slope ridge 1 on all eligible unaltered pure-baseline minutes from other clusters, and fix it before planting. Check window counts against the parent's 32 clusters and 40 tags. Cluster identifiers follow T-1417, with a merged sw16_134a/b sensitivity.

## Planting, prediction and checks

Use 500 replicates. In each, sample 7, 12 and 9 eligible clusters without replacement within S23, S148M and S160W respectively. Keep all tags within a selected cluster. Use NumPy PCG64 SeedSequence with integer keys (1417, stream, replicate), splitting panel, thinning, sign and bootstrap draws into streams 0–3. Sort identifiers lexically before random sampling and concatenate by the source order above. Delete each positive scored buzz minute independently when its uniform is at least retention r, using common uniforms for r = 1, .85, .75, .70, .55, .40, .25. Retain pre-window observations, carry deletions through the five lags, and keep measured kinematics fixed. Both rules get these identical minutes and predictions.

Let O, E and V be the cluster sums of thinned flags, H0 probabilities and H0 Bernoulli variances. The four-check rule needs pooled O/E < 1, inclusive lower-tail sign-flip p < .05 on the sum of (O−E)/sqrt(V), percentile bootstrap upper 95% bound < 1, and O/E < 1 after dropping each cluster. Use 4,096 fair sign draws with add-one correction and 1,000 uniform whole-cluster bootstrap draws using the .975 linear quantile. Nonpositive denominators fail the relevant check. The five-check rule also requires pooled mean Bernoulli log-loss gain > 0, fitted with one collection-specific logit offset and ridge 1 on other selected clusters' planted windows, holding H0 logits fixed. Use the parent's probability clipping for log loss. Row loss is minute-weighted; resampling and omission use whole clusters. Strict threshold ties fail.

## Interpretation and replay

Primary is the paired pass-rate gap at r = .75 with Wilson 95% interval for discordant draws. Call it material at 10 percentage points or more with lower bound above zero, conditional on both null upper Wilson bounds at most .08 and a positive gap after merging sw16_134a/b and removing the largest selected cluster per draw (scored minutes, lexical tie-break; refit the offset). Upper bound below .10 with calibrated null supports a small gap. Otherwise report inconclusive. Show all retention rates, failures by condition, simulated O/E, and interpolate MDE80 at the first crossing for each rule, reporting unavailable if unbracketed. This calibrates the synthetic scoring rule with fixed motion and short windows. Exact arrival, hearing, masking and another whale's response remain unmeasured.

Use Python 3.11 and NumPy 1.26 with BLAS, MKL and OMP threads set to one before import. Supply the pinned S23 CSV, S148M R table, and S160W RData by path.

```sh
python -I -X utf8 experiments/continuous-pos-control-full-gate/replay.py S23.csv S148M.Rd S160W.Rdata
python -I -X utf8 experiments/continuous-pos-control-full-gate/check.py S23.csv S148M.Rd S160W.Rdata
```

Independently reconstruct windows, lag updates, scalar offset and pass decisions for replicates 0–7 at r = 1 and .75. Print input exclusions and aggregate counts. Keep simulation traces private.
