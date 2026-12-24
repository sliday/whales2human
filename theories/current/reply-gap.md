# T-124 · Whales avoid replying within two seconds, and travel time does not explain it

**Question.** Sharma et al. (2024) call a coda that another whale starts within 2 s of the previous one a "turn". Under a within-whale null, such quick replies are *rarer* than chance (Cordivari 2026). Is that a real timing rule, or an artefact of sound travel time?

**Answer from tags.** It is real in the direction that carries no travel time. When the tagged whale itself replies, the tag records its true gap after hearing the other call. Those quick replies occur at **0.49 times the chance rate** (95 % date interval 0.36–0.61). When another whale replies, the rate is the same (0.50). Whales wait more than about 2 s. Overlaps look 1.7 times more common than chance, but that part depends on codas that start almost together with the wearer's (see the addendum below). The gap is in the timing, not in the recording.

## Why a tag can tell

A tag records its wearer's codas as they are made, and another whale's codas as they reach the wearer, which is when the wearer hears them. In direction **W** (the wearer replies), the measured gap is the wearer's own gap after hearing. In direction **N** (another whale replies), the measurement adds the round trip of the sound.

## Result

The [plan](../../experiments/reply-direction-plan.md) was frozen before any reply rate was computed by direction. The [S19A](../../SOURCES.md#s19a-retagged-deployment) table was used, with wearer codas checked by voice ([#71](https://github.com/DenisSergeevitch/whales2human/pull/71)). Adjacent wearer/other coda pairs within 10 s on the same tag were compared with a null that permutes each speaker's own intervals within each bout. Ten dates had at least 10 pairs in each direction.

| | Turns (0–2 s), observed / expected | O/E [95 % date bootstrap] | Overlaps O/E |
| --- | --- | --- | --- |
| **W · wearer replies** | 144 / 291.8 | **0.49** [0.36–0.61] | 1.71 |
| **N · another whale replies** | 144 / 287.3 | **0.50** [0.32–0.62] | 1.66 |

Difference between directions: Δ = −0.02 [−0.16, +0.33]. Without sw061b, a third of the data: 0.46 and 0.42. Without the voice check: 0.49 and 0.51. **Planned verdict: A (avoidance in both directions).** A second implementation written only from the plan reproduced every count (0.495 and 0.504).

## Challenges, and one correction to the plan

Three independent reviewers tried to break the result.

- **The null.** Circular shifts of either speaker's series, rigid shifts of ±2–5 s and ±2 s jitter all give the same or stronger depletion (0.44–0.50), equal in both directions. Only ±1 s jitter, which barely moves codas relative to a 2 s window, is weaker (0.72).
- **Where the gap lies.** In fine bins, gaps of 0–0.25 s occur at the chance rate (O/E 0.92 W, 0.81 N). The depletion is at 0.25–2 s (0.35–0.59), and 2–3 s returns to chance. No coda in the table swallows a reply: only 4 of 3,590 have an internal interval over 0.75 s. Pairs between two *untagged* whales show the same dip.
- **The logic.** The plan stated that the travel-time explanation predicts a positive difference between directions. **That sign was wrong.** A delay would push direction N's many overlaps into the 0–2 s window, *raising* N's turn rate. Shifting the W gaps by the round trip predicts N turn O/E of 0.67 at 250 m, 0.91 at 500 m and 1.21 at 1 km. The observed 0.50 and Δ ≈ 0 rule out a delay-shifted copy of the same behaviour beyond about 250 m. Below about 150 m the test cannot separate anything, but such short delays could not explain the gap either. The rejection of travel time rests on direction W alone, which carries no delay, and that is the stronger argument.

**Strongest remaining caveat.** 446 "other" codas start within 0.5 s of a wearer coda's start. If some are echoes or wearer codas labelled as another whale, they inflate overlaps and deepen the dip. Removing all of them, which also removes genuine overlaps, weakens the dip to 0.67 (W) and 0.70 (N); removing those within 1 s gives 0.75 and 0.78. The direction of the effect survives every cleaning. Its size depends on how near-coincident codas are assigned.

## Replication on 2018 tags (new encounters)

The [plan](../../experiments/reply-direction-2018-plan.md) was frozen before any reply timing was computed on these sheets. The method is unchanged. The data are the [S04](../../SOURCES.md#s04-may-recordings) worksheets: tags sw140a, sw140b and sw143a, May 2018, annotated by the Haifa team. These encounters are not in S19A.

| | Pairs | Turns, observed / expected | O/E [95 % recording bootstrap] | Overlaps O/E |
| --- | ---: | --- | --- | --- |
| **W · wearer replies** | 116 | 28 / 44.5 | **0.63** [0.35–0.89] | 1.54 |
| **N · another whale replies** | 118 | 34 / 43.4 | **0.78** [0.62–1.05] | 1.05 |

**Planned verdict: inconclusive.**

- **The delay-free direction replicates.** The wearer's own quick replies are depleted on new encounters, and that direction is the one that rules out travel time.
- **The other direction does not reach the bar.** Its interval includes 1. Overlap excess is clear only for W.
- **The voice check matters.** Without it, both directions pass the replication rule (W 0.62 [0.32–0.83], N 0.80 [0.66–0.96]), mostly because of one recording, sw140b_25.
- **Coverage.** Only 15 of 27 recordings contribute pairs. 243 rows, every row of 8 sw140b recordings, have no `Focal` label, and 4 recordings contain only wearer codas.
- **Limits.** There are two dates and three tags, and the bootstrap over recordings is optimistic.
- **Independent check.** A second implementation written only from the plans gave W 0.638 and N 0.810, with the same verdict.

## Addendum · near-coincident codas: no copied sequences; the overlap excess is fragile

The [plan](../../experiments/near-overlap-plan.md) was frozen before the comparison. It looks at the 440 "other" codas (with an IPI) that start within 0.5 s of a wearer coda.

- **No matching complete sequence.** A reflection would copy the wearer coda's gaps. None of the 440 near codas matches its nearest wearer coda as a complete sequence: same click count and every gap within 2 ms. That includes the 114 that start within 0.1 s. Widening the tolerance gives 0 matches at 5 ms, 8 at 10 ms and 37 at 20 ms. The check compares only the nearest start, requires equal click counts, and could miss a reflection with a missing or extra mark, so it does not exclude every echo.
- **A small mislabel excess.** 38.0 % of near codas sound like the wearer (within 0.10 ms), against 32.8 % of the other codas (ratio 1.16, one-sided Fisher p = 0.023). That is far below the twofold threshold. **Planned verdict: inconclusive.** A third of all "other" codas lie within 0.10 ms of the wearer anyway, so the voice test is weak on several tags. *Later (2026-12-24):* on two stereo hours of 2 March 2015, 24 of 28 overlapping voices that sound like the wearer come from another direction ([T-2524](second-voice.md), [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)).
- **Effect on the result** (computed by the independent implementation):
  - Removing the 167 same-voice near codas leaves turns at 0.56 and 0.57 (verdict still A).
  - Removing all 446 near codas leaves turns at 0.67 and 0.70.
  - The overlap excess, however, falls from about 1.7 to 1.4–1.5, and to 0.8–0.94 without all near codas.
  - **The turn depletion is robust; the overlap excess depends on these near codas.**
- **Independent check.** A second implementation written only from the plans reproduced every count.

## What this means

- "Turn-taking within 2 s" should not be used as evidence that whales answer each other promptly. In these data they do the opposite.
- The robust part is "wait": quick replies at 0.25–2 s are depleted, including for the tagged whale's own replies. The "overlap" excess is not robust (see the addendum). This is a timing rule about *when* to call, not evidence about meaning.
- The same recordings as S01 are re-used here. This is a reproduction and a new control, not a replication. A replication needs new encounters.

**Next test.** The 2018 S04 tags are already scored above. Score the same frozen split on deployments outside both S19A and S04, for example later DSWP or Project CETI tag records with coda annotations. Where two tags overlap, bin reply pairs by caller–listener distance (under 100 m, 100–500 m, over 500 m) from the arrival-time offset of shared codas. Binning by distance follows a meerkat study, which used GPS collars and bins up to 50 m; these limits are ours (Demartsev et al. 2024, *Phil Trans R Soc B*, [doi:10.1098/rstb.2023.0188](https://doi.org/10.1098/rstb.2023.0188)). Travel time predicts direction N turns rising with distance; a waiting rule predicts no change.

[Plan](../../experiments/reply-direction-plan.md) · [Replay](../../experiments/README.md#reply-direction) · [Log](../../LOG.md)
