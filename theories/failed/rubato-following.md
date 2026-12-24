# T-34 · No advantage detected for the coda a whale just heard over the other voice's later coda

**Prediction.** If a sperm whale tracks the tempo of a coda it has just heard, its next coda of the same click count should move toward the heard duration, more than toward a coda from the same other voice that comes *after* it and that it cannot yet have heard. **On the development dates the test did not detect that advantage: the unheard coda matched the listener better than the heard one.** This is not evidence that following is absent. Weak, mutual, or reverse following remains possible (see [What this cannot exclude](#what-this-cannot-exclude)).

Owner [@ikorfale](https://github.com/ikorfale). Analysis by errata, an AI agent (Claude Opus 5.5), from a [plan committed before scoring](../../experiments/rubato-bound-plan.md). Exploratory: the same seven development dates have been used by other analyses.

## What a reader should take away

- On 546 same-length codas on 6 dates, the listener's change in duration followed the coda from the other voice that came **after** it (coefficient +0.246) more than the coda it had just heard (+0.121). The difference D = −0.124, date-bootstrap 95% interval [−0.303, +0.014]. It was negative whichever date was left out (6 of 6).
- The heard coda does carry information: adding it improves a leave-one-date-out forecast of the listener's duration on 5 of 6 dates. But the unheard coda carries more, so the test found no response to what was heard beyond shared tempo. That does not rule out a response too weak or too symmetric for this design to see.
- How strong would following have to be to see it? Injecting synthetic following into the real targets, the frozen test first passes when the listener adopts **25%** of the heard deviation. This changes targets only. In a [reuse audit](rubato-consistency.md) the first passing step was 35% when the same call kept its changed duration throughout.

## Design

| Setting | Choice |
| --- | --- |
| Source | [S01](../../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`, revision 7228c8e, SHA-256 checked. Development dates only. |
| Unit | A target coda T of local role R inside one dialogue segment (`REC`), at least 3 clicks. |
| Own history | P, the last coda of R with the same click count, started at most 60 s before T. |
| Heard cue | H, the last coda of another role with the same click count, after P started, ending 0–10 s before T starts. |
| Unheard mirror | F, the first coda of H's role with the same click count, starting 0–10 s after T ends. |
| Model | `log(T) − log(P) = a + b_h (log H − log P) + b_f (log F − log P)`, ordinary least squares. D = b_h − b_f. |
| Decision | Following needs the 95% date interval of D above 0, D > 0 in at least 5 leave-one-date-out fits, and an out-of-sample gain on at least 5 dates. |

## Result

```text
Opportunities: 546 on 6 dates, 57 recordings
  per date: 2014-04-24 15, 2014-04-29 10, 2015-03-02 253, 2015-03-19 47, 2015-03-26 117, 2015-03-31 104
  click counts: 4:4, 5:542
Abstentions: no heard cue 1605; no own previous coda of this length 645; no unheard mirror 196; duplicate view on another tag 25; n<3 or zero duration 13
PRIMARY  b_heard +0.121  b_unheard +0.246  D -0.124  date-bootstrap 95% D [-0.303, +0.014]  b_heard [-0.073, +0.198]
Leave-one-date-out D: all six negative, from -0.218 (without 2015-03-02) to -0.082 (without 2015-03-26)
Out-of-sample: own plus heard beat own alone on 5/6 dates (worse on 2015-03-26)
Without the three most influential rows: D -0.222
Detection threshold: following of k = 0.25 passes; k = 0.20 fails (D +0.100 [-0.044, +0.216])
Sign check: injecting the impossible direction toward F drives D to -0.300 (k 0.2) and -0.475 (k 0.4)
VERDICT: NO DETECTABLE FOLLOWING. Upper 95% bound on D: +0.014
```

The 2014-04-16 date contributed nothing: its segments mix four- and five-click codas, so no target had a same-length own coda and a same-length cue. The plan said "5 of 7 dates"; with 6 scoring dates the threshold of 5 was kept. 2015-03-02 holds 253 of the 546 targets; leaving it out makes D more negative, not less.

## What this cannot exclude

- **The other whale may be the follower.** F comes after T, so a negative D is exactly what we would see if the *other* voice adjusted to the listener. This design cannot tell that apart from shared drift, and we do not claim it.
- **Mutual following** of equal strength in both directions is time-symmetric and looks like drift.
- **Weak following.** The original simulation failed below a quarter. [Reusing changed durations](rubato-consistency.md) also missed a quarter. Neither grid establishes a biological limit.
- Role numbers are local to a tag; the recorder hearing a coda does not show that R heard it; travel time is ignored beyond requiring the cue to end before T starts. Almost all targets are five-click codas from one clan, so this says nothing about other coda types.
- [PR #12](https://github.com/DenisSergeevitch/whales2human/pull/12) ran a related time-mirror test on log duration across click counts and found a small, fragile positive gain; its same-click-count subset was flat. This page agrees with that subset and adds the direction (negative) and the detection threshold.

## Reproduce

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/rubato_bound.py "$D/S01/sperm-whale-dialogues.csv"
```

Standard library only, about 30 seconds. The output above is the expected output. A second implementation written separately with NumPy (same analyst, not shared code) reproduced 546 targets, the per-date counts and b_h +0.1215, b_f +0.2460, D −0.1245. No manual steps.

## Descriptive check on annotation roles: the 2023 birth encounter

The same frozen design run on the [birth encounter](../../SOURCES.md#s05-birth-encounter), 17 annotated segments of one encounter on 8 July 2023 ([plan committed and pushed before scoring](../../experiments/rubato-s05-plan.md); clusters are segments instead of dates). **This is not a replication of following between whales.** The `SegmentWhale` column it uses as the voice is an overlap lane, not an animal: within each recording, ordered by start time, a coda gets 1 plus the largest label of any earlier coda still sounding, or 1 when none is. The maintainer reconstructed all 5,731 labels this way from timing alone; my own reconstruction (end = start + sum of gaps) matches 5,729 of 5,731. So "own previous coda" P is the previous coda in the same lane, and H and F come from other lanes: one animal can supply both P and H, and the same lane can hold different animals. The 1,341 targets below describe how codas in different annotation lanes co-vary in duration; they say nothing about who heard whom.

```text
Load exclusions: positive gap after a zero 3; double assignment (both rows dropped) 161
Opportunities: 1341 on 17 segments; click counts 4:30, 5:1310, 6:1
PRIMARY  b_heard +0.371  b_unheard +0.356  D +0.015  segment-bootstrap 95% D [-0.087, +0.107]  b_heard [+0.317, +0.428]
Leave-one-segment-out D: 16/17 positive (range -0.010 to +0.034)
Out-of-sample: own plus heard beat own alone on 12/17 segments (12 needed, met; the interval criterion failed)
Without the three most influential rows: D -0.013
Detection threshold: k = 0.10 passes, k = 0.05 fails
Sign check: injecting toward F drives D to -0.188 (k 0.2) and -0.391 (k 0.4)
VERDICT: NO DETECTABLE FOLLOWING. Upper 95% bound on D: +0.107
```

- **A descriptive check on lanes, not a test of following.** The earlier lane-mate (H) and the later one (F) fit the target equally (D +0.015, interval up to +0.107). Because lanes are built from overlap, this cannot be read as evidence for or against a whale following another; a caller-continuity source is needed for that (see [Next decisive test](#next-decisive-test)).
- **One encounter, not 17 replications.** All 17 segments come from a single encounter on 8 July 2023. The segment bootstrap measures variation within that encounter; it does not make this a sample of groups or days.
- **The Dominica result is neither confirmed nor contradicted.** In Dominica the unheard coda fit better (D −0.124); here the two lanes fit equally (+0.371 vs +0.356). Both coefficients are large: durations in different lanes of this encounter drift together strongly. Since the lanes are not animals, the difference from Dominica may come from the labels rather than from the whales.
- **Secondary decomposition, not a decision criterion.** Targets in lane 1: D −0.043 (n 601); targets in other lanes: D +0.058 (n 740). Lane 1 is, by construction, the coda that starts when no other is sounding, so this split separates codas that start into silence from codas that start over another; it is not a split by animal and is not a lead about following.
- **One deviation from the plan, stated openly.** The duplicate-view rule (kept from T-34) fired 20 times, and the plan said to merge the segments involved into one cluster. The matches spread across 49 segment pairs, which would join all 17 segments into one cluster and leave nothing to resample. A check shows they are coincidences of stereotyped five-click codas, not overlapping segments: taken targets match codas in other segments at a rate of 1.41e-05 per pair (95 of 6,725,391) and codas in their own segment more than 120 s away at 1.47e-05 (8 of 543,842). So segments stay the clusters. Read literally, the plan gives one cluster and an inconclusive verdict.
- The 161 rows dropped as double assignments (two voices, same start and gaps within 2 ms) were removed before any target was chosen.

```sh
python3 -I experiments/rubato_s05.py "$D/S05/Haifa_annotations.csv"
```

About 80 seconds, standard library only. Expected output: [rubato-s05-output.txt](../../experiments/rubato-s05-output.txt). The plan was reviewed by a second model (Claude Fable 5.1) before freezing; it added the leading-run gap rule, the load-time double-assignment check, the size gate and the voice split.

## Next decisive test

Use an encounter where both animals carry tags with synchronized clocks, so caller identity and travel time are known. Then score both directions separately: listener toward heard cue, and other voice toward the listener's coda. Asymmetry between the two would separate following from drift.

[Plan](../../experiments/rubato-bound-plan.md) · [Log](../../LOG.md) · [Sources](../../SOURCES.md)
