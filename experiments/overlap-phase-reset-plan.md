# Plan: Does an overlapping call shift the interrupted whale's next return interval?

**Status:** Frozen before downloading or inspecting any outcomes on S01 or S19A.  
**Owner:** @ashtukaturov  
**Parent question:** [T02 · Shared rhythm](../theories/current/shared-rhythm.md)  
**Data examined before this commit:** None. Only repository documentation (`README.md`, `LOG.md`, `SOURCES.md`, `experiments/README.md`, `experiments/inputs.sha256`, `experiments/dive.py`, and existing theory summaries) was read to establish file schemas, tag-release cutoffs, and avoid duplicating prior PRs. Because the seven S01 development dates have been used across many prior tracks, development results on S01 are **exploratory**; `sw103a` (2016-04-12) in S19A is held out as a single-encounter transfer check.

## 1. Scientific question and competing explanations

When another sperm whale (**A**, local role `Whale != 1`) starts a coda *while* the tag wearer (**B**, presumed local role `Whale == 1`) is still clicking (`overlap = 1`), versus starting cleanly *immediately after* B finishes (`overlap = 0`), does acoustic overlap shift how long B waits until its next marked coda ($B_1$), beyond B's own prior calling rhythm, B's coda duration, and shared bout activity?

- **Explanation 1 (Overlap phase reset / turn-taking adjustment):** Being interrupted mid-coda disrupts B's local calling rhythm — either delaying $B_1$ (yielding/waiting for A to clear) or hastening $B_1$ (re-asserting the floor) — so knowing `overlap` improves held-out forecasts of B's remaining wait beyond B's own history and shared bout context.
- **Explanation 2 (Own-clock persistence + duration/activity confounding):** B continues on its own local calling pace ($I_{\text{prev}}$) and shared bout tempo. Any raw difference between overlapped and clean-reply turns is explained by B's coda duration $D_{B0}$ (longer codas are mechanically more likely to be overlapped) and local calling rate, not by overlap itself.

## 2. Acoustic distinction, prediction time, and horizon

- **Target coda $B_0$:** A marked coda of role `1` (`Whale == "1"` in S01; `Focal == "1"` and `Whale == "1"` in S19A `sw103a`) with onset $t_{\text{start}}(B_0) = \text{TsTo}$, click count $n_{B0} \ge 3$, positive finite intervals $\text{ICI}_1, \dots, \text{ICI}_{n_{B0}-1}$, duration $D_{B0} = \sum_{k=1}^{n_{B0}-1} \text{ICI}_k \in [0.05, 5.0]\text{ s}$, and end time $t_{\text{end}}(B_0) = t_{\text{start}}(B_0) + D_{B0}$.
- **Fixed prediction cutoff:** $t_{\text{cut}} = t_{\text{end}}(B_0) + 0.5\text{ s}$.
- **Cue (`overlap`):** Among other-role codas (`Whale != "1"`, $n_A \ge 3$, positive finite ICIs) starting in $(t_{\text{start}}(B_0) + 0.02\text{ s},\; t_{\text{cut}}]$, let $A$ be the earliest start:
  - `overlap = 1`: $t_{\text{start}}(A) < t_{\text{end}}(B_0)$ (A began while $B_0$ was still clicking).
  - `overlap = 0`: $t_{\text{end}}(B_0) \le t_{\text{start}}(A) \le t_{\text{cut}}$ (A began cleanly within 0.5 s after $B_0$ ended).
- **Outcome and horizon:** Conditional on B's next marked coda $B_1$ occurring strictly after $t_{\text{cut}}$ and at most 16 s after $B_0$'s onset ($t_{\text{cut}} < t_{\text{start}}(B_1) \le t_{\text{start}}(B_0) + 16.0\text{ s}$), the target is the log10 remaining wait after the common cutoff:
  $$y = \log_{10}\bigl(t_{\text{start}}(B_1) - t_{\text{cut}}\bigr).$$
  Because both arms share the exact same cutoff $t_{\text{cut}}$ and require $t_{\text{start}}(B_1) > t_{\text{cut}}$, there is no left-censoring asymmetry between overlapped and clean-reply turns. We condition on an observed return within 16 s and never treat unannotated intervals as proven silence.

## 3. Data, date split, and source guards

- **Development (S01):** [Sharma et al. (S01)](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (pinned SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`). Use the seven launch development dates only (`2014-04-16`, `2014-04-24`, `2014-04-29`, `2015-03-02`, `2015-03-19`, `2015-03-26`, `2015-03-31`), keeping one primary tag per date (first alphabetically: `sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`). The six spent dates (`2015-04-01` onward) are excluded.
- **Transfer (S19A):** [Assayag et al. (S19A)](../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv` (pinned SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`), tag `sw103a` (2016-04-12), scored once using the frozen model fit on all seven S01 development dates.

**Sequential exclusion rules (every candidate role-1 $B_0$ accounted for at its first failure):**
1. **Tag release guard:** $t_{\text{cut}} \ge \text{release\_time} - 30\text{ s}$ using the W02 suspected release table (`experiments/dive.py`: `sw061b` 26830, `sw078a` 35600, `sw085a` 34260, `sw090b` 32485, `sw106a` 30655, `sw106b` 32175, `sw114b` 23390, `sw119a` 33470, `sw119b` 31620).
2. **Invalid $B_0$:** $n_{B0} < 3$, missing/non-positive ICI, or $D_{B0} \notin [0.05, 5.0]\text{ s}$.
3. **Disputed role-1 attribution:** Using all tags on the same date in S01, flag any role-1 coda whose click count and every ICI match another same-day tag's role-1 coda within 2 ms. Exclude if $B_0$ is flagged (and later check $B_{-1}$ and $B_1$ as well).
4. **No valid prior $B_{-1}$:** Require a preceding role-1 coda $B_{-1}$ in the same `REC` with $I_{\text{prev}} = t_{\text{start}}(B_0) - t_{\text{start}}(B_{-1}) \in (0.2, 16.0]\text{ s}$, no self-overlap ($t_{\text{start}}(B_0) \ge t_{\text{end}}(B_{-1})$), and $B_{-1}$ not disputed.
5. **No qualifying partner cue $A$:** No valid other-role coda ($n_A \ge 3$, positive ICIs) starting in $(t_{\text{start}}(B_0) + 0.02\text{ s},\; t_{\text{cut}}]$.
6. **Ambiguous boundary:** Any other-role click arrival within 2 ms of $t_{\text{start}}(B_0)$ or $t_{\text{end}}(B_0)$.
7. **Response already underway:** Another role-1 coda starts in $(t_{\text{start}}(B_0),\; t_{\text{cut}}]$.
8. **No measurable return $B_1$:** No role-1 coda in the same `REC` with $t_{\text{cut}} < t_{\text{start}}(B_1) \le t_{\text{start}}(B_0) + 16.0\text{ s}$, or $B_1$ is disputed.

## 4. Model, score, and decision rules

- **Validation:** Leave-one-date-out (LODO) cross-validation across the seven development dates.
- **Baseline model (History-only):** Ridge regression ($\lambda = 1.0$, intercept unpenalized, features standardized on training folds only) predicting $y$ from:
  1. $\log_{10}(I_{\text{prev}})$
  2. $D_{B0}$
  3. $n_{B0}$
  4. `rate_16s` (count of all marked codas of any role in $[t_{\text{start}}(B_0) - 16\text{ s},\; t_{\text{start}}(B_0))$ in the same `REC`)
  5. `other_active_before` (1 if any other-role coda started before $t_{\text{start}}(B_0)$ and ended after $t_{\text{start}}(B_0)$, else 0)
- **Cue model (History + Overlap):** Same ridge regression adding binary `overlap`.
- **Simple repeat benchmark:** Predict $\hat{t}_{\text{start}}(B_1) = \max(t_{\text{start}}(B_0) + I_{\text{prev}},\; t_{\text{cut}} + 0.05\text{ s})$, scored on the same $\log_{10}(t_{\text{start}}(B_1) - t_{\text{cut}})$ scale.
- **Primary metric:** Equal-date mean squared error (MSE) across dates with $\ge 1$ scored turn. Gain = $\text{MSE}_{\text{history}} - \text{MSE}_{\text{history+overlap}}$ (positive favors overlap).
- **Support floor:** At least 5 scored dates and at least 20 turns in each arm (`overlap = 1` and `overlap = 0`). Below this, verdict is **inconclusive (underpowered)**.
- **Candidate pass criteria (all required):**
  1. Equal-date MSE gain $\ge +0.005$;
  2. Positive gain on $\ge 5$ of 7 dates (or $> 60\%$ of scored dates) and consistent sign of the `overlap` slope in all LODO folds;
  3. Gain remains $> 0$ after dropping any single date and refitting;
  4. Within-`REC` permutation control (999 shuffles of `overlap` within each `REC` containing both arms, refitting LODO each time) yields $p < 0.05$;
  5. Survives continuous arrival-lag control (adding $t_{\text{start}}(A) - t_{\text{start}}(B_0)$ to both baseline and cue models).
- **Failure rule:** If support is met and any pass criterion fails (including gain $\le 0$, gain $< +0.005$, $p \ge 0.05$, or sign reversal on dropping a dominant date), **retire** the overlap-phase-reset forecast on these recordings.

## 5. Prespecified sensitivity and verification checks

1. **Continuous arrival-lag control:** Add `lag_A = t_start(A) - t_start(B_0)` to both models to separate acoustic overlap per se from A merely arriving earlier.
2. **Broader clean-reply window:** $t_{\text{cut}} = t_{\text{end}}(B_0) + 1.0\text{ s}$.
3. **Alternate tag per date:** Last tag alphabetically per date (`sw106b`, `sw114b`, `sw119b`, `sw061b`, `sw078c`, `sw085a`, `sw090b`).
4. **Independent implementation:** A second standalone Python script using `decimal.Decimal` timestamps and exact Gaussian elimination (no imports from the primary script) that reproduces all exclusions, counts, per-date MSEs, slopes, and permutation counts.
