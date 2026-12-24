# T-1533 · Timing and listener questions after a missing landmark

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2433](https://github.com/DenisSergeevitch/whales2human/pull/2433) · Exploratory follow-up to [T-1533](../../theories/failed/content-test.md) · [Registered plan](https://github.com/SeiOkami/whales2human/blob/07c63e61758562f171465051c8399ae55f405a4f/experiments/maptask-landmark-checks/plan.md)

Adding the map discrepancy **raised** held-group loss from **0.388055 to 0.389960 bits**. Speech timing reduced loss from the context baseline of **0.393673 bits**. The improvement of 0.005619 bits stayed below the planned 0.01-bit threshold. Annotated landmark denials appeared far more often in the next moves after absent landmarks, while the planned classifier targeted questions.

## What was observable

At the completion of the giver's first reference to a landmark, we looked up the follower's first eligible move in the next 2.5 s. The map annotations establish whether the landmark was present on both maps or only on the giver's map. Both speaker streams had to cover the observation window and the preceding 10 s. The fixed outcome was a follower check or question. Separately counted denial spans shared at least one speech unit with the first eligible move.

| Map class | Eligible issues | Next eligible moves | Checks or questions | Denial spans |
| --- | ---: | ---: | ---: | ---: |
| Shared | 503 | 454 (90.3%) | 36 (7.2%) | 7 |
| Absent on follower map | 214 | 181 (84.6%) | 19 (8.9%) | 138 |

Among eligible responses, 10.5% after absent landmarks and 7.9% after shared landmarks were questions. The within-dialogue comparison used 131 elapsed-time bins with both map classes across 99 dialogues. Its equal-component difference was +1.93 percentage points, positive in two of four components. This falls short of the planned three-component criterion. The 138 and 7 count annotation spans. Several spans can label one move. The registered count only requires a denial to overlap the response move. It does not test which landmark the follower denied.

**Correction, 24 December 2026.** We initially wrote that denials lack a referent pointer. In the released NXT XML, 360 of the 369 follower denial elements have a landmark pointer. This is a structural count across the corpus, outside the 717-case selection. To check it, take the 128 files ending in `.f.landmark-refs.xml`, count all `landmark_denial` elements and count those with a direct NITE `pointer` child whose `role` is `landmark`. Neither the question score nor the descriptive span counts use this pointer. Both calculations are unchanged.

At the nominal clock, 1,067 dialogue-landmark candidates yielded 729 issues. Exclusions before issue comprised eight ties for a first reference, 171 prior or simultaneous follower references, 97 short histories, 53 followers already speaking, and nine issues inside the spacing interval. Ten issued opportunities had an excluded first move and two lacked a unique move onset. All issued opportunities met the coverage requirement. Separately, 57 landmark links failed the map check and eight alphabetic marks had zero duration.

## Forecast comparison

Each component holds out its people and its maps together. The context model used eye contact and elapsed dialogue time. The timing model added phrase duration and recent speech history from both speakers. The cue model also used the independent absence flag. All model comparisons used the same 717 rows at the nominal clock.

| Held quads | Shared / absent issues | Context loss | Timing loss | Cue loss | Matched question difference, pp |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1, 5 | 125 / 55 | 0.413320 | 0.406185 | 0.407810 | −0.35 |
| 2, 6 | 110 / 53 | 0.467018 | 0.463981 | 0.467278 | +3.00 |
| 3, 7 | 134 / 55 | 0.401894 | 0.396429 | 0.395854 | +8.33 |
| 4, 8 | 134 / 51 | 0.292461 | 0.285623 | 0.288899 | −3.26 |
| Equal component | 503 / 214 | 0.393673 | 0.388055 | 0.389960 | +1.93 |

The timing gain was +0.005619 bits with a descriptive 95% interval [0.002645, 0.008592]. The cue gain was −0.001906 bits [−0.004818, +0.001006]. Omitting components one at a time left timing gains from +0.005113 to +0.006480 and cue gains from −0.002733 to −0.001442. All three models assigned probabilities below 0.5 to all 55 nominal questions. The primary score uses all probabilities.

| Follower clock shift, s | Eligible issues | Questions | Timing gain, bits | Cue gain, bits |
| --- | ---: | ---: | ---: | ---: |
| −0.10 | 683 | 52 | +0.004923 | −0.001510 |
| 0 | 717 | 55 | +0.005619 | −0.001906 |
| +0.10 | 742 | 53 | +0.005735 | −0.001130 |

The prespecified models showed no meaningful skill gain for the question endpoint. Timing had some predictive value in these dialogues. The descriptive denials supply an observed behavior for a prospective denial forecast on new conversations, with independently linked cue and response annotations.

The data are reused and map assignments are entangled with task progression and landmark selection. Manual reference boundaries are supplied even to the timing model and may use later discourse. Giver speech can continue after a reference. The release supplies annotation times without independent cue-arrival times. Four route/participant components and overlapping training folds limit the interval's interpretation. The whale result stands.

## Replay

Use Anderson et al.'s [S1533M Map Task annotations](../../SOURCES.md#s1533m-map-task-dialogues), NXT v2.2 prepared by Jean Carletta, Amy Isard and Colin Matheson, CC BY-SA 4.0. Use the linked ZIP. Both programs check the registered digest. Python 3.11.9 and NumPy 1.26.4 with single-threaded BLAS were used.

~~~sh
python -I -X utf8 experiments/maptask-landmark-checks/score.py MAP_TASK_ZIP
python -I -X utf8 experiments/maptask-landmark-checks/check.py MAP_TASK_ZIP
~~~

Expect 717 nominal issues, including 55 checks or questions, and an equal-component cue gain of −0.001906 bits. The scorer reconstructs every issue and its features with later records removed to verify availability. The independent program uses a DOM reader, rational timestamps and reweighted least squares. It reproduces counts, matched differences and the three models' held-component losses for all clocks. For per-event diagnostics, pass a local path to the scorer's optional audit output and keep that file private.

[Original registration](https://github.com/SeiOkami/whales2human/commit/b96eb9eba56cc7c74af8b5922ca9bf9f1d719668) and [clarification](https://github.com/SeiOkami/whales2human/commit/07c63e61758562f171465051c8399ae55f405a4f) precede implementation and scoring. The clarification repaired the equation rendering, specified the matched-bin denominator, and applied the same support floor to clock shifts.
