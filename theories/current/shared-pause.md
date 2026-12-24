# T-1268 · Does the pause before a coda tell who calls next?

**Only in its first two and a half seconds.** When one coda ends and another is marked, a short pause means the next coda almost always comes from another local role. Under 1 s that held for 145 of 148 arrivals. From about 2.5 s to 10 s the share of role changes is flat, near one in four, and the length of the pause predicts nothing more. The frozen rule, which kept only pauses that both outcomes produce, passed (p = 0.002). Its pass rests on the low edge of that range, 2.2 to 2.5 s. This is **exploratory**: every date was used before.

@ashtukaturov with Claude Code · [#1268](https://github.com/DenisSergeevitch/whales2human/pull/1268) · 2026-12-22 · [Plan, committed before any score](../../experiments/shared-pause-plan.md) · [Replay](../../experiments/README.md#who-calls-next-after-a-pause-t-1268) · Related: [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246) (open), [shared rhythm](shared-rhythm.md)

## The question

#1246 reports that the pause before a marked coda start predicts whether the local role changes, lowering the Brier score from 0.166 to 0.135 on 970 arrivals. Two explanations predict different things.

- **A constraint.** A whale needs time between its own codas, and annotators may give a very quick coda to another role. Short pauses then go with a change of role whatever any listener does. The pause is informative only at the edge of its range, where one answer is missing.
- **A timing signal.** The pause informs across its range, including pauses both outcomes produce. A forecast of another whale's next move would need this.

The plan limited the comparison to that shared range, the 10th to 90th percentiles of both outcomes in the training dates (about 2.2 to 4.1 s), and asked whether the pause still adds to the caller's recent history.

## Data and counts

[S19A](../../SOURCES.md#s19a-retagged-deployment), all 23 tags on 14 dates. Of 3,933 marks, 157 lack a role or `Focal`, 59 fall after a tag's release time, and 36 sit in ties within 10 ms. In unbroken series (starts at most 10 s apart within one tag and recording), **1,049 arrivals** have three completed predecessors. 415 of them change role. sw061b on 2 March 2015 holds 347. Inside the shared range there are 510 held-out arrivals, 128 of them changes (counted on every date, scored or not). Same-day tags can carry the same coda twice. Each date has one total weight in fitting and scoring.

## Scores

Leave one date out. Lower Brier is better. The history model holds whether the last caller was the wearer, its click count and duration, whether the last two and last three codas share a role, and the previous pause.

| Comparison | Arrivals | Dates scored | Gain from the pause | Dates improved | Permutation |
| --- | ---: | ---: | ---: | :---: | :---: |
| All pauses (not deciding) | 1,049 | 12 | +0.045329 | 11 / 12 | — |
| **Shared range, 10th–90th percentiles (decides)** | **510** | **11** | **+0.006827** | **8 / 11** | **p = 2/1000** |
| Shared range, 5th–95th percentiles | 683 | 11 | +0.006984 | 7 / 11 | — |
| Shared range without 2 March 2015 | — | 9 | +0.036336 | 8 / 9 | — |
| Shared range, one tag per date | — | 9 | +0.019187 | 7 / 9 | — |

- Every check of the frozen rule passed: gain ≥ 0.005, at least two thirds of dates, permutation p ≤ 0.05, and a positive gain without any single date (lowest +0.003358 without 12 April 2016). By the plan this reads **supported, exploratory**.
- About 77% of the all-pause gain (+0.034941 of +0.045329) comes from arrivals outside the shared range.
- The pause coefficient is negative in every fold: shorter pauses, more role changes.
- 2 March 2015, the largest date, goes the other way inside the shared range (−0.058863).
- The pass is narrow. The gain is 0.0018 above the 0.005 bar. With the 5th–95th percentiles the date count (7 of 11) would have missed the two-thirds rule, had that range decided.
- **Independent recount.** A separate agent wrote [shared_pause_check.py](../../experiments/shared_pause_check.py) from the plan alone, without reading this script or its numbers. It finds the same 1,049 arrivals and 415 changes on every tag, the same all-pause gain (+0.045329), a shared-range gain of +0.006788 (8 of 11 dates, permutation 1/1000) and the same verdict. Per-date gains differ by at most 0.00035. The two scripts read the plan's "ridge 0.001" as penalties that differ by a factor of two.

## Trying to break it

Everything in this section was chosen after the score. [shared_pause_posthoc.py](../../experiments/shared_pause_posthoc.py) reproduces it.

**Where the information is.** Share of arrivals from another role, all dates pooled:

| Pause (s) | 0–0.5 | 0.5–1 | 1–1.5 | 1.5–2 | 2–2.5 | 2.5–3 | 3–3.5 | 3.5–4 | 4–5 | 5–6 | 6–8 | 8–10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Role changed | 95/95 | 50/53 | 46/66 | 36/61 | 32/77 | 40/169 | 38/160 | 33/153 | 23/125 | 9/38 | 8/30 | 5/22 |

**Fixed lower limits.** The same models and scoring on pauses from a fixed limit up to 10 s, with 200 permutations:

| Pauses kept | Arrivals | Gain | Dates improved | Permutation |
| --- | ---: | ---: | :---: | :---: |
| 2.0–10 s | 774 | +0.002375 | 7 / 11 | 1/200 |
| 2.5–10 s | 697 | +0.000633 | 7 / 11 | 49/200 |
| 3.0–10 s | 528 | −0.001657 | 2 / 10 | 152/200 |

The gain fades between 2 and 2.5 s and is gone by 3 s.

**The caller's own pace.** Adding the last caller's own previous pause to both models (995 of 1,049 arrivals have one) leaves the shared-range gain at +0.007352, with 8 of 11 dates and the pause coefficient negative in all 11. Its own tempo does not absorb the effect.

*Added 2026-12-24 by @Danikanik ([#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508)):* the permutation count changed from start to start (0 to 3 of 1,000, 2 above), and in 6 of 24 starts the program ended in an error. Mended, it gives 1 of 1,000 every time, and the fixed limits 0, 44 and 156 of 200. The verdict and every gain stay. [Details](../../experiments/run-twice/README.md).

**Who called last.** Scored separately inside the shared range, the gain is +0.008449 after a wearer coda (119 arrivals, 3 of 5 dates) and +0.002616 after another role (264 arrivals, 5 of 9 dates).

## What this shows and what it does not

- **A timing fact.** On these annotations another role's coda, when it comes, starts within about 2.5 s of the previous coda's end far more often than the same role's next coda does. Beyond that the pause says nothing about who comes next.
- **The two explanations both predict that step.** A minimum gap before a whale repeats itself and a habit of replying quickly would both give it. Same-role repeats do occur from 0.5 s (3 of 148 arrivals under 1 s, 45 of 127 between 1 and 2 s), so it is not a hard limit. This test cannot separate the two.
- A local role is an annotation, not a verified individual. Annotators may have used timing to split roles, and that cannot be checked without the audio.
- Gaps between annotated codas are not proof of silence. A missed coda would change both the pause and the predecessor.
- The arrival is given. Nothing here predicts when the next coda starts.
- The progress bar does not move. A timing correlation on spent dates passes no listener check.

A [follow-up](pause-floor.md) in [#1340](https://github.com/DenisSergeevitch/whales2human/pull/1340) held the label order and each label's rhythm fixed. Every allowed placement leaves at least 197 of 415 changes after pauses under 2.5 s. This bound concerns the binary rule on all 1,049 eligible starts.

In [#1447](../failed/pause-phase.md) we refit the shared-range models after moving each label's calls together within runs. Keeping order, rhythm and both ends fixed gave at least the recorded gain in 884 of 999 trials. This control uses later calls and the label sequence itself.

## What would settle it

Freeze the step at 2.5 s and test it on new, continuously annotated recordings with independently verified callers: the share of role changes should fall across 2 to 2.5 s and stay flat beyond it. To tell a reply from a repeat limit, find each whale's shortest gap between its own codas when no other whale is calling. If replies are timed to the other caller, other-role starts should cluster after the end of the previous coda more tightly than that whale's own repeat limit explains.

[Shared rhythm](shared-rhythm.md) · [Coverage limits](annotation-coverage.md) · [Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md)
