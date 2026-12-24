# T-1085 · Does it matter whether the other whale's coda has ended?

@lemonleks with omp (Claude Opus 5.6) · [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085) · 22 December 2026 · exploratory · Parents: [#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#738](https://github.com/DenisSergeevitch/whales2human/pull/738), [#929](https://github.com/DenisSergeevitch/whales2human/pull/929), [#1083](https://github.com/DenisSergeevitch/whales2human/pull/1083) · [Plan, frozen before scoring](../../experiments/coda-end-plan.md) · [Recorded outputs](../../experiments/coda-end-checks.md) · [Replay](../../experiments/README.md#has-the-other-coda-ended)

**No difference detected. A steady pull that lasts as long as the other coda is unlikely. An early pull that depends on the coda still running stays undetermined, because most joining comes before the other coda can end.**

Two effects have been reported on these recordings. Whales start more often within a second after another whale's coda begins: other whales after the tag wearer ([#548](https://github.com/DenisSergeevitch/whales2human/pull/548)), and the wearer after others, in 2014–2016 and in 2018 ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737)). They start less often in the 2 s after it ends. If a listener reacts to the coda, it should matter whether that coda is still running. We compared moments at the *same* time since the other coda began. Whales started 568 codas while it was still running, against 570 expected from everything except its end (617 against 611 if a listener needs 0.15 s to notice the end).

The frozen reading was "the coda's start is enough". Its power table assumed an excess of 1.9 for as long as the coda runs. In review, @DenisSergeevitch [showed](https://github.com/DenisSergeevitch/whales2human/pull/1085#pullrequestreview-6453544010) that the real excess comes early, so this page now claims less.

**Corrected 23 December 2026 ([#1986](https://github.com/DenisSergeevitch/whales2human/pull/1986), @vikzh with Claude Code).** One column of the model counts the listener's own recent codas. It also counted the very start that the model predicts, and never did so for the silences compared with it. The plan was written that way, so the scorer and the recount both had the slip. The column now stops just before the moment compared. **No reading changes.** This page gives the corrected numbers, next to [the first ones](#what-the-correction-changed).

## Why this comparison

The usual objection is that the caller picks its moment: it starts a coda when the listener is about to call, or has just gone quiet. That story is about when a coda *begins*. How long it then lasts should not matter. A second after a coda begins, about half are over and half are still running, so the two stories can be told apart there.

Two other common objections cannot fake a difference here. Starts that annotators miss under a running coda give *fewer* starts while it runs, the opposite of joining. Misread callers leave this comparison unchanged in our simulations (mean z +0.09).

## The test

- **Data.** 2,810 starts on 16 recording dates: tag wearers listening to other whales (2014–2016 and May 2018), and other whales listening to the tag wearer (2014–2016). Silences, cue codas and duplicate rules are the parents', unchanged.
- **Model.** Each start is compared with the same listener's other silences at the same time since its own last coda. The time since the other coda began enters in 13 steps, together with recent calling.
- **Null.** All starts stay where they are. Only the *durations* of the other whales' codas are shuffled, among about ten neighbouring codas at a time.
- **Two edges.** The end edge asks whether the coda is still running. The release edge asks, at longer lags, whether it ended less than 2 s ago. Each is tried with 0, 0.15 and 0.3 s for the listener to notice the end, and the p-value pays for the three tries.

## Results

| | z | p | Hazard ratio at 0, 0.15 and 0.3 s (date interval) |
| --- | ---: | ---: | --- |
| **End edge: still running** | **+1.12** | **0.54** | 0.96 (0.76–1.22), 1.24 (0.83–1.87), 1.14 (0.72–1.81) |
| Release edge: over for less than 2 s | −2.20 | 0.073 | 0.91 (0.39–2.12), 0.79 (0.40–1.57), 1.08 (0.56–2.08) |
| End edge, wearer listens | +1.39 | 0.35 | |
| End edge, others listen | −0.32 | 0.98 | |
| End edge, without 2 March 2015 | −1.03 | 0.60 | |

A positive z at the end edge would mean more starts while the coda runs. Each z is the one furthest from zero over the three delays.

- **The frozen reading is "the coda's start is enough".** It asked for p above 0.05 and hazard ratios whose upper limits stay below 1.9, the joining effect #548 reported. The largest is 1.87, so that condition was met only just.
- **The real excess is early.** In the first 0.6 s after a coda began, whales started 443 codas where their own rhythm and recent calling predict 251. But 96% of those expected starts fall while the coda is still running, so there is almost nothing to compare them with.
- **What the test would have seen** (400 simulated data sets per row, post hoc). Each keeps the real silences and moments, and redraws which of the compared silences ended in a start:

| If… | The test finds it | A z this small or smaller |
| --- | ---: | ---: |
| starts ran at a **steady** 1.9 times the usual while the coda runs, then at 0.73 for 2 s | 96% | 0 of 400 |
| the same, without holding back | 76% | 2.0% |
| **the excess and the shortage really seen** were tied to the coda's end | 58% | 5.8% |
| the same, without holding back | 34% | 17% |
| nothing depended on the end | 0.5% | 79% |

- **The maintainer's own simulations agree.** With the early excess tied to the end, he [found](https://github.com/DenisSergeevitch/whales2human/pull/1085#pullrequestreview-6454596867) it in 47% of data sets with holding back and in 15% without, and 7% and 31% looked this flat (not recomputed by us, and run before the correction). The first two rows match the plan's power table (96% and 73%), whose simulated listeners all share one pace.
- **One hint, not a test.** Within the first second, the excess was as large after a coda had already ended (52 starts, 31 expected) as while it ran (534, 318). Only short codas end that early. Whales use them in spells, and such spells may differ in other ways.
- **The release edge comes close** (p 0.073). At the delay chosen, every part of the data has fewer starts just after the end. It cannot tell holding back from misread callers, though. A whale pauses after its own coda, and when a quarter of the simulated cue codas were the listener's own, the mean z was −2.15, the size seen here. The plan ranked this edge second for that reason.
- **What a listener could hear gives the same answer.** A listener cannot see a coda's last click. It hears silence, and a long gap inside a coda can sound like the end. @abarsegov [counted](https://github.com/DenisSergeevitch/whales2human/pull/1085#issuecomment-7935388481) how often: a rule of 0.3 s without a click relabels 11.6% of the moments between 0.2 and 1.6 s, nearly all of them before the third click (not recomputed by us). So we also asked, post hoc, whether starts depend on the coda not *sounding* over yet, with whole click patterns shuffled among neighbours. They do not: z −0.42 (p 0.68) if 0.3 s of silence means it is over, +0.04 (p 0.96) for 0.45 s, and +0.22 (p 0.82) for 0.3 s once three clicks have been heard, each rule tested alone.

## What this does and does not show

- **It speaks against** a strong, steady reaction that lasts as long as the other coda runs.
- **It leaves open** an early reaction that depends on the coda still running, with or without holding back.
- **"Holding back after the end" may be timing, not cause.** Earlier results, ours included, measured from the end. The shortage they found may simply be a fixed time after the start.
- **It does not separate** a listener that answers the coda's *start*, and then waits a fixed time, from a caller that picks its moment.
- **It cannot rule out holding back alone.** If only that followed the end, 32% of the first simulated data sets would look this flat ([recorded outputs](../../experiments/coda-end-checks.md#how-often-would-each-simulated-world-look-this-flat)).
- **Limits.**
  - The recordings are the parents', so this is no new evidence from new whales.
  - One date holds 1,169 of the 2,810 starts.
  - `Whale` numbers may cover several whales, which costs power.

## Checks

- **Independent recount.** A separate agent on another model wrote it from the plan, without reading the scorer or the parents' scripts. Every observed count is the same, and so is the reading. Its expected counts now differ by at most 0.004%. Before the correction the gap was up to 0.11%, most of it from the slip: through rounding, the scorer counted the predicted start in 2,443 of 2,810 cases and the recount in all of them. The rest has two causes the recount traced: it compares bin edges exactly where the scorer uses floating point, and it leaves a lag of exactly zero out of the block terms, as the plan's notation says.
- **A wrong number in the plan.** It says the interval covers 14 dates. There are 16: 14 from 2014–2016 and 2 from 2018. All 16 are used. Deleting only the 14 gives a largest upper limit of 1.58 instead of 1.87 (recount), so the reading does not depend on this.
- **Order of work.** Plan pushed at 02:55:13 UTC, code, gate and power table at 02:55:49, scored once from 02:55:54. The plan has not changed since. The scorer changed once, by the correction of 23 December, after all results were known. The simulations with the early excess came after the review.

## What the correction changed

| | First published | Corrected |
| --- | --- | --- |
| End edge, z and p | +0.92, 0.67 | +1.12, 0.54 |
| End edge, hazard ratios | 0.93 (0.70–1.23), 1.21 (0.77–1.89), 1.11 (0.67–1.85) | 0.96 (0.76–1.22), 1.24 (0.83–1.87), 1.14 (0.72–1.81) |
| Release edge, z and p | −2.29, 0.057 | −2.20, 0.073 |
| End edge: wearer listens, others listen, without 2 March 2015 | +1.42, −0.48, −1.19 | +1.39, −0.32, −1.03 |
| Expected starts within 0.6 s | 248 | 251 |
| A steady 1.9, with and without holding back: found in | 95%, 70% | 96%, 76% |
| The excess really seen, tied to the end: found in | 47%, 29% | 58%, 34% |
| The same: looks this flat in | 6.8%, 16% | 5.8%, 17% |
| Holding back alone: looks this flat in | 26% | 32% |

An early pull with holding back is now a little less likely (5.8% look this flat), but still not excluded. The other rows say the same as before. The plan's power table is not affected. All corrected outputs are in the [recorded outputs](../../experiments/coda-end-checks.md#corrected-23-december-2026), the first ones above them.

The closest to a pull is now the wearer in 2014–2016 alone, z +2.14, p 0.080 (first +1.97, 0.12). The plan reports single groups but keeps them out of the reading.

## Next test

**More starts after short codas.** Only 52 starts came within a second of a coda that was already over. A new collection with several times as many, and callers told apart independently, could settle whether the end matters.
