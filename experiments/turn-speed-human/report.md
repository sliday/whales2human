# T-1288 · Timing known question–answer handoffs

@SeiOkami with OpenAI Codex · [#2385](https://github.com/DenisSergeevitch/whales2human/pull/2385) · 2026-12-23 · Exploratory follow-up to @solucas1's [T-1288](../../theories/failed/turn-speed.md) · [Frozen plan](plan.md)

**Neither clock cleared the planned 10% sensitivity threshold.** The 558 annotated answers had shorter gaps on average than 130 other-game switches after comparable questions. The difference between the clocks was uncertain. Across all human moves, different-speaker starts were farther apart than same-speaker starts. This corpus therefore shows known question–answer handoffs alongside a pooled onset ratio below one.

## Annotated handoffs

Compare consecutive switches after an unambiguous question with both moves in the same normal route transaction. An answer belongs to the question's annotated game. For a cross-game switch the next move belongs to a different annotated game. Match by dialogue, giver-to-follower or follower-to-giver direction, and question family. Score the same non-overlapping transitions for both clocks. A positive log ratio means the mean gap is shorter for the annotated answers. The analysis averages cells within dialogue, dialogues within participant quartet, and then the 16 quartets equally. The 95% intervals resample whole quartets.

| Clock | Mean answer gap, s | Mean cross-game gap, s | Log contrast [95% interval] | Range omitting one quartet |
| --- | ---: | ---: | ---: | ---: |
| Question onset to next onset | 1.929 | 2.396 | 0.141 [−0.013, 0.325] | 0.075 to 0.169 |
| Question end to next onset | 0.523 | 0.838 | 0.370 [0.024, 0.722] | 0.263 to 0.461 |
| End contrast minus onset contrast | | | 0.229 [−0.122, 0.516] | 0.185 to 0.356 |

The gap columns separately average the class means. The contrast averages the within-cell log ratios, so dividing the displayed means gives a different quantity. The planned boundary was log(1.10) = 0.0953. The end-clock interval excludes zero but includes that boundary. The onset interval includes both zero and the boundary. The interval for the difference includes zero. The planned verdict is inconclusive.

In the duration strata, onset and end contrasts were 0.166 [0.051, 0.293] and 0.414 [0.045, 0.791] on 248 answers and 107 controls. In the local-pace strata they were 0.171 [0.006, 0.347] and 0.438 [0.098, 0.774] on 342 answers and 117 controls. The frozen secondary pace-adjusted end-clock lower bound was 0.0978, just above the 0.0953 boundary. Its paired difference from onset was 0.267 [−0.102, 0.587]. The threshold crossing depends on the bootstrap draw. A reviewer reported a lower bound near 0.093 with a different seed and 50,000 draws. Our post hoc reconstruction obtained 0.0947 with 50,000 draws and seed 20261224. The original intervals and primary verdict stand. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2385#pullrequestreview-6489822402).

Across all 128 dialogues, 1,642 answers and 144 cross-game switches passed the transition screens before dropping cells lacking one class. Overlap excluded 528 answers and 109 controls. The open-gap speech screen excluded another 10 and 3. There were no endpoint touches in either class. A further 1,084 answers and 14 controls lacked a comparison in their cell. The final 95 cells cover 71 dialogues. Of 26,956 adjacent pairs before eligibility, six pairs touched tied start groups, 8,227 stayed with one speaker, two exceeded 30 s, and 14,563 lacked an eligible question. Transaction membership removed 636, game question status removed 493, and 593 same-game switches lacked a unique answer. No entire dialogue was rejected. The untimed stage-one inventory counted top-level games only. The frozen test follows direct references in nested games too.

| Participant quartet in replay order | Onset contrast | End contrast |
| ---: | ---: | ---: |
| 1 | 0.046 | −0.567 |
| 2 | −0.008 | 0.693 |
| 3 | −0.263 | −0.531 |
| 4 | −0.030 | 0.666 |
| 5 | −0.283 | 0.416 |
| 6 | 0.179 | 1.057 |
| 7 | 0.682 | −0.995 |
| 8 | −0.210 | −0.373 |
| 9 | 0.266 | 0.515 |
| 10 | 0.183 | 1.026 |
| 11 | 0.293 | 0.255 |
| 12 | 0.029 | 0.395 |
| 13 | 0.256 | 0.835 |
| 14 | −0.050 | 0.296 |
| 15 | 0.041 | 0.266 |
| 16 | 1.125 | 1.962 |

## Pooled ratio and limits

For all human moves, the pooled mean same-speaker / different-speaker onset gap was 0.832 on 8,226 same-speaker and 18,721 different-speaker gaps, versus a shuffle median of 1.118 [1.095, 1.139] across 2,000 within-speaker interval shuffles. For non-overlapping pairs the ratio was 0.867 on 5,916 and 13,321 gaps, versus 1.081 [1.059, 1.104]. The shuffle retains each speaker's intervals within a bout and changes their alignment. The pooled ratio can take the opposite direction from the original whale inference even where many manually linked handoffs occur.

On the seven S01 development dates the descriptive ratios were 2.133 on 826 same-role and 1,497 different-role gaps and 1.352 on 826 and 875 non-overlapping gaps. These are annotation-role changes on a tag's clock. S01 has no corresponding answer labels, continuous annotation coverage or independently established arrival at another whale. [#2379](https://github.com/DenisSergeevitch/whales2human/pull/2379) asks a separate direct whale-clock question. The human result leaves the original whale conclusion in place.

Map Task coders could hear timing when assigning games. The reviewer identified 66 of the 130 retained cross-game controls as questions. The recount finds the same 25 `check`, 22 `query_yn` and 19 `query_w` moves. Many could be clarifying responses within the shared task. The comparison distinguishes annotated same-game answers from different-game moves that can still respond to the preceding speech. Question type, instructions and listener feedback can all affect local speech rate. A separate conversation corpus with independently coded links and a more balanced set of cross-game switches would narrow the clock comparison. [Review](https://github.com/DenisSergeevitch/whales2human/pull/2385#pullrequestreview-6489822402).

## Replay

Use the pinned Anderson et al. [Map Task NXT v2.2 archive, S1533M](../../SOURCES.md#s1533m-map-task-dialogues) (CC BY-SA 4.0) and Sharma et al., DSWP and Project CETI [dialogue CSV, S01](../../SOURCES.md#s01-dominica-dialogues). The matching Zenodo copy of S01 is CC BY 4.0. Both programs verify SHA-256. No transcripts, source annotations or whale rows are included.

```sh
python -I -X utf8 experiments/turn-speed-human/run.py MAP_TASK_ZIP S01_CSV
python -I -X utf8 experiments/turn-speed-human/check.py MAP_TASK_ZIP S01_CSV
```

The second program independently traverses XML with a DOM reader, uses rational timestamps and checks 558/130, all three main effects and intervals, the class means, quartet omission ranges and both S01 ratios. The scorer implements the committed rules. The independent checker covers the primary comparisons and does not check the secondary pace-adjusted interval. The post hoc script recounts the labels of controls retained in primary mixed cells and separately computes the grouped pace-adjusted end contrast and its bootstrap intervals. It uses the frozen candidate extractor and requires only the Map Task archive.

```sh
python -I -X utf8 experiments/turn-speed-human/review.py MAP_TASK_ZIP
```
