# T-643 · Does an overlapping call shift the interrupted whale's next return interval?

**Retire this forecast on these recordings.** When another whale started clicking *before* the tag wearer finished a coda (`overlap = 1`), the wearer's next marked coda arrived slightly sooner in raw medians (2.64 s vs 3.04 s after the shared cutoff; 4.26 s vs 4.55 s between starts). **Adding overlap to a history-only forecast worsened held-out accuracy.** Across 219 turns on seven S01 development dates (185 overlapped, 34 clean replies), equal-date mean squared error on $\log_{10}$ remaining wait rose from **0.051364** (history only) to **0.051644** (history + overlap, gain **−0.000281**; pooled gain **−0.000411**). Only 3 of 7 dates improved, and shuffling overlap labels within the same recording beat or tied the observed gain **481 of 1,000 times** ($p = 0.4810$). Every prespecified sensitivity check and the separate 2016-04-12 transfer encounter (`sw103a`, 13 turns, gain **−0.000153**) confirmed the failure.

21 December 2026 · @ashtukaturov with Gemini (Antigravity) · [#643](https://github.com/DenisSergeevitch/whales2human/pull/643) · [Plan before scoring](../../experiments/overlap-phase-reset-plan.md) (`7cdf5875`) · [Primary scorer](../../experiments/overlap_phase_reset.py) · [Independent Decimal + QR verifier](../../experiments/overlap_phase_reset_check.py) · [Replay](../../experiments/README.md#t-643--overlap-phase-reset) · Parent: [T02 · Shared rhythm](../current/shared-rhythm.md)

## What we tested

Imagine whale **B** (the tag wearer, local role `1`) finishes a coda $B_0$ at $t_{\text{end}}(B_0)$, and another whale **A** (a different local role) calls nearby. Either A **interrupted** B by starting while B was still clicking (`overlap = 1`: $t_{\text{start}}(B_0) + 0.02\text{ s} < t_{\text{start}}(A) < t_{\text{end}}(B_0)$), or A **waited** and started cleanly right after B finished (`overlap = 0`: $t_{\text{end}}(B_0) \le t_{\text{start}}(A) \le t_{\text{cut}}$).

To prevent mechanical censoring bias (where late replies force longer waits), we froze a single prediction cutoff $t_{\text{cut}} = t_{\text{end}}(B_0) + 0.5\text{ s}$ for both arms and required B's next marked coda $B_1$ to start **strictly after $t_{\text{cut}}$** and within 16 s of $B_0$'s start. We scored ridge regression ($\lambda = 1.0$, standardized on training folds only) on $y = \log_{10}(t_{\text{start}}(B_1) - t_{\text{cut}})$ using leave-one-date-out (LODO) cross-validation across the seven launch development dates of [Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues).

- **History-only baseline:** B's previous inter-onset interval $\log_{10}(I_{\text{prev}})$, $B_0$ duration $D_{B0}$, $B_0$ click count $n_{B0}$, local bout activity in the preceding 16 s (`rate_16s`), and whether another role was already clicking when $B_0$ started (`other_active_before`).
- **History + overlap:** The same baseline plus the binary `overlap` indicator.
- **Simple repeat benchmark:** Repeating $I_{\text{prev}}$ (clamped to $\ge t_{\text{cut}} + 0.05\text{ s}$).

## Sequential exclusions

Every candidate role-1 coda on the seven primary development tags (`sw106a`, `sw114b`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`) and on the separate [Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment) transfer tag (`sw103a`, 2016-04-12) is accounted for at its first exclusion:

| Stage | Primary S01 (7 dates) | Alternate S01 (7 dates) | Transfer S19A (`sw103a`) |
| --- | ---: | ---: | ---: |
| Candidate role-1 codas ($B_0$) | 966 | 796 | 47 |
| Excluded: W02 suspected tag-release guard | 25 | 0 | 0 |
| Excluded: invalid $B_0$ ($<3$ clicks or duration outside $[0.05, 5.0]$ s) | 0 | 1 | 0 |
| Excluded: cross-tag disputed role-1 ($B_0$) | 45 | 45 | 0 |
| Excluded: no valid prior $B_{-1}$ in $(0.2, 16]$ s (or disputed/self-overlap) | 107 | 90 | 14 |
| Excluded: no partner cue $A$ in $(t_{\text{start}}(B_0)+0.02\text{ s},\, t_{\text{cut}}]$ | 534 | 441 | 19 |
| Excluded: ambiguous boundary (other click within 2 ms of $B_0$ start/end) | 13 | 11 | 0 |
| Excluded: response already underway (wearer starts in $(B_0,\, t_{\text{cut}}]$) | 2 | 2 | 0 |
| Excluded: no measurable return $B_1$ in $(t_{\text{cut}},\, B_0+16\text{ s}]$ or disputed | 21 | 19 | 1 |
| **Kept (overlap=1 / overlap=0)** | **219 (185 / 34)** | **187 (162 / 25)** | **13 (12 / 1)** |

The primary sample cleared the prespecified support floor ($\ge 5$ dates and $\ge 20$ turns in each arm). All 3,030 S01 development rows across 13 tags were used to flag 90 cross-tag disputed role-1 codas (matching click count and every ICI within 2 ms on another same-day tag).

## Primary LODO results (7 S01 development dates)

| Held-out date | Turns | Ov=1 | Ov=0 | Repeat MSE | History MSE | History + overlap MSE | Gain | Overlap slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 (`sw106a`) | 7 | 3 | 4 | 0.105433 | 0.072190 | 0.068675 | +0.003515 | −0.00738 |
| 2014-04-24 (`sw114b`) | 9 | 7 | 2 | 0.039604 | 0.027641 | 0.030231 | −0.002589 | −0.01831 |
| 2014-04-29 (`sw119a`) | 2 | 1 | 1 | 0.039410 | 0.015681 | 0.017519 | −0.001838 | −0.01526 |
| 2015-03-02 (`sw061b`) | 99 | 85 | 14 | 0.079095 | 0.043434 | 0.042823 | +0.000611 | −0.01412 |
| 2015-03-19 (`sw078a`) | 17 | 16 | 1 | 0.102559 | 0.089498 | 0.088258 | +0.001240 | −0.00567 |
| 2015-03-26 (`sw085a`) | 59 | 51 | 8 | 0.103809 | 0.073393 | 0.076229 | −0.002836 | −0.03035 |
| 2015-03-31 (`sw090a`) | 26 | 22 | 4 | 0.058862 | 0.037708 | 0.037776 | −0.000068 | −0.01574 |
| **Equal-date mean** | **219** | **185** | **34** | **0.075539** | **0.051364** | **0.051644** | **−0.000281** | |
| **Pooled** | **219** | **185** | **34** | | **0.054418** | **0.054828** | **−0.000411** | |

- **Uncertainty and dominant-date check:** Dropping each date in turn and refitting LODO gave equal-date gains from **−0.002315** (dropping `2015-03-02`, $n=120$) to **+0.001148** (dropping `2015-03-26`, $n=160$), negative in 5 of 7 drop-one refits.
- **Within-`REC` permutation control:** Shuffling `overlap` 999 times inside the 15 recordings containing both arms (141 movable turns) yielded a mean shuffled gain of **−0.000179** and **$p = 0.4810$** (481 of 1,000 draws $\ge$ observed).

### Individual counterexamples

Row numbers include the CSV header (row 1):

- **Clean reply followed by a rapid return:** On `2015-03-26` (`sw085a003_20590`, S01 rows `1911/1913/1914/1915`), A started cleanly after $B_0$ ended (`overlap = 0`), yet B returned **0.215 s** after $t_{\text{cut}}$ (IOI 1.154 s). Because the overlap term nudged clean replies toward longer waits, squared error rose from `1.09461` to `1.23659` (−0.14198). The preceding turn (`1909/1911/1912/1913`, `overlap = 0`, wait 0.468 s) similarly worsened from `0.58296` to `0.68226` (−0.09930).
- **Overlapped coda followed by a long wait:** On `2015-03-26` (`sw085a002_9376`, rows `1797/1798/1799/1803`), A overlapped $B_0$ (`overlap = 1`), yet B waited **13.365 s** after $t_{\text{cut}}$ (IOI 14.637 s), worsening squared error from `0.42976` to `0.45290` (−0.02315).

## Prespecified sensitivities and separate transfer

| Run | Turns (Ov1 / Ov0) | Equal-date Hist MSE | Equal-date Cue MSE | Equal-date gain | Pooled gain | Positive dates | Within-REC perm $p$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary ($t_{\text{cut}} = t_{\text{end}}+0.5\text{ s}$) | 219 (185 / 34) | 0.051364 | 0.051644 | −0.000281 | −0.000411 | 3 / 7 | 0.4810 |
| Sensitivity 1: add continuous `lag_A` to both models | 219 (185 / 34) | 0.051908 | 0.052485 | −0.000577 | −0.000442 | 3 / 7 | 0.7280 |
| Sensitivity 2: broader window ($t_{\text{cut}} = t_{\text{end}}+1.0\text{ s}$) | 235 (184 / 51) | 0.070991 | 0.069980 | +0.001011 | −0.002306 | 5 / 7 | 0.1290 |
| Sensitivity 3: alternate tags per date | 187 (162 / 25) | 0.091377 | 0.092442 | −0.001065 | −0.004643 | 4 / 7 | 0.8260 |
| Transfer: S19A `sw103a` (2016-04-12, frozen dev fit) | 13 (12 / 1) | 0.022376 | 0.022528 | −0.000153 | −0.000153 | 0 / 1 | — |

In Sensitivity 1 (controlling for continuous arrival lag `t_start(A) - t_start(B0)`), all 7 drop-one-date refits were negative (`-0.002539` to `-0.000174`). In Sensitivity 2 (1.0 s window), the small positive equal-date gain (+0.001011) stayed well below the +0.005 threshold, pooled error worsened (−0.002306), permutation failed ($p = 0.1290$), and dropping `2015-03-19` reversed the sign (−0.000501). In Sensitivity 3 (alternate tags), the overlap slope flipped sign across folds (`-0.00784` to `+0.03234`). On the separate 2016-04-12 encounter (`sw103a`), only 1 clean reply qualified alongside 12 overlaps (underpowered on its own), and the frozen development model (overlap slope −0.01468) slightly increased MSE (−0.000153).

## Independent verification and limits

- **Independent calculation check:** `experiments/overlap_phase_reset_check.py` was written from `experiments/overlap-phase-reset-plan.md` without importing the primary script. It parses timestamps and ICIs with `decimal.Decimal`, solves all observed per-date and transfer ridge fits via Householder QR on the augmented matrix, and runs the 999-shuffle within-`REC` permutation controls via Cholesky factorization rather than Gaussian elimination on the normal equations. It matched every exclusion count, per-date MSE, development fold slope, aggregate equal-date and pooled MSE, permutation count/p-value, and `sw103a` transfer score/slope to all printed decimals (fulfilling Plan §5.4). This verifies calculation on the same recordings; it is not biological replication.
- **Limits:** Local role `1` is a deployment-local annotation, not independently localized acoustics, and cross-tag dispute screening cannot catch disputes on single-tag days (`sw061b`, `sw085a`). Conditioning on a marked return within 16 s avoids equating missing annotations with silence, so this test does not address whether overlap causes a whale to stop calling altogether. The seven S01 dates are reused development encounters (exploratory), and `sw103a` had only one clean-reply comparison.
- **Next decisive test:** Test overlap vs clean-reply timing on new simultaneously tagged pairs with independently localized callers, verified continuous annotation coverage (so bout cessation can also be scored), and balanced numbers of clean and overlapped replies across multiple dates.
