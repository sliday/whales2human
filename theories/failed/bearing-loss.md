# T-1877 · Adding angular separation worsened the forecast of track loss on ADEON

[#1877](https://github.com/DenisSergeevitch/whales2human/pull/1877) · [First plan commit](https://github.com/weals-theater/whales2human/blob/e46594b0ec361003fc06ac494fd0a94a79cf1d7a/experiments/bearing-loss/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/bearing-loss/plan.md)

**Retire this rule.** Across 64 evaluation decisions the equal-date Brier loss rose from 0.251533 to 0.255691 with angle, against 0.255100 after shifting angles within files. The fitted slope also had the wrong sign.

[#1152](../../theories/current/adeon-onsets.md) asked whether a neighboring train's acceleration warns of a second acceleration. Here the outcome is **losing the ability to score B** within 13 seconds of the original decision. Confusing two nearby directions could censor precisely the examples needed to answer the listener question. Neither direction identifies an animal.

### Comparison

We used every calibrated row, with the split and detector clock unchanged. The five training groups gave 380 decisions, including 282 unknown outcomes. In chronological order the counts were 1/1, 1/2, 1/1, 105/138 and 174/238. Among six evaluation groups, 45/64 outcomes were unknown. Five groups contained both outcomes, passing the primary support rule.

Ridge logistic regression compared rhythm, recent activity, site class and cue status against those features plus the cosine of the A–B angle. Positive slope would mean higher loss risk at smaller separation. The observed slope was −0.142731. The decoy uses the next row's angle in the same file, wrapping at its end.

| Evaluation date | Unknown / decisions | Baseline | With angle | Decoy | Closer when unknown, same B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2019-03-28 | 3/3 | .15611 | .17771 | .17793 | — |
| 2019-05-24 | 13/15 | .10816 | .10985 | .10605 | 2/2 |
| 2019-10-28 | 21/27 | .18487 | .18624 | .18636 | 4/4 |
| 2020-03-22 | 3/7 | .32858 | .33569 | .33549 | — |
| 2020-09-29 | 4/10 | .40829 | .40813 | .40827 | 1/3 |
| 2020-12-11 | 1/2 | .32319 | .31652 | .31650 | — |

For example, at event 20190328T134139Z-1 the angle was 16.03°. The detector lost coverage while the predicted loss probability fell from .656 to .626. The average gain of −.004158 misses the +.01 target and remains negative under every evaluation-date omission (−.006323 to −.000668). An additional post-score check omitted one training date at a time. Removing either large training date reversed the gain to +.003744 or +.004956 but both slopes remained negative and the corresponding decoys still did better.

### Why the same-track result differs

Within a file and B, the unknown outcome had the smaller angle in seven of nine unlike pairs, averaging 0.778 across three groups. That comparison holds B fixed but falls one pair short of the required ten, and pairs can share rows. The predictive test includes all B tracks and all causes of censoring, including one recording edge and one suspected copy. The 15° eligibility floor already excludes very close directions. This rejects the proposed predictor on selected occasions. It does not show that crossing tracks are safe or that missed pulse sequences mean silence.

## Reproduction

University of New Hampshire and JASCO Applied Sciences (2020), ADEON, NOAA NCEI doi:10.25921/0ysj-0c90 under the NCEI archive terms. Uses only the published #1152 decision ledger pinned by SHA-256. No audio is distributed. Both scripts use the SHA-256 checked [decision ledger](../../experiments/adeon-onsets/results/decisions.csv). No downloads needed.

From the repository root use Python 3.14 with NumPy 2.5.5 and SciPy 1.18.1.

```sh
python3 -I experiments/bearing-loss/run.py
python3 -I experiments/bearing-loss/check.py
```

A second logistic implementation used Newton updates and confirmed all three Brier losses and the angle coefficient to within 0.0000001. Codex wrote both calculations and checked them on the same inputs. This verifies arithmetic only. All recordings were already examined. No new encounter or change to translation progress.

**Next step.** Track the same sound source with a second array through dropout and collect more comparisons of one B at varying separations.
