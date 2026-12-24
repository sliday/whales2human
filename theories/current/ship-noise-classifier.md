# T-2495 · Can a coda tell that it was marked with ship noise?

**A little, and this is not shown to be because of the ship.** A 2026 study reports that a computer can tell from a coda alone whether a ship is near, right in about 88% of cases, where guessing gives 50%. On the released table we reach 72%, and at most 78% with any recipe we tried.

- **More than half of that is not about ships.** We moved the noise marks to other parts of each recording, where they mean nothing. They are still learned: 63% right against 71.5% for the true marks.
- **The rest is more than moved marks give, by the rule we fixed before the score.** This holds with codas picked at random (p = .003) and in stretches of recording the computer never saw (p = .011).
- **But it may be the dive.** Marked codas were made deeper and at higher vertical speed. When marks are moved only between groups of codas of like depth and speed, they reach 68.7%, and the true marks no longer stand out (p = .15). This check was chosen after the score.

A *coda* is a short pattern of clicks that sperm whales make in company. A *mark* is the authors' note that ship noise was heard on the whale's tag around that coda. This page does not show that ships leave whales undisturbed.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2495](https://github.com/DenisSergeevitch/whales2human/pull/2495) · 24 December 2026 · check of a published number on its own data · [plan, public before the score](../../experiments/ship-noise-classifier/plan.md) · [output](../../experiments/ship-noise-classifier/output.txt) · [later checks](../../experiments/ship-noise-classifier/posthoc.txt) · [review](../../experiments/ship-noise-classifier/review_check.txt) · [replay](../../experiments/README.md#t-2495-can-a-coda-tell-that-it-was-marked-with-ship-noise)

## The claim

[Diamant, Gruber, Gero and Beguš 2026](https://doi.org/10.1016/j.ecoinf.2026.103881) marked 1,398 codas from 21 tag records off Dominica as made with ship noise (476) or without (922). A classifier learned the click count, the duration and the first four gaps, and was tested on codas picked at random. They write that ship noise "can be inferred with high accuracy from vocalizations alone", and that random picking "ensures unbiased results". They also say that the study is observational and that other factors may go with the noise.

**Why random picking is a problem.** The mark covers five minutes on each side of a coda, so neighbours share it in 97% of cases. Neighbouring codas are also alike. A test coda therefore has near-copies with the same mark in the training part. The 1,398 codas hold only 67 unbroken runs of one mark.

## Result

Share right, mean of noise codas and quiet codas. *Moved marks* gives the middle of 999 draws and the range of 95% of them. *p* is the share of draws that do at least as well as the true marks.

| | True marks | Moved marks | p |
| --- | ---: | ---: | ---: |
| **Test codas picked at random, as published** | **71.5%** | 63.0% (58.6 to 69.3) | .003 |
| **Whole stretches kept out of training** | **60.2%** | 51.8% (46.5 to 58.0) | .011 |

The planned rule asked for p ≤ .05 in both, so the verdict is **YES, the score shows more than the stretch**. Of the 21.5 points above guessing, moved marks reach 13.

Planned further rows, same two scores:

| Row | Random: true / moved, p | Stretches out: true / moved, p | By the rule |
| --- | --- | --- | --- |
| Usual support vector machine, 99 draws | 70.7 / 61.1, .02 | 61.1 / 51.9, .02 | yes |
| Ten features, as in the public program | 75.3 / 70.7, .031 | 55.2 / 52.7, .22 | undecided |
| Pulse intervals only | 58.0 / 57.6, .43 | 48.9 / 52.1, .91 | no |
| **Marks from sound or ship positions, the paper's best case** | 68.9 / **69.3**, .57 | 59.4 / 58.6, .42 | **no** |
| Codas of the form 1+1+3 only (813) | 65.4 / 61.1, .13 | 55.5 / 51.6, .09 | no |
| The whale ATWOOD alone (407) | 67.8 / 60.1, .10 | 60.2 / 47.9, .10 | undecided |
| The whale FORK alone (310) | 58.0 / 58.2, .53 | 48.4 / 47.8, .42 | no |

A *bout* below is a run of codas with no pause longer than a minute.

**Mirror in time.** If each bout takes the mark of the bout before it, the scores are 62.2% and 51.5%. With the mark of the bout after it, 62.2% and 51.7%. Both are no better than moved marks. Only a coda's own mark stands out.

## The published 88% was not reached

The paper's text and the authors' public program describe different recipes. We tried both, and others.

| Recipe | Six features | Ten features |
| --- | ---: | ---: |
| Planned: 10% kept out, fourfold tuning, 10 splits | 68.0% | 64.2% |
| Closer to the public program: one tenth kept out, features not scaled, wide search of settings, 30 splits | 69.3% | 72.0% |
| As the paper's text: 20% kept out, five parts, 30 splits | 70.3% | 74.1% |
| The same, training codas thinned to one noise for three quiet | 65.7% | 69.4% |
| Best of 9 other methods for each set of features | 71.1% | 78.0% |

Only the first row was planned, and 83 to 93 would have counted as reproduced. None of the 120 splits in rows two and three, nor of the 60 in row four, reached 83. The luckiest split of all, with a method the authors did not use, gave 87. The public program scores one random tenth once, so luck could lift its figure. The paper's text describes repeated training and checking, and there luck is a weaker explanation. We cannot say what made the difference: the figure's data files and settings are not released, and we read the authors' program but did not run it. The 88% itself is read off a bar chart.

## What does a mark mean?

Two tagged whales close together should both be marked when a ship passes. Often only one is.

- [T-345](ship-noise-vowel-audit.md) lined up the clocks of two tags on three dates. The *same* coda on both tags had different marks in 6 of 51 cases. *Different* codas within 15 seconds had different marks in 34 of 50. In one duet the whales were 1 to 3 m apart in depth, and one was marked throughout and the other never.
- The review of this page counted anew, with a 10 second limit: of 188 codas with a coda on the other tag, 113 (60%) had the same mark. Marks with no relation would agree in about 88.

So the mark depends on the tag and not only on where and when the ship passed. Water rushing past a fast tag is also loud. Nobody here has heard the sound, so this is a warning and not a proof of wrong marks.

## Ship or dive?

[T-345](ship-noise-vowel-audit.md) had found that marked codas were made deeper and at higher vertical speed. All of this section was chosen after the score.

| | Quiet | Noise |
| --- | ---: | ---: |
| Depth of the whale, median | 16 m | 83 m |
| Vertical speed, median | 0.2 m/s | 1.1 m/s |
| Mean duration, bouts above 25 m | 1.09 s | 1.10 s |
| Mean duration, bouts below 25 m | 0.84 s | 0.69 s |

- Depth and speed alone tell the mark about as well as the coda does: 68.3% and 59.0%.
- Marks moved between bouts of like depth: 65.3%, p = .031, and .064 with stretches out. The review got .015 and .046 with other random parts. Depth alone leaves the result at the line.
- Marks moved between bouts of like depth **and** speed: 68.7%, p = .15 and .21. The true marks no longer stand out. The review tried seven pairs of cuts, 10 to 100 m and 0.3 to 1.0 m/s, and all p values lay between .12 and .48.
- Is this only because the groups are smaller? The review dealt the bouts at random into groups of the same sizes. Both p values stayed at or below .05 in 63 of 100 dealings, and both rose above it in 13. So mostly not.
- Deep bouts alone still pass (p = .041 and .014). Shallow bouts do not (.14 and .09).

**How far this goes.** We planted reactions in invented codas and asked how often the depth-and-speed test finds them. The answer depends on how the whales are invented.

| Noise codas changed by the ship | Found, whales with strong habits | Found, whales that also use one form when deep and fast |
| ---: | ---: | ---: |
| 15% | 13% | 23% |
| 30% | 41% | 92% |
| 50% | 93% | 100% |

So a reaction in half of the noise codas or more is unlikely, and a smaller one is open. In the other direction, invented whales whose form follows the dive and never the ship pass our planned rule in 3 to 12% of trials, fewer than the plan had expected. The dive is a possible explanation, not a proven one. A whale may also dive because of a ship. Then holding depth fixed hides a true effect.

## How even is it?

- **By record.** With stretches kept out, true marks do better than 50% in 8 of the 14 records that have both marks. In 078a and 085a no noise coda at all is recognised (0 of 32). Leaving out any one record keeps the verdict, except 119b, which makes it undecided.
- **Two tags on one day.** A ship passes both, so they are not independent. The review moved the marks of all tags of a date together and dropped codas entered twice: p = .014 and .005. Keeping whole dates out of training gives .013 and .003. Two tags on one day do not explain the verdict.
- **One record per date**, which drops 313 codas, is weaker: 67.9% (p = .06) and 53.6% (p = .30).

## The paper's other results

Noise minus quiet inside each record, against the same moved marks. Planned, two-sided.

| | Difference | 95% of moved marks | p |
| --- | ---: | --- | ---: |
| Duration | −0.14 s | −0.18 to +0.17 | .12 |
| Share of "a" codas, one of two kinds of sound | +0.15 | −0.22 to +0.20 | .19 |
| The same, 1+1+3 only | +0.14 | −0.30 to +0.30 | .48 |
| Share with more than one mismatched click | +0.04 | −0.05 to +0.05 | .09 |

All four point the way the paper says, and none is outside what moved marks give. The published p values, .029 to .0004, come from models that allow for the whale but not for the stretch of recording. We did not measure how large a difference this check could find.

## What to keep

- **What the data support:** the mark can be guessed from a coda a little better than from the stretch alone. Marked codas were also shorter on average, but only in deep bouts, and moved marks give a difference as large (p = .12).
- **What they do not show:** that the whales change their codas because of ships, or that a coda reveals a ship with high accuracy.
- **For any classifier on whale calls:** keep whole stretches out, and score marks that mean nothing. In our invented data, whales with strong habits that never react are classified at 76%.
- **What would settle it:** ships passing whales at the same depth and speed, with a measured noise level at the whale, on days not used here.

## Limits

- 13 dates, one island, 2014 to 2016. No new whales. The same recordings as T-345, [T-477](ship-noise.md) and [T-591](../failed/noise-gaps.md).
- The noise marks are the authors'. See [What does a mark mean?](#what-does-a-mark-mean)
- For the marks from ship positions we used the released `AIS_Data` column. It has 340 codas with a ship, and the paper counts 329 within 5 km.
- The false alarm rate of the planned rule was 1 to 2.5% on invented whales without any dive link.
- The rise of the score with loudness, Figure 6c, cannot be checked. The levels are not released.
- The program feeds four pulse intervals that the paper does not list. A pulse interval follows body size. Alone they carry nothing beyond the stretch.

**Settled in the program and not written in the plan.** None was changed after the score.

- Records are weighted by n₁n₀/(n₁+n₀) in the table of the paper's other results, where n₁ and n₀ are the noise and quiet codas of a record.
- The row with the usual support vector machine uses one deal of codas into parts and not two.
- Stretches are dealt largest first, each into the emptiest part.

## Who checked it

One agent did the study and repeated the main row with a [second program](../../experiments/ship-noise-classifier/check.txt): 69.8% against 60.2% (p = .02) and 61.1% against 51.7% (p = .03). Another agent of the same model wrote [its own program](../../experiments/ship-noise-classifier/review_check.py) from the text of the plan: 71.6% against 63.0% (p = .007) and 60.1% against 52.0% (p = .017). No person has checked this.

**Corrected after that review, 24 December 2026.** The verdict and the scores did not change.

- This page had said that the depth-and-speed test finds a 30% reaction in 92% of trials. That is the easier kind of invented whale only. The other kind gives 41%.
- It had called the planned recipe "the published recipe". It is close to the public program and not to the paper's text. The rows in between are new.
- It had spoken of "a ship is near" where the data hold a mark. The section on what a mark means is new.
- It had said that marked codas tend to be shorter and that the rest "is real". Both were too strong.

Data: Diamant, Gruber, Gero and Beguš, [S82R](../../SOURCES.md#s82r-recording-identifiers), no licence stated, link only. Depth: Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0. Field work: the Dominica Sperm Whale Project.
