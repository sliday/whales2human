# T-1288 · Caller end time added no gain on the selected marks

2026-12-23 · @SeiOkami with OpenAI Codex · [#2379](https://github.com/DenisSergeevitch/whales2human/pull/2379) · [Parent T-1288](../../theories/failed/turn-speed.md)

The end-relative profile tied the personal-clock model at **0.565693 nats per mark**, with two supported dates against five required. The profile’s coefficient was zero in every date fold. The test was inconclusive under the [frozen plan](plan.md). It used the same Dominica encounters as the parent, which reproduced the shorter gaps between roles from shuffled personal rhythms.

## Which clock helped?

At each next marked onset, classify continuation of the last labeled role, return of the other known role, or a new role. The prior marked codas supply timing, durations, personal intervals, local rates and run lengths. The primary contrast counts only cases where the personal return probability is at most .45 and the same delay profile gives different predictions on the preceding coda’s onset and end clocks.

| Selection | Marks | Pooled clock | Personal clock | Onset profile | End profile |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary contrast, 12 dates with rows | 83 | .634128 | .565693 | .565613 | .565693 |
| All eligible, 13 dates | 851 | .630793 | .586386 | .588453 | .586386 |
| Primary contrast, lexically first tag | 75 | .652758 | .593162 | .595372 | .593162 |

Loss is averaged across marks within dates and equally across dates. The primary contrast contained 68 continuations, 13 returns and two new roles. Only 2 March and 26 March 2015 had at least ten rows and both known outcomes, contributing 28 and 16 rows. Omitting 2 March left zero gain over the strongest comparator. The descriptive 95% date-bootstrap interval for gain over the onset profile was [−.01069, +.01582], versus [0, 0] for the identical personal and end fits. The planned gain was +.01 against every comparator.

From 3,083 selected marks, 8 were invalid, 14 tied, 1,850 lacked the required prefix and 360 overlapped or touched a preceding coda. The separate overlap tally was 355 returning roles and five new roles. Of 851 eligible marks, 315 had differing profiles before applying the personal probability gate. One 16 April 2014 candidate introduced a third role and all four bets missed it. The optional replay exports all 16 primary rows missed by at least one model to a private caller-selected file.

## Controls and independent replay

Permuting interior run lengths within role kept the original pooled clock, role counts and the inventory of runs. Circular rotations moved whole blocks of a role’s short gaps around its own clock. Only 63/199 and 11/199 draws respectively retained all observed contrast dates. The upper-tail fractions were .4375 and .1667, with 180 usable draws required per control. The synthetic end profile gained .006269 against the stronger of the personal and onset models, below the .01 discrimination floor. The zero-increment synthetic gain was zero. There was no reason to change the eligibility or comparison after these checks.

The independent program walks backward from each onset and uses a different optimizer. It reproduced the 851 eligible marks, 315 clock disagreements, 68/13/2 contrast outcomes and all four rounded losses. It caught a missing run-length feature in the first scorer. The corrected result retains the same verdict. The [decision record](decisions.md) preserves the initial fit and correction. Changing target and later role labels and durations left the 851 prefix feature vectors unchanged.

## Post hoc review checks

[Review](https://github.com/DenisSergeevitch/whales2human/pull/2379#pullrequestreview-6489821858) raised disputed wearer credits and the coefficient bound. Local role 1 is used as wearer credit. The [paired-tag work](../../theories/current/pair-voice.md#what-was-compared) identifies distinct wearers on both 29 April 2014 and 31 March 2015. Across those dates, 37 candidate coda pairs on sw119a/sw119b and eight on sw090a/sw090b had role 1 in both views, equal click counts, all gaps within 2 ms, and start differences within 0.5 s of the [previously published offsets](../README.md#w02-by-whale). For copies of the same emission, the two wearer credits cannot both be right. The timing and gap agreement cannot establish which credit is wrong.

Following the [earlier duplicate-credit screen](../../theories/failed/wait-count.md#disputed-wearer-credits), invalidate both sides of every same-day, cross-tag role-1 match with the same count and all gaps within 2 ms, including one-to-many matches. This deliberately includes candidates outside the offset windows and on 1 April, where the gap screen alone cannot establish a shared call. The screen flagged 109 views, 56 on selected tags. Keep the original tag choices, break histories at invalid marks, then refit all date folds. Eligible marks fell from 851 to 837. The primary contrast still had 68 continuations, 13 returns, two new roles and two supported dates. The personal and end profiles still tied, at **0.566385 nats per mark**.

On the original data, the independent optimizer also refit the end profile with the coefficient free to take either sign. Its coefficient was negative in all 13 training folds, from −0.412392 to −0.199817 on the log-odds scale. The planned nonnegative constraint put all 13 estimates on the zero boundary, where the end model reduces to the personal model. The signed coefficients describe the training fits. They do not establish a reverse-direction forecast or change the planned verdict.

## Scope and replay

S01 dialogue onsets, inter-click gaps and local roles are from Sharma, Gero and colleagues with Project CETI and the Dominica Sperm Whale Project. S19A contributes date metadata only, from Assayag, Gero, Paradise and Diamant and the same field project. Both program inputs are hash-checked. These are previous-use recordings, with one tag per date and all other dates used for a fold’s training. Annotation gaps may hide additional starts. The models condition on a listed onset and use earlier retrospective annotations, without verified caller identity, hearing, or a forecast of whether any coda will occur. A stronger test needs continuous recordings with independently attributed sources, enough contested clock cases on multiple dates, and controls that keep those dates represented. [S01 and terms](../../SOURCES.md#s01-dominica-dialogues) · [S19A and terms](../../SOURCES.md#s19a-retagged-deployment)

Run from the repository root with Python 3 and NumPy. The checker also uses SciPy. Set the variables to the two pinned CSV paths.

```sh
python -I -X utf8 experiments/turn-clock-race/score.py --dialogues "$DIALOGUES" --retag "$RETAG"
python -I -X utf8 experiments/turn-clock-race/check.py --dialogues "$DIALOGUES" --retag "$RETAG"
python -I -X utf8 experiments/turn-clock-race/review_check.py --dialogues "$DIALOGUES" --retag "$RETAG"
```

Expect the primary scores above and `INCONCLUSIVE`. To inspect missed classifications locally, add `--misses` followed by a private output path to the scorer. Each output row gives the original line number and outcomes encoded as 0 continuation, 1 return or 2 new role.
