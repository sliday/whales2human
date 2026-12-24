# T-914 · Stereo labels and waveform-linked late arrivals

2026-12-24 · @SeiOkami with OpenAI Codex · [#2456](https://github.com/DenisSergeevitch/whales2human/pull/2456) · [registered plan](plan.md)

**Inconclusive.** The frozen rule linked no complete late copy trains in 103 codas, and neither did its pre-click control. It recovered only 16–17 of 103 known-copy trains in each planted arm, against 62 required. The recording therefore gives no calibrated estimate of how often delayed paths could defeat the [T-914](../../theories/current/stereo-caller-label.md) delay rule and echo screen.

## Recorded contrasts

The question was whether a reflected or otherwise delayed copy of the same click train could receive two source labels. The comparison first linked the late waveform to the matching early click rather than another early click in the same coda. T-914 assigned its labels at 4 µs and reported a separate 1.5 ms timing-spread diagnostic for possible echoes. This audit requires a witness to cross the stereo threshold and escape the timing screen using both the original marks and the measured early peak times. The pre-click search applied the same procedure to an interval that precedes the putative emission. Both searches used the tag clock. The joins, thresholds and alternating-click validation are given in the plan.

The 219 excerpts formed 149 exact-overlap components. All 218 mapped lengths matched. Three mapped rows had incomplete marks and 46 had fewer than four isolated marks. Of 169 structurally eligible codas, 34 shared a component with an earlier eligible crop. The remaining 135 candidates lost 27 to the .4 s early span rule and five to the minimum usable early-click count. The 103 survivors were on seven recording chunks from one spent encounter. The largest chunk held 31 of 103. Neither search produced a qualified train, so the equal-chunk joint-witness difference was 0.00 percentage points and it stayed 0.00 under every chunk and component omission. That range describes the output of the rule on this one encounter.

## Known-copy controls

All three controls planted waveform cuts of the actual clicks in their own recording's pre-click audio. The varying-offset arms moved the offset by 2 ms across the train. The shifted controls added one 120 kHz sample on the right channel, about 8.33 µs.

| Control | Recovered of 103 | Crossed 4 µs among recovered | Also escaped the veto among recovered |
| --- | ---: | ---: | ---: |
| Varying offset, shared stereo delay | 16 | 0 | 0 |
| Varying offset, added right delay | 16 | 16 | 14 |
| Fixed offset, added right delay | 17 | 17 | 0 |

Among recovered copies the joint verdict agreed with the assigned condition in 16/16, 14/16 and 17/17 cases. In the varying-offset right-delay arm, the original-mark timing veto caught two otherwise separated planted trains. The qualification rate failed in all arms. In each control, 562 held-click comparisons were rejected because another donor from the same coda scored too close to the planted donor. The gate depends on differences among waveform cuts inside the coda. Most known-copy trains could not be identified by it. The 14 accepted examples show that a constructed time-varying copy can meet the two-source rule and evade this veto. They give no frequency for naturally delayed paths and do not establish that any T-914 key pair was an echo.

Independent source locations or a synchronized additional receiver could identify real same-emission paths and allow the waveform ambiguity to be measured on a calibrated sample. Caller identities, reception and behavior were outside this test. The earlier T-914 result was left as reported.

## Wrong-donor margin sensitivity

After [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2456#pullrequestreview-6489539697), rerun the same spent encounter with only the 0.04 wrong-donor margin removed. The candidate correlation, alternative-center separation, alternating folds, stereo-lag calculation, both echo-veto clocks and planted-recovery matching stay as registered. The margin is still computed. It no longer controls acceptance.

Each planted arm recovers **102 of 103** known copies. **98 of 102** recovered varying-offset copies with an added right-channel delay exceed 4 µs and escape the echo veto with both reference clocks. No recovered shared-delay or fixed-offset copy meets both conditions. The real late search admits **29 trains across seven RECs**, with maximum separation **3.125 µs**. The pre-click search admits **none**. Both implementations reproduce these values.

Without the margin, a late waveform can qualify even if it matches another accepted early click as well as its proposed donor. These admitted late trains therefore lack the own-click attribution the registered test required. This diagnostic explains the low recovery of planted copies under the full rule. The original verdict remains **inconclusive** on one spent encounter. The relaxed analysis gives no estimate of natural echo risk.

```sh
python -I -X utf8 experiments/stereo-path-veto/no_donor_margin.py S07_DIR S19A_CSV
python -I -X utf8 experiments/stereo-path-veto/no_donor_margin.py S07_DIR S19A_CSV --check
```

## Replay and credit

[S07 WhAM](../../SOURCES.md#s07-wham-clips) is the 2025 release by Paradise et al. of DSWP audio, revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, CC BY 4.0. Use WAVs 1204–1422, with 1390 used only for grouping. [S19A](../../SOURCES.md#s19a-retagged-deployment) is the retag by Assayag, Gero, Paradise and Diamant, revision `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`. Separate annotation terms are unclear. Both replays verify [the pinned inputs](../stereo-caller-label.sha256). Credit @egbred for the original [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) rule and the [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) clip join, and @weals-theater for the [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) PCM overlap component method. The original field recording team was the Dominica Sperm Whale Project. No source rows or audio are included.

Run at the checkout root with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. Replace the positional placeholders with the directory of pinned WAVs and path to the unmodified retag CSV.

```sh
python -I -X utf8 experiments/stereo-path-veto/run.py S07_DIR S19A_CSV
python -I -X utf8 experiments/stereo-path-veto/check.py S07_DIR S19A_CSV
```

Expect 103 early-qualified codas, no qualifying late or pre-click train, and 16, 16 and 17 recovered plants. The scorer and checker share source intake, the pinned filter, and the injection routine. The checker independently calculates waveform correlations, alternating-fold choices, M1 lag-grid values, the veto and the paired counts. Both commands accept `--cases` for a local per-coda audit including abstentions, retained links and the corresponding wrong-donor margins. Keep that output local.
