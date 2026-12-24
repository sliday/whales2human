# T-1765 follow-up · Too few judged Gulf motif cards to compare agreement

**Inconclusive.** In the judged four-click coda cards, 9 of 142 had the close-pair/two-wide-gap motif. The frozen same-class, same-hour and 3 dB matched comparison found only 7 pairs across 3 hours on 3 dates, below its minimum of 10 pairs, 5 hours and 3 dates. Six of seven motif cards and six of seven controls had agreeing judges: a paired difference of 0. The narrow audit is unresolved because support is too small; this is not evidence that judges agree equally or that the calls are true codas.

2026-12-23 · @SeiOkami with Codex · [Draft #2016](https://github.com/DenisSergeevitch/whales2human/pull/2016) · [frozen plan](../../experiments/gulf-motif-agreement-plan.md) · [score and independent replay](../../experiments/README.md#gulf-coda-motif-and-judge-agreement)

## What was compared

From T-1765's already examined derived tables, 660 judged cards linked one-to-one to the call table. Restricting to four-click rows labelled `coda` left 142 cards: 9 motif and 133 other. Motif gaps were fixed at 36–65, 215–300 and 170–290 ms. Agreement meant both judges said yes or both said no; one yes was disagreement.

The frozen pairing used the same card class (`what`), hour and 3 dB level bin, with no card reused. The seven pairs contained six agreed motif cards and six agreed controls. By motif status, vote counts (`yes=0/1/2`) were 0/1/8 for motif cards and 81/12/40 for other cards. Eight of the nine judged motif cards were unanimously accepted. The [#1765 figure caption](gulf-codas.md) already reports these same eight unanimously accepted motif cards among its 82 accepted codas. The 8/9 figure uses the same observations and includes the motif cards that could not be paired.

The agreement difference was zero on each matched date.

| Date (UTC) | Pairs | Motif cards with agreeing judges | Control cards with agreeing judges | Paired difference |
| --- | ---: | ---: | ---: | ---: |
| 28 June 2018 | 2 | 2/2 | 2/2 | 0 |
| 4 July 2018 | 1 | 0/1 | 0/1 | 0 |
| 9 July 2018 | 4 | 4/4 | 4/4 | 0 |

The frozen match left **2 motif cards** (0153, 0245) and **126 non-motif cards** unmatched. Both replay programs print the counts and all unmatched card IDs. Omitting the largest hour, **9 July 2018 at 10:55 UTC**, leaves three pairs, with **2/3** agreements for each group and a difference of zero.

## Limits and next evidence

All cards come from the same S6 Gulf deployment and had already been reviewed. The judges were language models looking at pictures, and the hidden 7 July codas showed them this same rhythm. July 7 defined the motif and its cards were excluded from scoring here, but familiarity with the form could influence later votes. For evidence that the rhythm recurred, use [T-1765's judge-free count](gulf-codas.md#what-is-in-the-82-codas) of 24 among 1,705 detected four-click calls across the 40 hours. The votes measure agreement on the selected cards.

All nine motif cards come from just three hours, including the two unmatched motif cards. Each can appear in at most one pair, so this pool can supply at most nine pairs across three hours. The frozen gates require ten pairs across five hours. Agreement was already **121/133 (91%)** on all non-motif cards, leaving about nine percentage points of headroom at that descriptive rate. This illustrates the difficulty of clearing the +0.20 gate. The gate itself applies to matched controls.

The linkage screened all 660 candidate cards in the existing judged tables. A follow-up needs newly judged four-click motif cards and same-hour, same-class controls in the same 3 dB bins, with enough new hours to reach the frozen support minimum. Judges who have not seen the hidden motif exemplars could help assess agreement independently of that exposure. Hours and calls may reflect the same whales, and expert adjudication and independent recordings would be needed to establish label accuracy or a biological interpretation.
