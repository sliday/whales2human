# Plan · A matched-rate listener test, checked on a known response first

Frozen before any outcome of this design was computed. Owner: @siriusfreak. Agent: Claude Opus 5.5. Track ID: `[NEW]` until a PR number exists. It builds on #71 (voices), #76 (partner calls and strokes) and #89 (the failed positive control). It is stacked on those branches.

## Why

#89 showed that our usual listener design discards most cues: it requires a particular prior state, then waits for an onset. On sonar and killer-whale exposures it scored 1 of 31. This plan scores almost every cue. Each cue is compared with moments of the same animal **in the same situation** (state, depth, prior movement), instead of discarding cues whose situation differs. **Stage 1** must detect the documented response. Only then does **Stage 2** apply the same design, unchanged, to calls between two tagged whales.

## Stage 1 · Known response ([S23](../SOURCES.md#s23-norway-sonar-states))

- **Cues.** As in #89: a minute whose `experiment` label is an exposure (`SON 05`, `MFAS`, `LFAS`, `LFAS-DS`, `Killer whale sound PB`) or a control (`Control approach`, `Noise control PB`), and whose previous minute exists on the same tag with a different label. Minutes m … m+9 must exist, as must m−5 … m−1. No other eligibility rule.
- **Outcome.** `y` = number of buzz minutes in m … m+9.
- **Stratum.** (`state` at m; any buzz in m−5 … m−1).
- **Expected.** `E` = mean of the same outcome over reference minutes `j` on the same tag. A reference minute is labelled `Baseline`, is in the same stratum, has j−5 … j+9 present, and lies more than 10 minutes from every cue. If fewer than 5 reference minutes exist, use the state alone. If still fewer than 5, abstain.
- **Score.** Deficit `D` = Σ (`E` − `y`); larger means less foraging.
- **Null.** Replace each cue's `y` with the outcome of one reference minute drawn at random from its own reference set. 10,000 draws, `random.Random(0)`. One-sided p = share of null D ≥ observed D.
- **Pass:** exposures p < 0.05 and controls p ≥ 0.05.
- **Fail:** exposures p ≥ 0.05. The design is then not used in Stage 2, and this PR reports the failure.
- **Confounded:** controls p < 0.05 as well. Stage 2 is then not run.
- **Calibration** (only if it passes). For n = 5, 10, 15 and 20, draw 1,000 subsets of the scored exposure cues without replacement (`random.Random(1)`). For each subset, compute p with 1,000 null draws. Report the share with p < 0.05.

## Stage 2 · Partner calls (only if Stage 1 passes)

- **Data and cues.** Exactly #76: three primary days (19 Mar, 31 Mar, 1 Apr 2015) and six listener tags. The cues are voice-confirmed partner calls and third-whale calls, at the end of each call on the listener's clock, with the 30 s episode rule. No eligibility rule beyond usable record from −10 s to +30 s.
- **Stroking.** As in #76 (band-passed `Aw` z-axis, 5 s RMS, per-tag threshold), including the amended usable-record rule.
- **Outcome.** `y` = fraction of samples stroking in (0, 30] s.
- **Stratum at the cue:**
  - depth band: ≤ 30, 30–100, 100–300 or > 300 m;
  - stroking at any sample in the prior 10 s;
  - vertical direction over the prior 10 s: ascending (< −2 m), descending (> +2 m) or level.
- **Expected.** Mean `y` over reference moments on the same tag, every 5 s across the usable record, in the same stratum, more than 30 s from any partner or third-whale cue, with the same coverage. At least 20 are required; otherwise abstain.
- **Score.** Excess `X` = Σ (`y` − `E`). The null resamples reference moments as in Stage 1, with 10,000 draws and `random.Random(2)`. One-sided p = share of null X ≥ observed X.

**Support for A** (a partner call raises the listener's stroking beyond its situation) requires all of:

- partner p < 0.05;
- partner mean excess per cue > third-whale mean excess per cue;
- per-day excess > 0 on at least 2 of the 3 days.

**Fail:** partner p ≥ 0.05, when the Stage 1 calibration reached a pass share of at least 0.8 at a sample size no larger than the number of partner cues scored. That means the design could have seen a response of the documented size.

**Inconclusive:** anything else.

Also report:

- the split by whether the caller was stroking in the 10 s before the call;
- the result without the day with the most cues;
- the per-listener breakdown;
- every abstention.

## Already seen

- Stage 1 data: #89's counts and per-whale buzz shares. #89 never computed this matched-rate score.
- Stage 2 data: #76's eligible-onset counts, its 5 eligible episodes and the depth of partner calls at the cue. #76 never computed the stroking fraction by stratum.
- The strata were chosen from what #76 and #89 showed. That makes the design itself informed by these data, so Stage 2 is **exploratory with respect to the encounters**.
