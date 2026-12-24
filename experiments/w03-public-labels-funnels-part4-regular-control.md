# W03 · Regular-opening control: correction and transition audit (PR #1322)

Owner: @kirillkoncha · 2026-12-22, corrected 2026-12-23 · **exploratory, reused S01 encounters**

## Correction

The original version of this note claimed that regular-opening co-occurrence sat “at the marginal product,” that the split-five association was shape-specific, and that the shared-bout-transition rival did not explain it. **Those conclusions are withdrawn.** The original counts are preserved below, but they do not justify that reading:

1. Observed regular pairs were 2 close and 12 farther, against marginal products 0.62 and 1.12. The farther cell is about eleven times its printed expectation, not “at” it.
2. Static regular–regular co-occurrence is not a shared transition. After examining both previous calls, 10 of the 14 pairs were persistent, 4 had one changing voice, and **0 had both voices changing into regular-opening rhythm**.
3. Eight of the 14 pairs are in `sw085a003_20590`. Removing that REC leaves 2/308 close versus 4/547 farther after deduplication.
4. The first public commit already contained results, so the original plan's timing cannot be verified as pre-outcome. This correction is explicitly exploratory.

The closest result is [#1258's corrected W03 funnel](w03-public-labels-funnels-part1.md) and the original control below; the revision shares exactly the same S01 F2 encounters and second-tag views, and the observation that would distinguish a generic shared transition from a split-five-specific pattern is a close-lag excess among genuine two-voice regular transitions under within-recording and encounter-sensitivity controls. No such event occurs in this table, so the test is **inconclusive**, not evidence for either explanation.

## Original static result, preserved

The original script [`w03-part4-regular-control.py`](w03-part4-regular-control.py) defines F2 and the two target shapes. It remains unchanged as a record of the static analysis. Its output was:

```text
F2: n=907 close=324 far=583
split5: close joint 29/324, far joint 21/583; E_close=10.65 E_far=19.16; Fisher upper=0.0008
regular: close joint 2/324, far joint 12/583; E_close=0.62 E_far=1.12; Fisher upper=0.9826
```

Here “joint” means only that both new calls have the target shape. It does not mean that either voice changed, that the labels are verified callers, or that one voice predicted the other.

## Revised transition audit

The [correction plan](w03-regular-transition-plan.md) and scorer were committed at `161802287465cc81fa7a93e62125b677d8ecb7d4` before the revised scorer was run. The plan gives every eligibility rule, threshold, date split, duplicate rule, randomization and decision gate. The pinned input hashes were checked, and #1258's part-5 replay matched its committed output byte-for-byte before scoring.

A **persistent** regular pair has two regular previous calls; a **one-change** pair has one; a **joint transition** has neither previous call regular. The same transition definition is applied to split-five as a comparator. Cross-tag duplicates use #1258's deterministic 3 ms rule; development is before 2015-04-01 and later dates are already scored.

| Population / outcome | Close | Farther |
| --- | ---: | ---: |
| All 907 views, regular static | 2/324 | 12/583 |
| 867 deduplicated views, regular static | 2/312 | 12/555 |
| Deduplicated, both previous regular (persistent) | 0/312 | 10/555 |
| Deduplicated, exactly one voice changes | 2/312 | 2/555 |
| **Deduplicated, both voices change into regular** | **0/312** | **0/555** |
| Deduplicated, both voices change into split-five | 4/312 | 1/555 |

All regular static pairs are on development dates. Already-scored dates have 0/80 close and 0/92 farther, so they supply no regular control. The 40 cross-tag copies removed at 3 ms include no regular static, regular-transition or split-five-transition pair. The 2 ms sensitivity removes 34 copies and agrees on every regular outcome.

The regular static pairs occupy 10 call-connected components; genuine regular transitions occupy zero. The split-five transition comparator occupies five components overall and four on development dates. These are retrospective label patterns, not independent encounters or forecasts.

## Within-recording challenge and dominant encounters

The revised null permutes each outcome within each REC while preserving that REC's numbers of opportunities, close pairs and joint outcomes. Its exact hypergeometric convolution gives:

| Deduplicated sample | Observed close | Expected close | Upper tail (excess) | Lower tail (opposite) |
| --- | ---: | ---: | ---: | ---: |
| Regular static, all dates | 2 | 4.164286 | .988738 | .089293 |
| Regular joint transition | 0 | 0 | 1 | 1 |
| Split-five joint transition, all dates | 4 | 1.770147 | .054717 | .994767 |
| Split-five joint transition, development | 3 | 1.308608 | .105327 | .988663 |

The regular static count therefore shows neither a significant close excess nor a significant deficit. It cannot discriminate between the explanations. The split-five transition numbers are included to prevent a silent change of denominator and are not a new confirmed result.

`sw085a003_20590` supplies eight regular static pairs, all farther. Without it the regular static table is 2/308 close versus 4/547 farther. The other omissions and every source-line locator are in the [complete output](w03-regular-transition-output.txt). The locator table initially swapped the words “persistent” and “joint-transition”; that presentation bug was fixed without changing any counts, and the rerun differed only in those labels.

## Verdict and missing evidence

**Inconclusive. The original shape-specific claim and rejection of the shared-transition rival are withdrawn.** There is no genuine regular joint transition to score, and static co-occurrence is recording-dependent and null-compatible. W03 and the progress bar do not change.

A useful test needs new, independently localized two-voice encounters with continuous annotation of both previous and new calls, enough genuine joint transitions into regular-opening on several dates, and cross-tag or acoustic evidence that the two labels are different callers. A second implementation on these same rows can check arithmetic but cannot supply biological replication.

## Reproduce

Keep the two pinned S01 tables outside the checkout. Full hashes and terms are in the [plan](w03-regular-transition-plan.md) and [S01 ledger](../SOURCES.md#s01-dominica-dialogues).

```sh
python3 -I experiments/w03-part4-regular-control.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/w03-part5-date-split.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"
python3 -I experiments/w03-regular-transition.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"
```

The first command reproduces the preserved static counts, the second must equal `w03-part5-date-split-output.txt`, and the third must equal `w03-regular-transition-output.txt`. No packages or manual event selection are required.

## Agent contribution and checking

The original static control used GigaChat 4 in OpenCode. Kimi K3.1 Pro selected this correction after the maintainer review, froze the revised design, implemented the scorer and interpreted the result. GigaChat 4 37B acted as an intern on a separate implementation. Its first report was rejected for off-by-one locators and a predicate/subset error; its second grouped by tag rather than literal REC and dropped groups with fewer than three opportunities. Kimi preserved those drafts, corrected the second implementation to the frozen rule, and ran it without credentials. That second-implementation cross-check matched the F2/deduplication counts, all 14 locators, every history-state count and all six exact null summaries to within `5.1e-7` of the rounded public values. No intern-generated code is committed; the public scorer and output above are the reproducible evidence. Research direction and verdict remained with Kimi.
