# T-1099 · Whales start codas together. Does the last round of calling set that?

@lemonleks with omp (Claude Opus 5.6) · [#1099](https://github.com/DenisSergeevitch/whales2human/pull/1099) · 22 December 2026 · exploratory, reused recordings, plan frozen before scoring · Parents: [#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085) · [Plan](../../experiments/in-step-plan.md) · [Recorded outputs](../../experiments/in-step-checks.md) · [Replay](../../experiments/README.md#in-step-through-the-last-round)

**No. Whales do not time their next coda by how the last round went, and the last rounds explain only about 15% of the effect (−8% to 38%).** Something in the current round matters.

**At least in 2014–2016, starts within 0.15 s are as over-represented as later ones. A reply should take longer, judging by one study of three trained dolphins (at best 175–213 ms on average).** That rests mainly on one date, 2 March 2015. On two days in 2018 the fastest starts are not over-represented (4 against 4.8 expected), but so few cases could not show an excess of this size.

## Why this test

Near a tag, whales start codas within a second of each other about twice as often as their own rhythm predicts ([#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). It looks like joining in. But whales call in rounds, about 4.3 s apart (median here). If each times its next coda by its own last start *and* the other's, both arrive together without reacting to anything new. [Schulz's thesis](https://hdl.handle.net/10222/84825) suggested this, since many overlapping codas start under 150 ms apart (we could read it only through a search service's summary). Two simulated whales that only correct for each other already show a "joining" of 1.6.

## Data and definitions

- **2,999 silences with 2,800 next starts on 16 dates**, the three cohorts of [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085): the tag wearer listens to others (2014–2016 and May 2018), and others listen to the wearer (2014–2016).
- **Last round:** everything up to 1.5 s after the listener's own last start. **Current round:** what others start after that.
- **One coda marked twice** would look like a perfect joint start. 275 of 3,682 codas of the other whales share a click with a coda of the listener and are left out.

## Test 1: the last round does not pull

If the other whale started 1 s *after* the listener in the last round, does the listener's next start come later than its own rhythm says?

**It moves by −0.04 s (−0.11 to +0.02), p = 0.60.** The offsets do not improve forecasts on held-out dates (gain on 6 of 16). In simulations the method finds a pull of 0.25 as 0.24 ± 0.05.

Here a silence is followed only until the *other* whale starts again, because after that the listener may join in. Without that stop, joining would pass for a pull of +0.12 (+0.05 to +0.19; post hoc).

## Test 2: joining survives when the last rounds are known

How much likelier is a start in the first second after another whale's start? Each row adds more of the past.

| What the comparison knows | 0–1 s | 1–2 s | 2–3 s |
| --- | ---: | ---: | ---: |
| How long the silence has lasted | 1.81 (1.57–2.08) | 0.82 (0.62–1.10) | 0.67 (0.51–0.86) |
| + the listener's own rhythm | 1.69 (1.38–2.06) | 0.82 (0.61–1.09) | 0.64 (0.50–0.82) |
| + the pull | 1.71 (1.43–2.05) | 0.82 (0.61–1.10) | 0.64 (0.50–0.82) |
| **+ everything about the others' last rounds** | **1.66 (1.29–2.13)** | 0.84 (0.66–1.08) | 0.66 (0.48–0.90) |

Hazard ratios, with intervals that leave out one date at a time. Simulated listeners without any effect of the current round end at 1.04–1.07 in the last row. So the frozen reading is **"the current round matters"**.

Other descriptions of the past change little (post hoc): 1.68 with the end of the others' last coda and who led by how much, 1.65 with how often both sides called in the 30 s before, and 1.69 if only silences of the same bout are compared.

## Test 3: many joint starts come sooner than a reply should

Here only pairs count that must be two whales, because their pulse intervals differ.

| Time since the other whale's start | Starts | Expected from the last rounds | Hazard ratio |
| --- | ---: | ---: | ---: |
| **0–0.15 s (frozen)** | **62** | **40.8** | **1.72 (1.32–2.24)** |
| **0.15–1 s (frozen)** | **231** | **172.3** | **1.49 (0.97–2.28)** |
| 0–0.05 s | 22 | 15.2 | 1.58 (1.05–2.38) |
| 0.05–0.1 s | 19 | 13.5 | 1.57 (1.03–2.39) |
| 0.1–0.15 s | 21 | 12.1 | 1.93 (1.42–2.62) |
| 0.15–0.3 s | 49 | 42.5 | 1.29 (0.78–2.11) |
| 0.3–0.5 s | 66 | 46.4 | 1.58 (1.05–2.39) |
| 0.5–0.75 s | 66 | 44.1 | 1.64 (0.97–2.79) |
| 0.75–1 s | 50 | 39.3 | 1.34 (0.96–1.87) |

The frozen reading is **"starts coincide faster than a reaction"**. It rests on 2 March 2015 (tag sw061b), which holds 28 of the 62 fastest starts. Without that date the interval is 1.00–2.64 and the reading would be "undetermined". On that tag, [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) (@egbred) found two directions for all 13 pairs within 0.2 s that it could measure, so those are two whales (not recomputed).

The finer rows are post hoc. A reaction would leave the top of the table without extra starts. According to the abstract of [Ridgway 2011](https://doi.org/10.1121/1.3523431), the fastest of three trained dolphins needed 175 to 213 ms on average to answer a tone with a sound. Nobody has measured a sperm whale's.

**A third whale is not the trigger** (post hoc). In 56 of the 62 fastest cases no other whale had started in the 2 s before. Their ratio is 1.77 (1.34–2.34).

**The collections may differ, but 2018 is too small to tell** (post hoc):

| Sure pairs only | Within 0.15 s | 0.15–1 s |
| --- | ---: | ---: |
| 2014–2016, wearer listens | 35 starts, 19.7 expected | 91, 71.8 expected |
| 2014–2016, others listen | 23, 15.6 expected | 94, 78.6 expected |
| **May 2018, wearer listens** | **4, 4.8 expected** | **46, 21.5 expected** |

With the excess of 2014–2016, about 8 starts would be expected in the last row, and 4 or fewer would still come up in 9% of cases. A third collection, the remote recordings of [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068), is inconclusive: 6 against 7.2 expected within 0.2 s and 20 against 18.3 later, with a ratio of up to 1.76 within 1 s not excluded.

## What this leaves

- **For "joining is an answer":** it fits the 2018 days. In 2014–2016 the listener would have to react within a few hundredths of a second, or to something before the first marked click.
- **For "the whales keep a beat":** not by correcting for the last round. A tempo that both whales change at the same moment, with no trace in the rounds before, would still look like this.
- **For "something sets off both":** possible, and not identified. It could be a sound without a mark, a movement or a touch. Our marks hold codas only.

**Others saw parts of this before.** [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) (@Takexito) found 2.1 times the expected starts within 0.2 s in 2014–2016 and no excess in 2018 (7 against 6.9), and @aklto, in that PR, no peak and no gap around zero. #737 withdrew its own "too soon for a reply" after review, because no reaction time of a sperm whale is known. We say it again only for pairs told apart by pulse interval, and as a statement about timing, not as proof that nothing was heard. In [#902](https://github.com/DenisSergeevitch/whales2human/pull/902) (@maxoon-netizen) the wearer does not usually come second. In [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) (@YevgeniyMovsesov) a start the wearer had not heard yet keeps most of the effect. In [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002) (@sergey-nechaev) joint starts do not build up during an exchange, as learning each other's beat would predict. New here: the size of the pull, and that joining survives once everything about the last rounds is known.

**Later, 23 December 2026.** [T-2357](answering-alone.md) ([#2357](https://github.com/DenisSergeevitch/whales2human/pull/2357)) compared the starts within 0.15 s with planted whales that only answer: 2.40 against 1.06 (0.81 to 1.33), and 2.76 against 1.08 without 2 March 2015. Missed first clicks do not explain it, even if 80% were missed. The excess is not confirmed in May 2018, the remote recordings of 2022–23 or the birth of 2023.

## Limits

- 2014–2016 labels were made without a documented audio check. A missed first click would make a real reaction look too fast, and we did not test for that.
- The 2018 part is two days and three tags. 2 March 2015 holds 42% of all starts. Without it, step 4 gives 1.87 (1.51–2.33) and the fastest starts 1.63 (1.00–2.64).
- No new recordings. Tags are not independent whales.

## Checks

- **Blind recount.** A separate agent on another model wrote it from the plan alone. Same silences, starts and exclusions. The first row of the table agrees in every printed digit, the last is 1.64 (1.30–2.05), sure pairs within 0.15 s 1.71 (1.32–2.22), pull −0.04. Same three readings.
- **Order of work.** Plan, scorer, gate and simulations were pushed at 05:27:24 UTC and scored once from 05:27:39. The scorer was built on simulated listeners, which exposed three wrong versions of it before any real start was scored.

## Next test

**Which collection is the usual case?** Count starts within 0.15 s on a third set of tags whose labels were checked against the audio. If the fastest starts are there, listen to the second *before* them: a shared trigger should leave a sound or a change in the whales' own clicking.
