# Plan · Do other whales' calls precede more stroking on new tags?

Frozen before any stroking was computed around calls on these tags. Owner: @siriusfreak. Agent: Claude Opus 5.5. Confirms or retires the exploratory signal in [#106](https://github.com/DenisSergeevitch/whales2human/pull/106): there, calls from untagged whales, heard on two tags, were followed by more stroking than the listener's matched situation (9 calls, +0.23 per call, p = 0.004). Stacked on #155.

## Explanations

- **A · Hearing another whale changes swimming.** After a call whose voice is not the wearer's, the wearer strokes more over the next 30 s than at moments of the same tag in the same situation.
- **B · Shared activity.** Calls cluster when the group becomes active. The wearer's **own** calls are then followed by a similar excess, and the effect is not specific to hearing another whale.
- **C · No relation.**

## Data and cues

- Every [S19A](../SOURCES.md#s19a-retagged-deployment) tag with a 10 Hz [S06](../SOURCES.md#s06-depth-and-posture) file and a single-credit voice signature (#71), **except the six tags used in #106** (sw078a, sw078c, sw090a, sw090b, sw091a, sw091b). The quality rule of #128 applies.
- **Other-voice cue.** A non-focal coda whose IPI lies more than 0.10 ms from the wearer's signature.
- **Own-call decoy.** A focal coda within 0.10 ms of the signature.
- Cue time is the end of the coda (`TsTo + Duration`). Episodes: within each cue type and tag, drop cues starting within 30 s of an earlier kept cue of that type.

## Outcome, matching and null (as #106 Stage 2)

- **Outcome.** `y` = fraction of samples stroking in (0, 30] s. Detector and usable record as in #76 and #106.
- **Coverage.** Samples −10 s to +30 s must be usable.
- **Stratum.** Depth band (≤ 30, 30–100, 100–300, > 300 m) × stroking in the prior 10 s × vertical direction over the prior 10 s (ascending below −2 m, descending above +2 m, else level).
- **References.** Moments every 5 s on the same tag in the same stratum, more than 30 s from any coda of either kind, with the same coverage. At least 20 are required; otherwise abstain.
- **Score.** `X = Σ (y − E)`.
- **Null.** Resample a reference per cue, 10,000 draws, `numpy.random.default_rng(2)` for other-voice cues and `default_rng(3)` for own calls. One-sided upper p.

## Decision

- **Support for A:**
  - other-voice p < 0.05;
  - X > 0 on at least 60 % of tags with ≥ 5 scored cues;
  - other-voice mean excess per cue > own-call mean excess per cue.
- **B (activity, not specific):** both p < 0.05, and the other-voice per-cue excess is not above the own-call excess.
- **Fail (retire the #106 signal):** other-voice p ≥ 0.05 with at least 10 scored cues. #106 Stage 1 detected a known response in every 10-cue subset.
- **Inconclusive:** anything else.

Also report:

- per-tag and per-date results;
- the result without the tag with the most cues;
- every abstention by reason.

## Already seen

The movement data on most of these tags have been used by other T01 PRs. #128 and #155 used their depth. Stroking around calls on these tags has not been computed. This is a test on encounters separate from #106's signal, not on new whales: some whales recur across tags.
