# Does an unexpected third click predict a quicker return?

**This forecast failed.** Knowing the first gap helped predict the second
gap in the same call on all 14 dates. Once the actual intervals and recent
history were available, adding how surprising that gap was made the next
recorded start of the tag wearer slightly harder to predict. There is no
reliable indication here that surprise speeds up a return.

Exploratory T02 analysis by @danissimov with Codex. [Plan](plan.md)
committed locally at 2c1f809 before scoring. Primary analysis f0a0d1a.
[Additional checks](checks.md) specified after the first result.
Related [identity-coda test](https://github.com/DenisSergeevitch/whales2human/pull/189)
used a fixed rhythm label. Here the identical gap can score differently
after different histories, and the forecast starts at click three.

## What was measured

On the recorder, A is a local non-wearer label. B is the whale wearing
the tag. For each eligible third click of A, predict the seconds to the
next annotated B start, conditional on that start being observed more
than 100 ms and at most five seconds later. Each B return counts once.
A missing mark tells us nothing about silence. No inference about the
probability of a reply is possible from this conditional comparison.

Within one recording segment (REC) and A role, count earlier usable
openings that reached click three before A began. Let p be the frequency
of the current second-gap bin with half a count added to each of eight
bins. Among the n earlier openings matching the first bin, let m also
match the second. Score the observed second gap as −log2((m+4p)/(n+4))
bits. This gives credit for context only when there is matching history.
These are probabilities of bins, not of exact continuous times.
The [plan](plan.md) lists edges, eligibility and thresholds.

Four ridge regressions predict ln(seconds). Each training window gets
one vote. Scores average within date then over dates. No future rows
enter the predictor history. Quality screens and the requirement for
an observed return are retrospective.

| Information available | Development MSE | Later MSE |
|---|---:|---:|
| B time since last start, prior interval or missing flag, recent count | 0.855685 | 0.856234 |
| Also A's two gaps, absolute log ratio, duration, recent non-focal count, history depth | 0.792901 | 0.813483 |
| Also marginal surprise −log2(p) and matching history count | 0.780812 | 0.802679 |
| Also conditional surprise | 0.789890 | 0.803452 |

**Primary comparison:** error rose 1.16% and 0.10% instead of falling at
least 2%. Mean absolute errors on the seconds scale rose from 1.132 to
1.137 and 1.048 to 1.050. The fitted slope was +0.0191 log seconds/bit,
opposite to the predicted direction. Dropping the largest date flipped
it to −0.0325. Neither estimate supports a stable effect. The improvement
over pace alone includes several timing and activity features and cannot
be assigned to surprise.

### Date results

Positive gain means lower squared log error with conditional surprise.
The acoustic columns score A's second gap in bits, lower is better.
Each development prediction excludes its entire date and other dates
with the same identified wearer. Later predictions use development only,
also excluding a shared wearer. The later panel includes six dates already
used by the project plus 103a. It is an exploratory transfer check.

| Date | Tag | Returns | Marginal MSE | Full MSE | Gain | Acoustic bits saved |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 106a | 5 | .438201 | .433338 | +.004863 | .109 |
| 2014-04-24 | 114b | 4 | .098455 | .098517 | −.000062 | .504 |
| 2014-04-29 | 119a | 3 | .538912 | .540428 | −.001516 | .438 |
| 2015-03-02 | 061b | 90 | 1.006700 | 1.009976 | −.003276 | .579 |
| 2015-03-19 | 078a | 13 | 1.071430 | 1.067453 | +.003977 | .565 |
| 2015-03-26 | 085a | 23 | 1.093991 | 1.160107 | −.066116 | .508 |
| 2015-03-31 | 090a | 7 | 1.217997 | 1.219410 | −.001413 | .724 |
| 2015-04-01 | 091a | 19 | 1.001410 | 1.004288 | −.002878 | .236 |
| 2015-04-07 | 097a | 4 | .381006 | .377471 | +.003535 | .533 |
| 2015-04-10 | 100b | 7 | .443996 | .441397 | +.002599 | .187 |
| 2016-04-12 | 103a | 3 | .732213 | .727491 | +.004721 | .417 |
| 2016-04-24 | 115b | 3 | .376349 | .382337 | −.005988 | .632 |
| 2016-05-12 | 133a | 1 | 1.830722 | 1.834832 | −.004110 | .378 |
| 2016-05-13 | 134a | 4 | .853057 | .856349 | −.003291 | .009 |

Acoustic log loss decreased from 1.838 to 1.349 and 1.487 to 1.145 bits
per scored opening. This describes the selected returns only. In S19A
rows 1837 → 1839 the wait was 4.881 s. Adding surprise shortened the
prediction from 0.817 to 0.706 s, worsening a large miss. Rows 1239 →
1240 improved from 0.363 to 0.322 s for a 0.140 s wait.

### Attempts to overturn the result

- **Shifts favored alignment.** On 131 and 33 movable cases, the actual
  score beat the average of all nonzero rotations within segment and
  local role (0.68525 vs 0.69297 and 0.63125 vs 0.63677). Shuffling
  can make a score incompatible with the raw gaps. The original model
  still failed against simply omitting the conditional score.
- **Date sensitivity.** Only 2/7 and 3/7 dates improved. Dropping each
  date from the averages gave gain ranges −.01140 to +.00043 and −.00169
  to +.00010. Refitting without 2 March raised errors by 1.94% and
  0.22% versus marginal. No independent-call uncertainty assumption.
- **Ambiguous timing and labels.** Keeping only leads above 300 ms left
  129 and 35 cases, both losses. Requiring S01 agreement on current,
  prior B and target roles, onsets and available first two gaps left
  143 and 37, again both losses. Repeating selection and fitting on S01
  directly gave 143 and 39 returns, errors up 2.08% and 0.33%. S01
  lacks 103a. This recount overlaps S19A.
- **Post hoc.** Adding conditional surprise directly to raw features
  gave .803216 vs .792901 and .815324 vs .813483. Restricting original
  predictions to complete prior B calls ending before A started left
  137 and 39 returns, both losses. Weighting individual windows equally
  also retained the primary losses.

### Selection audit

One analysis tag per date. The 145 and 41 windows span 31 and 18
segments. The alternate tags only flag contested wearer assignments.
The independent encounter count is unknown. The parser stops at the
first nonpositive or unavailable interval and rounds times to microseconds.
The first read stopped on 157 blank focal labels on unused 133b.
They are all non-focal by role with IDN 0, and were skipped before
scoring. S01 screens that tag separately.

| Counts in order | Development | Later |
|---|---:|---:|
| Marked sequences | 2462 | 609 |
| Reconstructed marks | 13930 | 3423 |
| Non-focal sequences considered | 1507 | 381 |
| Invalid opening | 12 | 4 |
| Competing click | 65 | 23 |
| Possible echo | 2 | 0 |
| No prior A opening | 118 | 56 |
| No recent B | 640 | 175 |
| B mark during opening | 344 | 60 |
| Already forecast this return | 97 | 6 |
| Disputed history | 1 | 1 |
| Missing or later than five seconds | 70 | 12 |
| Too early | 13 | 2 |
| Disputed target | 0 | 1 |
| Scored | 145 | 41 |

Tag arrival can differ from perceived time. Neither direct paths nor
stable individual identity for A have been verified. A role can pool
multiple whales. The earlier movements of both whales, noise and shared
activity remain incompletely observed. A stronger test needs continuous
coverage with synchronized paired tags and independent source locations,
so both the chance of returning and the timing can be measured.

## Replay

Python 3.11+ standard library. Run at the branch root. Keep both inputs outside the checkout in one
folder and set D to it.

- Save [Assayag, Gero, Paradise and Diamant (2026), S19A](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  as `retag.csv`. Dominica Sperm Whale Project field recordings. Only
  timing, local assignment and wearer fields used. [Version and terms](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s19a-retagged-deployment).
- Save [Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), S01](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  as `dialogues.csv`. Project CETI and Dominica Sperm Whale Project.
  [Version and terms](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s01-dominica-dialogues).
  Both SHA-256 values checked in the validator. No source data bundled.

```sh
D=/path/to/inputs
python3 -I -B experiments/test_surprise.py
python3 -I -B experiments/surprise.py "$D" --cases "$W/surprise-cases.csv"
python3 -I -B experiments/check_surprise.py "$D/retag.csv" "$W/surprise-cases.csv"
```

Expect 13 tests passing. One seeded synthetic run gave 50.14% improvement
with a large injected response and 0.16% with noise alone. This is a
functionality check, not a power estimate. The case export includes
source rows (header = 1), predictions, errors and shift losses. A second
implementation checked all 186 selected rows against the source, rebuilt
the bit scores, and reproduced raw, marginal and full predictions to
within 1e-9 seconds using coordinate descent. It does not independently
reconstruct the entire exclusion funnel.
