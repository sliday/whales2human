# Pre-score implementation note

2026-12-23 · @SeiOkami with OpenAI Codex

The date metadata audit found S19A dates encoded as day-month-year, including the literal Hebrew month names מרץ (March) and מאי (May). One tag, sw061b, has both 02-03-2015 and 02-מרץ-2015. The frozen text described normalizing separators and requiring a unique date. Canonicalize those two month names before requiring one calendar date per tag, then emit ISO dates. This preserves the intended grouping without dropping a duplicated spelling. The metadata audit read source headers, tag prefixes and Tag/Date fields. No clock support or prediction outcome was examined.

Before fitting, count the prefix-eligible rows with differing profiles regardless of the personal probability or target label. This upper bound must have at least ten rows on each of five dates for the stricter primary support criterion to be reachable. If it falls short, stop before modelling and run the independent upper-bound count. No gate is changed.


## Algorithm details fixed after the outcome-blind census

The census can count a clock disagreement from geometry and prefix roles without assigning an outcome to the target. The scorer uses the printed primary view and all dates with at least one selected contrast row for the equal-date score. At least five of those dates must each have ten rows with both known outcomes. An overlapping/touching opportunity contributes to the exclusion count and can be tabulated by role outcome, without entering a fit. The per-fold personal bet determines the selection in both real and reconstructed data. Keep a control draw only if all dates contributing to the observed contrast have at least one eligible contrast row under that draw; ignore dates absent from the observed contrast. Use one-sided upper-tail rank (1 + exceedances or ties)/(1 + usable draws) with an upper limit of .05. Re-split a reconstructed segment at ties or gaps over 8 s; never join across its original boundaries.

A positive/negative injection check keeps eight synthetic date groups, each with 400 onsets, cyclic lag steps 1.3, 1.6, 2.3, 2.6, 3.2 and 4.2 s, constant width .8 s and the first four labels 1,2,1,2. Give each date the personal coefficients from one of the first eight observed folds in ISO order. Reset the random seed to 1288 for each synthetic world. Draw a binary role with the personal fitted logit plus zero or one times the end profile. Fit fresh leave-date-out models to these marks. For this diagnostic require mean held-out all-row gain over both personal and onset bets above .01 in the injected world and at most .01 in the null world. It tests the direction of the planned signal with known synthetic assignments. It does not validate biological power on the observed contrast.

Solve the tiny ridge fits by damped Newton with an unconstrained intercept, stopping at gradient infinity norm <1e-9 or step reduction below 1e-12 after at most 100 iterations. If the optimum of a profile coefficient is negative, the constrained solution is the personal fit with profile coefficient zero. Use single-threaded NumPy.


## Correction after the first score

The first scorer calculated prior run length but omitted it from the personal feature vector. The independent backward replay included the frozen feature and found one additional continuation in the primary contrast. The first implementation had 82 selected marks, two supported dates, and equal-date losses .574093 personal and .574093 end. Restored the omitted feature before finalizing the result. Reused the exact personal predictions when the fitted profile coefficient is zero, avoiding numerical differences between mathematically identical models. No eligibility, decision threshold or hypothesis changed.
