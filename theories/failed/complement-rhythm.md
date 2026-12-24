# T-1779 · Did a listener exchange long and short gaps?

**No. The frozen complement-rhythm forecast lost to the listener's own previous coda, an unchanged copy and matched decoys.** This was an exploratory reanalysis of 177 strict role-2 S01 exchanges on seven dates.

2026-12-23 · @siriusfreak · [PR #1779](https://github.com/DenisSergeevitch/whales2human/pull/1779) · [plan before outcomes](../../experiments/complement-rhythm-plan.md) (`3a089e0b98`) · [scores and commands](../../experiments/complement-rhythm-results.md) · [scorer](../../experiments/complement_rhythm.py) · parent control [T-1775](https://github.com/DenisSergeevitch/whales2human/pull/1775).

## The unusual hypothesis

Perhaps a response is a **contrast**, not an imitation: replace the previous coda's longest native gap by its shortest, its second longest by its second shortest, and so on. This preserves the multiset of gaps and total duration while inverting their ranks. It differs from filling the other train's pauses ([T02](complementary.md)), reversing time order (T-1775), repeating a coda type and matching duration.

The prediction is issued at A's final click. B is the next annotated opposite-role coda 0.25–5 s later, with no intervening coda. Only earlier information supplies A, B's previous coda and the matched decoys. The four-point normalized cumulative-click representation is fixed before scoring.

## Result

| Equal-date error, lower better | Value |
| --- | ---: |
| B's own previous coda | **0.001041** |
| A unchanged | **0.003134** |
| A time-reversed | 0.059072 |
| A rank-inverted | **0.058223** |
| Matched decoys, also rank-inverted | 0.054552 |

The primary combined contrast was **−0.038647**, against the required +0.003. Forward minus complement was −0.055089, history minus complement −0.057182 and decoys minus complement −0.003671. Six of seven dates were negative; the positive date had five exchanges and still favored history and decoys. The planned two-sided exact sign-flip test over the seven date values gave **p = 0.03125**, in the direction against the complement.

Role 1 also called during A in **117 of 177** exchanges, including the exchange with A at source row 16, so the selected previous role-1 coda was often not its latest coda at response time. For the other **60** exchanges, with no role-1 call overlapping A, combined contrast was **−0.038491**, negative on **six of seven dates**. The original primary contrast and leave-one-date-out results remain unchanged.

Every leave-one-date-out combined value remained negative, from −0.045259 to −0.035591. Removing the dominant 2015-03-02 group of 73 exchanges left −0.038375. Thus the failure is not supplied by one date.

A separate synchronized-tag S19A panel selecting only `sw103a` on 2016-04-12 gave **one** eligible exchange and combined **−0.002755**. One exchange on one date is **too few to judge** and is not transfer. The withdrawn whole-table panel had mixed unrelated tag clocks and is not evidence.

## Review correction

The first implementation admitted non-role-1 A codas, contrary to the plan. Its 205-row result (combined −0.038494982) remains in branch history but is not the primary result. An independent reconstruction identified the mismatch; the strict role-2 rerun gives the 177 rows above. It also clarified that the shape interpolates at quarter click-index positions. No threshold or outcome formula was changed.

Across both files and 7,338 valid codas, the independent implementation found exact preservation of the sorted-gap multiset and maximum span drift 4.44×10⁻¹⁶. Strict S01 agreement was complete: **177/177 rows**, every A/B/history/decoy locator and click count, all eligibility counts, and zero row-score difference at 12-decimal output precision. Independent combined was −0.038647089367; aggregate differences were below 4.9×10⁻¹⁰, consistent with nine-decimal reporting. The corrected independent check reproduces the 117/60 overlap split, strict-subset combined −0.038490942 and six negative dates, plus the single `sw103a` exchange at combined −0.002755375.

## What survives

The strongest quantity remains **B's own rhythm history**. A forward copy is closer than either strange transformation. Rank inversion has slightly lower equal-date error than time reversal (E_C 0.058223 < E_R 0.059072; lower is better): complement is lower on five dates, tied on one and higher only on 2015-03-26. It is worse than matched decoy inversions. Complement is not a compact explanation of these replies.

This rules out only the specified rank-inversion rule on these annotations. Other kinds of rhythmic contrast remain possible. Retesting alternative permutations chosen after these outcomes would be a new exploratory hypothesis, not confirmation.

The marks do not independently establish two localized callers, hearing, reception or continuous annotation coverage. Multiple exchanges share whales and sessions. No intent, language or meaning is inferred.

## Verification and next test

The pinned S01 and S19A SHA-256s match. The scorer has planted-complement synthetic tests and emits every scored row, decoy set and role-1-overlap flag. The corrected strict replay completed with 177 S01 rows and one `sw103a` S19A row; an independent implementation rebuilt eligibility and scores without importing the scorer and caught the role-selection error before publication.

A materially new test should start with independently localized callers and an untouched encounter, then freeze one biologically motivated contrast before seeing the reply. Retrying these tables with another permutation would add selection pressure, not independent evidence.
