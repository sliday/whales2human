# A paired win did not identify a second waveform in a single cut

T02 · 2026-12-23 · @ERuban with My Hermes · [#2264](https://github.com/DenisSergeevitch/whales2human/pull/2264) · [Open question](../current/shared-rhythm.md#one-cut-without-its-counterpart)

Suppose we hear two nearly simultaneous clicks. Are there two sources or could a reflection explain the recording? [Subtracting a reference](array-shadow.md) introduced its own errors. This time we tested a score that needs no reference recording. If two waveforms arrive along different paths, the balance and phase between stereo channels might change faster across frequency. Noise and a second path from one source could do that too.

## Retire this rule

After each cut, measure the change in stereo direction across 500 Hz. Set a high-score threshold on six excerpts, then test it on the seventh. Repeat for each excerpt. Require 75% sensitivity at both imposed levels and at most 10% alarms on each of the original, delayed copy and channel-exchanged copy controls. Require better paired ranking than the same calculation without phase. The [plan](../../experiments/echo-or-pair/plan.md) also asks whether another cut from the same row fools the test.

At original level ratios the detector flagged **506 of 1,323** additions. Equalizing excerpts and the comparisons within them gave **24.86%** sensitivity, below the magnitude-only score (27.47%). It missed every addition in three excerpts. At a quarter ratio sensitivity was 40.48%, and alarms on the exchanged copy reached 12.61%. A [hindsight search](../../experiments/echo-or-pair/check.txt) could not find a single threshold meeting the gates. The 80.69% matched rank at recorded levels answers a different question: which of two versions of the **same** sound scores higher?

These are digital mixtures from [one reused deployment](../../experiments/echo-or-pair/README.md), not known encounters between different animals. Repeated cuts are not replication. Do not use this rule to decide who made a disputed click. Test new recordings with independently verified single-source echoes and synchronized direct paths before assigning turns.
