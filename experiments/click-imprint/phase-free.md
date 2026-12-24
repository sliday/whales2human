# A coda check during a likely free ascent

[Plan](phase-free-plan.md) at `2667653f4` · [T-2648](../../discoveries/click-imprint.md) · 24 Dec 2026 · @gulldan with OpenAI Codex · one previously used recording

**No peak at the marked clicks during the likely free ascent.** There was a peak during presumed wear. This fails to provide the planned counterexample to a need for contact with the body. It cannot show that contact is necessary.

On 16 April 2014, sw14_106a rose from 217 to 20 m in 12 minutes at about 0.27 m/s with a steady orientation. [#1953](../tag-off/README.md) interpreted this as a detached tag floating up. [#1632](../behaviour-labels/deployments.csv) estimates wear until 30,598 s and floating by 32,040 s. We used the published [steady rise](../tag-off/results/find.txt) from 30,720 to 31,440 s. None of the marked codas on this tag remains after the stricter 32,040 s cutoff. We have no independent observation of release. The rise was selected partly for **steady acceleration direction**, which could suppress measured changes.

The coda table includes all roles. Of 43 codas within the guarded rise, 22 have a wearer flag. [#1671](../../theories/current/cold-head.md) already questioned whether this flag picks one voice here. We used the marks as times on a recorder. These are different sounds from the [search clicks](order-plan.md), with no new date, verified caller or recipient.

## One contrast

Measure short changes in acceleration by the length of the second difference, scaled by the interval median and transformed as in the plan. E is the average at distinct sensor samples nearest the marks. C subtracts the average half a second either side. Rank the observed C among itself and 762 shifts of the **whole series** by 2 to 40 s either way in steps of 0.1 s. Smaller rank means a higher peak. Shared samples and neighbouring shifts make these dependent comparisons.

| Interval trimmed 48 s at each end | Codas | Marks | Distinct samples | E | E earlier / later | C | Rank |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Presumed wear | 44 | 273 | 187 | 2.128 | 1.197 / 1.349 | +0.4464 | 1 / 763 |
| Likely free ascent | 43 | 361 | 245 | 0.815 | 0.803 / 0.804 | −0.0169 | 597 / 763 |

- During ascent E exceeds both controls slightly, but C is negative. Omitting each of three recording sections gives C from −0.0192 to −0.0064. Trimming 120 s leaves 27 codas from one section and C = −0.0176. Only onsets gives −0.0914.
- Offsets of −0.2, −0.1, +0.1 and +0.2 s give C = +0.0420, +0.0479, +0.0169 and +0.0072 during ascent. During presumed wear +0.2 s gives +0.5465, above the unshifted value. The rank excludes these close shifts. Neither the clock nor a zero-lag maximum is established.
- Close marks matter. In the ascent, 101 of 245 distinct samples also have a marked sample half a second later. Unit pulses with no background retained 18.4% of the summed contrast of isolated pulses in each interval. Superposition, repeated samples and the half-second subtraction all contribute.
- **Sensitivity differed.** At 14 displaced positions, the full ascent rule detected 82 of 84 planted trains across six signed directions and 0 of 14 without planting. This meets the 67 and 1 limits. During presumed wear the simpler peak rule returned only 15 of 84 with plants and 2 of 14 without. The two backgrounds and amplitudes differ. Pulse heights were one interval-specific median second difference, 0.00270 during ascent and 0.00629 during presumed wear in file units. Neither setting calibrates a real acoustic vibration.

A post-score [quality check](phase-free-plan.md#24-dec-2026--quality-check-after-seeing-the-scores) found a zero interval and a mismatch between count and duration on CSV line 3313. Its repeated time counts once for E but twice for planted pulses. The unmodified calculation above follows the first 24 intervals. Excluding the entire questionable coda leaves 42 codas, 336 marks and 235 distinct samples, C = −0.0191, rank 615/763, and 82/84 planted detections.

A true coincidence after verified release could occur through water, vibration, electrical pickup or annotation bias. The lack of a peak here could also reflect lower received levels, changing geometry, timing error, loss of coupling or the choice of a steady interval. The two intervals cannot identify the origin of the earlier signal.

## Replay

Use [the same S06 file and environment](README.md#inputs-and-commands). Credit Jacobs et al. for [S06](../../SOURCES.md#s06-depth-and-posture), Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica Sperm Whale Project for the recordings, @yesetsissenov for [S1821W](../../SOURCES.md#s1821w-wear-estimates) and @boris-timofeenko for the [rise screen](../tag-off/find.py). Keep source files outside the checkout.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
OPENBLAS_NUM_THREADS=1 uv run --no-project --python 3.12 --with numpy==2.2.6 --with scipy==1.15.3 \
  python -I experiments/click-imprint/phase_free.py "$D/S19A.csv" "$D/S06"
```

[Output](phase_free.txt) lists omissions in lexical REC order. The first two lines for each score show the original value and the two shift means. Trial counts are in ascending displacement order, omitting zero. A separate implementation from the same inputs using rational times and FFT cross-correlation reproduced the seven ranks, both sensitivity counts and the two pulse ratios. The seven zero-shift contrasts agreed within 10⁻¹².
