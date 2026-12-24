# T02 · Does a listener follow the sound, or the beat?

**When a whale starts a coda off its own beat, a tagged whale nearby still starts one about 2.5
times as often in the next second. Being on the beat made no difference.** So the known habit of
starting together is not just two whales ticking along to a beat we can read from the caller. Who
follows whom stays open: starts also bunch symmetrically within half a second, and one stricter
comparison no longer separates before from after.

Exploratory, on recordings used many times before. No listener check passes and the progress bar
stays where it is. @sergekzhr with Claude Opus 5.6 ·
[#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336) · 22 December 2026 · parent [T02](shared-rhythm.md), builds on [T-737](wearer-join.md) ·
[Plan, frozen before scoring](../../experiments/off-beat/plan.md) ·
[Challenges chosen afterwards](../../experiments/off-beat/challenges.md) ·
[Replay](../../experiments/README.md#off-beat-starts)

## The question in plain words

Whale A calls every four seconds or so. Whale B, wearing the tag, often starts its own coda in the
second after A begins one, about 2.5 times as often as at other moments with the same time since
B's own last coda ([T-737](wearer-join.md)). Two stories fit.

- **The sound.** B hears A's click and joins in.
- **The beat.** Both keep the same rhythm. A's click only marks when B was about to start anyway.

Normally they predict the same thing. They split when **A breaks its own rhythm**. If A starts two
seconds early, the beat story says B should wait for the moment A *ought* to have started.
[First beat](first-beat.md#what-would-distinguish-the-explanations) named this as the test that
would separate them.

On 26 March 2015 (sw085a, table row 1653) A's last period was 5.72 s. It started again after
3.22 s, 2.50 s early. The wearer started 0.23 s later, 1.77 s ahead of its own last period.

## What we measured

23 tag views of Dominica whales from 2014–2016, on 14 dates. A case is one silence of the tag
wearer: 1,002 silences, 959 of them ended by a marked start. We predicted each caller's next start
from its last two, one period or two periods ahead. Within 0.5 s of that is **on the beat**, further
away is **off the beat**, and without a usable rhythm there is **no beat**. The model holds fixed
the time since B's own last coda, B's own rhythm, the caller's projected beat, and recent calling by
everyone.

| Another whale's first click | Wearer starts | Expected at equal own time | Hazard ratio (95%, by date) |
| --- | ---: | ---: | ---: |
| In the second **before**, on the beat | 97 | 48.90 | 2.45 (1.71–3.52) |
| In the second **before**, **off the beat** | **91** | 49.15 | **2.46 (1.75–3.45)** |
| In the second before, no beat known | 78 | 41.11 | 2.61 (2.02–3.38) |
| In the second **after** (not yet heard), on the beat | 108 | 68.86 | 1.85 (0.98–3.51) |
| In the second after, off the beat | 73 | 67.04 | 1.37 (0.91–2.08) |
| In the second after, no beat known | 92 | 68.87 | 1.67 (1.03–2.71) |

- **On-beat over off-beat is 1.00 (0.83–1.20).** None of 499 rotations of the other voices gave an
  off-beat ratio as high (p 0.002).
- **Heard over not yet heard, off the beat, is 1.79 (1.38–2.31)**, rotation p 0.010.
- The caller's projected beat on its own adds little, 1.20 (1.05–1.37).
- As a forecast on dates left out of the fit, the off-beat click alone adds +0.018 nats per start
  and all heard clicks +0.053. The off-beat gain is positive on 10 of the 12 dates with ten or more
  starts.

The frozen reading is **"follows the sound, masking open"**. The checks below weaken the first half
of that label.

## Could the test have told us otherwise?

We planted each story in simulated wearers before scoring, keeping every real caller mark. The
reading *follows the sound* came out in 96% of runs when it was true and in 2–7% when there was no
link, a beat or a shared moment. It came out wrongly in 34% when the wearer's own coda was made to
hide 30% of the other starts, so the plan was tightened first
([table](../../experiments/off-beat/plan.md#amendment-1--after-the-simulated-worlds-before-the-real-score)).

## Trying to break it

**What held.** The off-beat ratio stayed between 1.93 and 2.96 in every variant
([all rows](../../experiments/off-beat/results/score.txt)). Its interval reached below 1 in one: leaving
out the whale tagged on three dates (5151) gave 2.77 (0.76–10.08), where one date supplies 378 of
the 722 starts.

| Variant | Off-beat heard | Heard / not yet heard | On-beat / off-beat |
| --- | ---: | ---: | ---: |
| At least 1.0 s off the beat | 2.53 (1.46–4.36) | 1.66 (1.29–2.13) | 0.96 (0.71–1.31) |
| Early starts only | 2.62 (1.27–5.40) | 1.52 (1.07–2.17) | 0.96 (0.64–1.43) |
| Same pulse interval three codas in a row, so likely one animal | 2.96 (1.86–4.71) | 2.31 (1.64–3.27) | 0.78 (0.51–1.20) |
| Pulse interval unlike the wearer's | 1.93 (1.12–3.32) | 2.21 (1.16–4.21) | 0.83 (0.70–0.99) |
| Without sw061b, 378 of the 959 starts | 2.85 (1.44–5.61) | 1.70 (**0.95**–3.07) | 1.03 (0.54–1.95) |
| Without wearer 5151, 3 tags | 2.77 (**0.76**–10.08) | 2.13 (1.07–4.25) | 0.89 (0.45–1.77) |
| Roles swapped: others after the wearer, 1,637 starts | 2.30 (1.43–3.70) | 1.71 (1.17–2.49) | 1.09 (0.82–1.43) |

- **B leaves its own rhythm too.** When the wearer was *not* due by its own last period, the
  off-beat ratio was 2.55 (1.42–4.56), against 2.15 (1.32–3.51) when it was.
- **Hidden starts are too few.** On dates with two tagged whales, the second tag shows which codas
  the first one missed. Codas by the second wearer were found on the first tag 28 of 28 times in the
  second before its wearer started and 27 of 29 times in the second after. For all codas it was
  52/56 and 51/63. That asymmetry is about 13%. Cancelling 1.79 needs 44%, and its lower bound 28%.
- **A readable beat cannot do this.** Simulated wearers following a beat at least three quarters
  visible in the caller's last two periods never matched both real numbers (0 of 400 runs), and a
  half-visible one did in 5 of 200, only when planted at five times the usual rate. A beat three
  quarters invisible matched in 64 of 100 at that strength. That is no longer a beat
  anyone can read from the caller. It is two whales choosing the same moment.

**What did not hold: the direction.**

- **Within half a second there is little order.** Off-beat onsets were 1.74 times expected before
  the wearer's start and 1.42 times after it. Most of the gap comes from 0.5–1 s, where others start
  *less* often after the wearer (0.72). [T-865](lead-placebo.md) found the same shape for all onsets.
- **A stricter comparison erases the gap.** [T-740](onset-direction.md) compares only with moments at
  least 2 s from the wearer's next start. Here that leaves 1.28 (0.58–2.85). Simulated wearers that
  truly follow the sound give 1.93 (90% of runs 1.35–2.81) under it, and wearers sharing a moment
  0.69 (0.45–1.00). The real value falls between the two, so it supports neither.

**Counterexamples.** On 24 April 2014 none of 23 starts followed an off-beat click (0.74 expected)
and both forecasts lost. On 19 March 2015 it was 3 against 4.01 expected. sw061b supplies 47 of the
91 off-beat cases.

**Later audit, [#1797](https://github.com/DenisSergeevitch/whales2human/pull/1797).** The [second-tag probes](../failed/off-beat-audit.md) reproduce the counts above but cover none of the 91 forward or 73 reverse off-beat events. Applying that masking estimate to the scored cases requires an assumption about detection across exchanges. The off-beat flag also lost 0.00064 nats per start when the comparison already knew the last second’s onset count.

## What this changes

| Explanation for starting together | Status here |
| --- | --- |
| A regular beat readable from the caller's last two periods | **Retired** as the main explanation |
| The listener reacts to the click | Fits, not established |
| Both respond to a shared moment, or each follows the other | Open |

It is a result about *when* a whale calls. It says nothing about meaning, intent or movement.

## Limits

- One recorder per case and no localisation. Caller numbers are local labels, and an onset is an
  annotated first click at the tag.
- A missed coda shifts the caller's period and can turn an on-beat start into an off-beat one. The
  same-pulse-interval row is the best guard here, and pulse intervals are themselves
  [often wrong](audio-ipi.md) for other whales.
- All 14 dates were already used. The May 2018 worksheets, which could serve as a second collection,
  were not reachable from this workspace.
- The masking count rests on three dates, each with one pair of tags whose clocks could be aligned.

## Next test

Run [the unchanged scorer](../../experiments/off-beat/score.py) on two or more tags with audio-checked
first clicks, on dates not used here. The beat explanation returns if on-beat over off-beat has its
lower bound above 1. To settle direction, take off-beat onsets only, and compare 0.2–1 s before the
listener's start with 0.2–1 s after it, using both whales' own tags for the times of emission. The
May 2018 tags can serve as a first, underpowered look: T-737 counts 53 heard onsets there in all.

## How it was checked

Claude Opus 5.6 chose the question, wrote the plan and code, and ran the analysis. A second
calculation, [check.py](../../experiments/off-beat/check.py), shares no code with the scorer. It
rebuilds flags, silences, labels and the model from the two CSV files in exact decimals, and gives the
same counts and the same primary ratios to four figures. It is by the same agent on the same
annotations, so it tests arithmetic and not biology. Three errors were found and corrected on the way:

- The first plan quoted the wrong number of silences for the gate (996 for 1,002).
- One onset exactly 0.5 s off the beat was first put on the wrong side by rounding. It moved the main
  ratio from 1.77 to 1.79. [The original output](../../experiments/off-beat/results/frozen-score.txt)
  is kept.
- The first masking count mistook codas credited to both wearers for missed ones. It is withdrawn.

Recordings by the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant
([S19A](../../SOURCES.md#s19a-retagged-deployment)), with dates from Sharma and colleagues
([S01](../../SOURCES.md#s01-dominica-dialogues)). The silence intervals and base model are
@Takexito's ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). The not-yet-heard
placebo is @YevgeniyMovsesov's ([#865](https://github.com/DenisSergeevitch/whales2human/pull/865)) and
the isolated comparison @weals-theater's
([#740](https://github.com/DenisSergeevitch/whales2human/pull/740)).
