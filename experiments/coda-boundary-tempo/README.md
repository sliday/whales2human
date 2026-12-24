# T02 · A drop in predictability across openings did not improve the next-role forecast

> Part of [T-1832](../../theories/failed/type-change-turn.md) · [#1832](https://github.com/DenisSergeevitch/whales2human/pull/1832). A second way of measuring the same idea, with tempo bins in place of type labels and the fourth click in place of the last. The owner ran it with another agent the same day. Its plan was written before its score according to its notes, but was not committed first, so read it as a sensitivity check. It shares the owner, the dates and the table with the main test, so it is a second way of measuring and not corroboration ([#2502](https://github.com/DenisSergeevitch/whales2human/pull/2502)).

23 December 2026 · @danissimov with OpenAI Codex · Exploratory
[Plan](plan.md) · [Shared rhythm](https://github.com/DenisSergeevitch/whales2human/blob/747c6fda05e9fd034a701fa10942273c5bd84e1b/theories/current/shared-rhythm.md) · [Replay](#replay)

**Adding the sequence of opening tempos increased error by 0.63% on
development dates and 4.70% on later dates.** In both cases the model
already knew the recent timing and which roles had been active. Moving the
new cue to other calls made the forecast worse still. Beating a misplaced
cue was insufficient to show that including it helped.

## What was predictable at click four?

Take three consecutive marked starts P, Q, A on one recorder. A carries a
non-wearer label. At its fourth click predict whether the next marked
start belongs to the wearer B. Score only the first unambiguous eligible
start more than 100 ms and at most five seconds later. Each of the 237
scored cases has a distinct target. The 50 recording segments share 14
dates. None was reserved for confirmation.

The two transition scores use the same eight tempo bins and probability
smoothing. One describes the three gaps inside A. The other describes the
mean of the first two gaps of each of P, Q and A. In both, a large score
means the second transition was less predictable than the first.
The [plan](plan.md) gives the equations,
timing rules and exclusions. These short prefixes are proxies for tempo
classes. No completed coda type is available at prediction time.

Compared with [#92](https://github.com/DenisSergeevitch/whales2human/blob/747c6fda05e9fd034a701fa10942273c5bd84e1b/theories/failed/context.md), this tests a learned change in transition
probability on top of the raw **ordered** gaps, with role alone as outcome.
[#1498](https://github.com/DenisSergeevitch/whales2human/pull/1498) tested
opening repetition. [#1749](https://github.com/DenisSergeevitch/whales2human/pull/1749)
tested position in a run. Reuse of Dominica recordings limits all comparisons.

## Forecast error

Each row gives mean Brier loss, first within date, then equally across dates.
Lower is better. The raw comparison includes the time since B last started,
recent activity, earlier roles, onset spacings and observed opening gaps.
Ridge fits and transition tables exclude the evaluated date and known repeat
wearer. Later fits use development only. Training rows have their own
inner exclusions. Source assignments are retrospective.

| Model | Development · 98 B starts / 188 | Later · 35 / 49 |
|---|---:|---:|
| Training prevalence | 0.250064 | 0.246231 |
| Raw | 0.234219 | 0.178028 |
| Raw + within-call score (primary baseline) | 0.231072 | 0.179819 |
| Raw + across-call score | 0.234963 | 0.186839 |
| Both scores with raw features | 0.232536 | 0.188275 |

The full model beat the primary baseline on 3/7 and 2/7 dates. Both
panels met the minimum case, date and class counts. The rule required
at least 2% improvement in each. Both primary gains were negative, which
fails the prediction. Replacing the within-call score by the across-call
score also increased error in both panels.

| Tag | A screened | Issued | B next / scored | Baseline | Full |
|---|---:|---:|---:|---:|---:|
| 106a | 55 | 6 | 4/6 | 0.307063 | 0.307572 |
| 114b | 22 | 6 | 4/6 | 0.186841 | 0.196779 |
| 119a | 36 | 7 | 2/7 | 0.136388 | 0.141033 |
| 061b | 863 | 130 | 55/108 | 0.258988 | 0.258891 |
| 078a | 112 | 24 | 10/20 | 0.253691 | 0.270995 |
| 085a | 228 | 39 | 16/29 | 0.163510 | 0.159944 |
| 090a | 191 | 19 | 7/12 | 0.311026 | 0.292537 |
| 091a | 63 | 20 | 16/17 | 0.160809 | 0.159457 |
| 097a | 29 | 8 | 4/8 | 0.264576 | 0.271439 |
| 100b | 118 | 14 | 7/11 | 0.242674 | 0.250303 |
| 103a | 87 | 6 | 1/3 | 0.185108 | 0.168037 |
| 115b | 38 | 4 | 3/3 | 0.028029 | 0.042156 |
| 133a | 21 | 2 | 0/1 | 0.243497 | 0.278033 |
| 134a | 25 | 7 | 4/6 | 0.134043 | 0.148502 |

The first seven rows are development. Dropping one scored date at a time
without refitting gave baseline minus full loss from −0.004789 to +0.001177
in development and −0.012710 to −0.004109 later. This measures date
sensitivity. On 133a a single case carries the full date weight.

061b contributed 108 of 188 development cases. Refitting without it cut
the across-call coefficient from +0.03618 to +0.00038 probability units
per bit before clipping. On 80 remaining development cases loss rose from
0.216706 to 0.226766. On 49 later cases it changed from 0.181622 to
0.181603. Even the positive change was only 0.011%.

## The two controls ask different questions

Hold the fitted full model fixed and change only the across-call score.
Reverse P and Q when that changes the score, or average every nonzero
circular shift in the same segment and A role when scores vary. The
delay check below uses the primary baseline. Cells show count and
comparator → full loss on identical rows.

| Challenge | Development | Later |
|---|---|---|
| Reverse prior tokens | 80 · 0.248956 → 0.251994 | 19 · 0.156978 → 0.151677 |
| Shift among calls | 145 · 0.247808 → 0.242137 | 28 · 0.170832 → 0.160735 |
| Delay above 300 ms | 166 · 0.236244 → 0.236812 | 44 · 0.176623 → 0.184491 |

**[Post hoc check](checks.md).**
On those same 145 and 28 shiftable cases, dropping the cue and using the
original fitted baseline gave 0.242887 and 0.150878. On the later subset
the real cue beat a shift but still lost to omitting the cue. On the other
43 and 21 cases, baseline → full was 0.206462 → 0.205269 and 0.210431 →
0.214960. Different subsets represent different dates. Do not combine
their scores by weighting the case counts.

Largest additional errors, counting the S19A header as row 1, occurred
when a non-wearer started next. On 078a rows 1304 → 1305 the estimated
B probability rose from 0.604 to 0.677. On 097a rows 2868 → 2869 it rose
from 0.863 to 0.903.

## Selection and limits

Counts follow the [screening order](../../experiments/prefix-transitions/forecast.py).
Each excluded A is counted once. Earlier starts must have both opening
gaps observable before A starts. Other views are used for credit checks only.

| Stage | Development | Later |
|---|---:|---:|
| Non-wearer starts | 1,507 | 381 |
| Fewer than three usable gaps / release cutoff | 55 / 34 | 12 / 0 |
| Competing onset / B active / collision / echo | 336 / 222 / 26 / 2 | 70 / 45 / 3 / 0 |
| Missing / ambiguous / old history / unavailable prior prefix | 79 / 2 / 69 / 85 | 46 / 1 / 10 / 16 |
| No unique recent B / disputed history | 365 / 1 | 116 / 1 |
| Issues before checking future marks | 231 | 61 |
| Missing or late / early / tie / disputed target | 31 / 11 / 1 / 0 | 9 / 2 / 0 / 1 |
| Scored cases / segments | 188 / 31 | 49 / 19 |

[Assayag, Gero, Paradise and Diamant (2026), S19A](https://github.com/DenisSergeevitch/whales2human/blob/747c6fda05e9fd034a701fa10942273c5bd84e1b/SOURCES.md#s19a-retagged-deployment)
retagged Dominica Sperm Whale Project observations. The two role labels
can pool callers. Timing is relative to one recorder. Annotation gaps,
surface coverage, attachment, clock accuracy, direct paths, echo and
hearing remain uncertain. A disputed-credit check uses entire B gap vectors
as retrospective quality control. The effect of motion or other shared
conditions is unmeasured. This test says nothing about whether an
unrecorded reply occurred. A stronger test would preassign two localized
callers, establish coverage and compare matched histories on fresh dates.

## Replay

Use Python 3.11+ and the [pinned S19A CSV](https://github.com/DenisSergeevitch/whales2human/blob/747c6fda05e9fd034a701fa10942273c5bd84e1b/SOURCES.md#s19a-retagged-deployment)
outside the checkout. The source ledger describes the unclear standalone
dataset terms. No manual annotation, downloaded code or other data required.

```sh
csv=/path/to/dswp-2014-2016-retagged-maor-2025.csv
work="$(mktemp -d)"
d=experiments/prefix-transitions
python3 -I -B "$d/test_forecast.py"
python3 -I -B "$d/forecast.py" "$csv" --out "$work"
python3 -I -B "$d/audit.py" "$csv" "$work"
```

Ten synthetic tests cover prefix visibility, ambiguous credits, withholding,
time limits and planted and sham signals. The initial balanced synthetic
fixture gave identical transition probabilities. We corrected the fixture
to give a 3:1 contrast before field scoring. No model or threshold changed.
Codex implemented the plan and an [independent calculation](../../experiments/prefix-transitions/audit.py)
using decimal timestamps, integer smoothed counts and coordinate descent.
It recovered 292 issues and all 237 targets. Maximum checked discrepancy
was below 5 × 10⁻¹² on the original run. Keep the two case CSVs and
summary in the private working directory.
