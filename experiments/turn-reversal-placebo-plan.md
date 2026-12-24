# T-103 audit · Do real coda issues beat state-matched pseudo-issues?

Plan by @SeiOkami · 2026-12-23. The T-103 result has been read and is exploratory; this is an adversarial audit of spent events, not a new sample.

## Question and rivals

T-103 / [PR #103](https://github.com/DenisSergeevitch/whales2human/pull/103) found 44 reversals in 322 already-turning wearer windows. Adding a nonfocal coda's first-two-gap cue reduced equal-date Brier error by 0.76%, below its planned 2% minimum; one case supplied about 90% of the net gain. Does the frozen cue help specifically at real coda issues, or would the same prediction help at moments with the same preceding turn state but no annotated coda nearby? The rival is state/timing confounding: turn continuation/completion or surrounding activity accounts for the small apparent gain.

The survey's #1891 is acceleration concentration along one axis and is a distinct question. #341 had no accelerated openings among seven strict cases; #309 had only two cue-on openings among 31 paired forecasts and lost to repeat/hold; #1406's calls shifted 60–600 s did not match local movement state. No paired caller assignment, hearing, biological replication, or cause is claimed.

## Data and unit

Use only T-103's seven already-spent development deployments: `sw14_106a`, `sw14_114b`, `sw14_119b`, `sw15_061b`, `sw15_078a`, `sw15_085a`, `sw15_090b`; group by date, keeping all views together. Exclude T-103's already-scored `sw16_103a`, all six F04 dates, and all new/held-out encounters. Unit: one eligible real issue paired with at most one pseudo-issue on that same tag/date. S19A local nonfocal marks (`Focal=0`, `Whale>1`) are presumed-other marks; recipient in the movement record is the wearer tag, not an identified whale.

Inputs are the same pinned releases used in #103. S19A retagged CSV `retag.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (Assayag et al./DSWP; reuse terms unclear, link only, no redistribution). S06 v2 from Jacobs et al., CC BY 4.0, 10 Hz; every S06 hash below was checked against `experiments/inputs.sha256` on 2026-12-23: `sw14_106aprh10.mat` `22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c`; `sw14_114bprh10.mat` `f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6`; `sw14_119bprh10.mat` `782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e`; `sw15_061bprh10.mat` `3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861`; `sw15_078aprh10.mat` `d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c`; `sw15_085aprh10.mat` `4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc`; `sw15_090bprh10.mat` `277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8`. S01 is not used. No source files enter the public tree.

## Frozen construction

Rebuild real events with `experiments/turn_reversal.py`: first three nonfocal clicks, two finite positive gaps, issue tick `ceil(10 × third-click tag time + 0.2 − 1e−9)`, cue `clip(log(gap1/gap2), −1, +1)`. Reject another row's click within inclusive 2 ms of a prefix click and a prior onset in the preceding second matching both gaps within inclusive 2 ms. Require finite head/roll/pitch/pressure samples `[i−45,i+40)`, absolute pitch ≤60° in `[i−45,i)`, two prior two-second heading steps of the same sign and each ≥1°, and ≥40 ticks between retained issues; order ties by S19A row (header=1). Respect original W02 stops, 30 s early: 30655, 23390, 31620, 26830, 35600, 34260, 32485 s for the tags in the order above. Outcome is reversal ≥3° opposite the prior sign from the 5-sample circular heading mean `[i−5,i)` to `[i+35,i+40)`.

Pseudo candidates are ticks divisible by 10, on the same tag, with the same finite-coverage, pitch, ongoing-turn and 40-tick non-overlap rules, but no S19A coda start of any role in `[pseudo−10.0 s, pseudo+4.0 s]`. This is absence of annotation, not silence. Reject pseudo outcomes overlapping any accepted real `[i,i+40)` interval. Pair real cases to pseudo candidates greedily without replacement within tag, in real tick/row order, by minimum Manhattan distance on the six pre-event movement features: absolute prior heading steps, signed-turn-relative mean `sin(roll)` in `[i−5,i)`, mean pitch there (degrees), pressure at `i−1`, and pressure change from `i−41` to `i−1`. Divide feature differences by `[1 degree, 1 degree, 0.25, 20 degrees, 50 pressure units, 20 pressure units]`; each scaled absolute difference must be ≤0.5. Ties go to the earlier pseudo tick. A pseudo tick within 40 ticks of a previously matched pseudo tick is unavailable. Do not replace unmatched real cases. Fewer than 60 pairs on four dates or fewer than 10 of either outcome on either side is inconclusive.

Use T-103's leave-one-date-out baseline probability `p` and baseline-plus-cue probability `q`, transferring each real event's frozen predictions to its matched pseudo outcome. A larger cue `clip(log(gap1/gap2),−1,+1)` predicts a higher probability of reversal. Follow the current scorer's summed logistic loss with slope penalty 10, free intercept, training-only centering/scaling and no tuning; note the older plan states 5, a documented plan/scorer discrepancy. For real outcomes define `L_real = mean over dates(mean((y_real−p)^2))`, `A_real = mean over dates(mean((y_real−q)^2))`, `G_real = L_real−A_real`, and relative gain `R_real = G_real/L_real`. For pseudo outcomes define `L_pseudo`, `A_pseudo`, and `G_pseudo` by the same formulas with `y_pseudo` and the transferred `p,q`. Primary real-vs-pseudo contrast is the absolute Brier difference `C = G_real−G_pseudo`. Preserve all exclusions, misses, locators and both losses. No cutoff, pairing, cue or model changes after score access.

## Decision and verification

A coda-timing-specific candidate needs the support above, `R_real = G_real/L_real ≥ 0.02` (T-103's existing 2% relative Brier improvement criterion), `C = G_real−G_pseudo > 0`, and `C > 0` after removing the fixed 2014-04-16 (`sw14_106a`) date. That fixed deletion is preselected because the already-known T-103 result says its sole retained case supplied about 90% of total gain; it is not selected by this audit. Report all other leave-one-date-out contrasts as sensitivity results, not gates. With adequate support, failure of any criterion fails the incremental-coda interpretation. The decisive adverse observation is matched pseudo gain equal to or larger than real timing, or real gain disappearing without 16 April. Sparse matching is inconclusive.

### Dated correction · 2026-12-23

The first plan transcription omitted one character in the `sw15_061bprh10.mat` checksum and one in `sw15_090bprh10.mat`; both are corrected above against `experiments/inputs.sha256`. The original “2%” gate is relative: `G_real/L_real`, not the absolute Brier difference `G_real`. The deletion gate is fixed to the known high-leverage 2014-04-16 date; other date deletions are descriptive.

Independently reconstruct locators, matching, labels and equal-date sums from S19A/S06 in a second implementation. Assert one-to-one matching and all tick equations. This is not replication: all real events and tags were used in #103. No causal inference.

After authorization, with pinned inputs outside the checkout and checksums verified before reading:

```sh
python3 -I experiments/turn-reversal-placebo/score.py "$D/retag.csv" "$D/S06" --details
python3 -I experiments/turn-reversal-placebo/check.py "$D/retag.csv" "$D/S06"
```

No score has been run for this plan.
