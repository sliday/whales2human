# T-1806 · Does coda duration create the apparent joiner deficit?

@SeiOkami with Codex · 23 December 2026 · **exploratory, reused encounters** · follows [T-1806](../../theories/current/after-overlap.md) and its frozen [plan](plan.md). This plan uses only the already-scored S19A dialogue view and tests one rival: a whale still producing clicks is temporarily unavailable to start another coda, so the start-based risk clock may overstate the joiner's chance to call next.

## Question and predictions

After a wearer and another local voice start within one second, does the participant classified as the joiner still have a lower chance of calling next once each voice's opportunity clock begins at the end of its active coda? Duration/opportunity selection predicts that the T-1806 role-order coefficient moves toward zero under an end-of-coda risk set. A turn rule predicts a negative joiner coefficient remains after this adjustment. This tests the role-order result, not a causal response or identified whale.

**Closest result and shared groups.** T-1806/#1806 uses all 13 date blocks in this analysis: `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`, `sw091b`, `sw097a`, `sw100b`, `sw103a`, `sw115b`, `sw134a`. Its reported role-order coefficient is −0.55 (95% interval −1.02 to −0.08); under its sharper own-start clocks it is −0.52 (−1.08 to +0.03). The groups and outcome have already been examined; every result here is exploratory.

## Input and unit

Use the S19A `retag.csv` from the pinned input set in `experiments/after-overlap/inputs.sha256` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`), read-only. No S01 file is required. Keep the 13 canonical views above, all `REC` sections nested in their date block. Derive each coda's end as `TsTo + sum(ICI1 ... ICI(nClicks−1))`; require the T-1806 valid-coda rule (at least 3 clicks, finite start, all used gaps finite and positive). The unit is one eligible ordered wearer/non-wearer start pair in one `REC`; dates are the uncertainty blocks.

Copy T-1806 anchor, 10 ms tie, 1 s join, 2 ms copy, unlabelled-row and disputed-wearer exclusions exactly from `experiments/after-overlap/plan.md`. Within a `REC`, deduplicate same-voice coda rows only when starts differ by at most 2 ms, click counts match and every ICI differs by at most 2 ms; retain the lower source line. A cross-voice pair meeting that signature or the existing copy rule is ambiguous and excluded. If multiple other-role codas join, use the first non-copy joiner, as T-1806 does. Never pool alternate tag views.

## Frozen end-of-coda clock and risk set

The comparison retains T-1806's predicted participant contrast and fixed-offset logistic score: `rho_end` is the coefficient for +1/2 when the companion joined and −1/2 when the wearer joined, with an intercept and the logit of an independent-clock probability as offset. Its endpoint remains the first valid, labelled coda start after `t+1 s` and by `t+16 s`; outcome 1 is non-wearer and 0 is wearer.

Build independent clocks from clean own-voice intervals whose event time is the next own coda start minus the previous coda's last-click time. Require the previous coda and next start in the same `REC`, positive elapsed time, no disputed coda, and no other-voice start within 1 s before or after the previous coda start, following T-1806's clean-interval rule. Keep T-1806's class-specific pace strata (previous end-to-start gap at or below its training median; above the median through 15 s; absent or longer), 10-event prior smoothing, 0.25 s bins through 30 s, 0.99 hazard cap, and newcomer rate. Train each held date's clocks on the other 12 date blocks only.

At decision time `t+1`, each previously active voice enters its risk process at `max(t+1, last-click time of its latest coda begun by t+1)`; its elapsed clock age is measured from that last click. A voice without a coda in the prior 30 s follows the existing newcomer rate. Propagate all local voices' piecewise-constant hazards on a 0.25 s grid to the fixed deadline `t+16`, allowing different entry times. `p_end` is the probability that a non-wearer is first, conditional on at least one eligible labelled start in the available horizon. If an apparent next start precedes that caller's prior coda end, or an unlabelled/ambiguous start intervenes, censor that case at that start and report it separately. No eligible start by `t+16` is right-censored, not a negative outcome. Report censored counts and clock support by date and join-order class.

## Grouping, uncertainty, decision and failure

Report the original T-1806 `rho_start` and new `rho_end` side by side, the change `rho_end-rho_start`, counts and results for each of the 13 date blocks, and a leave-one-date-out jackknife interval with `t` on 12 df. Date blocks remain intact; repeated views and rows from a date cannot increase the independent group count. Abstain if either join-order class has fewer than 20 uncensored outcomes or occurs in fewer than five date blocks, or fewer than eight dates contribute any uncensored outcome. Do not relax these minima.

The duration/opportunity rival is supported for this endpoint if the new 95% jackknife interval for `rho_end` includes zero and `rho_end` is closer to zero than `rho_start`; it is insufficient if `rho_end` remains negative with an interval below zero. All other outcomes, including failed support minima or an interval spanning both zero and the original effect, are inconclusive. A persistent coefficient does not establish turn-taking: local role errors, shared activity and incomplete annotation remain. No independent encounters are available.

Exact replay to be implemented after plan clearance: `python3 -I experiments/after-overlap/duration-risk.py "$D"`; independent calculation: `python3 -I experiments/after-overlap/duration-risk-check.py "$D"`. Both will verify the pinned digest, print one row per retained/censored case and reproduce date totals and the coefficient without changing thresholds.

## Post-review clarification, 23 December 2026

The positive-time requirement above was applied to observed events. With no later own start, the replay censors at the last valid start in the recording section, at most 30 s after the last click and never below zero. A zero-span row contributes half the first bin's risk and no event. The [review](https://github.com/DenisSergeevitch/whales2human/pull/2049#pullrequestreview-6480112194) prompted a second replay requiring positive exposure for every training row, including censored rows. The [result](../../theories/failed/joiner-duration-opportunity.md) reports both and lists all 13 date blocks. The pre-score text above is preserved.
