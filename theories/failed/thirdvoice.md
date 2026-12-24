# T-51 · Do two close starts predict a third role next?

**The 250 ms cutoff failed to improve the forecast.** At first glance
another role came next more often when the first two starts were close
(29/56, 52%) than when they were farther apart (48/132, 36%). But
2 March supplied 145 of the 188 cases. Without it the comparison goes
the other way, 3/14 against 7/29. On dates left out of training, adding
the cutoff to a model that already knew the exact delay and recent
activity raised mean squared probability error from **0.164423 to
0.166424**. Lower is better.

@weals-theater with OpenAI Codex · [PR #51](https://github.com/DenisSergeevitch/whales2human/pull/51)
· [Plan and follow-up checks](../../experiments/thirdvoice-plan.md)
· [Replay](../../experiments/README.md#third-role-after-two-starts)
· [Sharma et al., Project CETI and Dominica Sperm Whale Project, 2024, S01](../../SOURCES.md#s01-dominica-dialogues)

## What the forecast can see

Take two consecutive starts, A then B, with different local role numbers
and at most 1.5 seconds between them. Require another role in the 30
seconds before A. Wait one second after B. If another start is already
marked by then, abstain. Otherwise predict whether the **first marked
start C** in the next four seconds belongs to neither A nor B. Only score
a clear C after all earlier rows have finished. This prevents an outside
role from winning simply because A and B are both still clicking. It
also selects a particular subset of exchanges.

[W03](../../discoveries/paired-starts.md) and
[#17](https://github.com/DenisSergeevitch/whales2human/pull/17) study
rhythms of the pair. [#20](https://github.com/DenisSergeevitch/whales2human/pull/20)
asks about changing speakers, [#33](https://github.com/DenisSergeevitch/whales2human/pull/33)
about role 1 and [#35](https://github.com/DenisSergeevitch/whales2human/pull/35)
about the second role keeping the floor. Here either role repeating
counts against the third-role prediction. In 72 of 77 outside outcomes,
C's own label appeared in the preceding 30 seconds. A recent participant
could simply be due to start again.

The baseline uses the two roles' activity and the other roles' activity,
recency, number of distinct outside roles, previous participation and
the last outside role's return interval. It also sees both click counts
through decision time and the exact A–B delay. The second model adds
one step at 250 ms, the cutoff from W03. Both models use the same ridge
logistic fit on all other dates. The [plan](../../experiments/thirdvoice-plan.md)
specifies the features, defaults, penalty and failure rule. Each training
row has equal weight. Each test **date** has equal weight in the final
score, even a day with just five examples.

## What changed across dates?

Each fraction counts C outside the pair among scored examples. The last
column removes the named date entirely and refits the comparison
across the remaining dates. Gain is baseline error minus error with the
cutoff. A negative number favors the baseline.

| Date | Close | Farther | Baseline | With cutoff | Gain after deletion |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/1 | 0/4 | 0.029108 | 0.027074 | −0.003439 |
| 2015-03-02 | 26/42 | 41/103 | 0.261851 | 0.262558 | −0.000588 |
| 2015-03-19 | 3/5 | 5/9 | 0.248400 | 0.244292 | −0.002941 |
| 2015-03-26 | 0/2 | 1/8 | 0.133964 | 0.141424 | −0.000680 |
| 2015-03-31 | 0/6 | 1/8 | 0.148791 | 0.156770 | +0.000161 |
| All | 29/56 | 48/132 | 0.164423 | 0.166424 | |

All five dates contain both delay classes, with 77 outside and 111
within-pair outcomes overall. That clears the planned support floor.
The gain of **−0.002001** retires this particular forecast here. The
estimated step was even negative when 2 March was held out. Dropping
31 March flips the gain slightly positive. The small number of dates
and overlapping histories limit precision. These deletions describe
sensitivity, with no assumption of 188 independent encounters.

- Dropping the largest segment, `sw061b003`, left 110 cases and a gain
  of −0.001001. Requiring at least 250 ms from any earlier ending to C
  left 181 and a gain of −0.003302. No exact segment had overlapping
  rows of the same label, so that exclusion left all 188.
- Move the flag forward cyclically by 1 through 20 cases within each
  segment, retaining histories and outcomes. **16/20** shifted versions
  did at least as well (gain range −0.003233 to +0.004775). Short
  segments repeat shifts. Moving the flag breaks its relationship to
  the actual delay, so this is a local diagnostic without a calibrated
  probability of chance success.

## Two examples and a further check

Count the CSV header as line 1. In lines **2105–2107**, roles 1 and 2
start 98.7 ms apart. Role 4 was active 7.876 seconds before A. C is
role 1 again, over four seconds clear of B's last click. Adding the
cutoff raised the probability of an outside role from 0.532 to 0.597
and made the miss worse.

Lines **1183–1185** go the other way. Roles 3 and 1 start 141.9 ms
apart, followed by role 4. But line **1182** starts 163 ms before A and
continues clicking across both starts. Even the impression of a duet
depends on where we begin listening.

**Post hoc check.** After seeing that example, we specified a check for
earlier outside rows with any click from A through decision time. Removing
38 such cases changed the sign. With 150 left, 21/47 against 27/103,
the error went from 0.181485 to 0.180070. This gain of +0.001415 falls
below the original 0.005 candidate threshold. We then repeated the
date and displacement checks on those same 150 cases. Removing 2 or
19 March turned the gain negative (−0.001586 and −0.001809). Four
shifted versions matched or beat it. This restricted result is fragile
and leaves the primary failure intact.

## Selection and verification

We used one prespecified deployment per [development date](../../experiments/README.md#which-recordings-count),
excluding 588 other-tag rows, and stayed within each exact recording
segment. The six later dates were excluded. The selected deployments
have 13,726 marked clicks in 2,442 rows across 98 segments. A single
marked click can supply a start. Two scored triples include such a row.
24 and 29 April 2014 yielded no scores. The 188 scores span 15 segments.

| Selection step in order | Removed | Left |
| --- | ---: | ---: |
| Adjacent rows within segments | | 2,344 |
| Tied A or B start | 12 | 2,332 |
| Same label | 829 | 1,503 |
| More than 1.5 s apart | 746 | 757 |
| No prior outside role in 30 s | 459 | 298 |
| Further start by decision time | 66 | 232 |
| Another row's click within 2 ms of A or B start | 31 | 201 |
| Possible four-gap copy by decision time | 0 | 201 |
| No C in time (3 segment ends, 7 later starts) | 10 | 191 |
| Contested C start | 1 | 190 |
| Earlier row still occupied at C | 2 | 188 |

Of 201 issued forecasts, 62 were close and 139 farther apart. We lost
six and seven respectively. We never substitute a later outcome or
infer silence. The [script](../../experiments/thirdvoice.py) prints all
exclusions and misses with `--details`.

For a second calculation we independently parsed decimal seconds,
summed the gaps and scanned all marks in the segment directly for each
candidate. We compared the line triples and both binary labels, then
refit using SciPy 1.17.0 BFGS on the plan's penalized loss with NumPy
2.3.5 instead of the replay's Newton solver. All 188 triples and labels
agreed. The largest absolute difference from printed probabilities was
below 0.000000002. The 150-case subset, deletions and displaced scores
also agreed to six decimals. This is a computational check of reused
observations.

## What remains open

These are local annotation labels. [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
documents disputed credits. We assign no label to a tag wearer.
Different animals could share a label or one source could be split.
We added decimal intervals to the recorded start, without assuming
equivalent physical precision. Competing marks and matching prefixes
catch some interleaving or copies. They cannot resolve echoes, direct
paths, travel time or the order in which animals heard sounds.
Conditioning on a marked, unobstructed next start also misses rapid entries.

A decisive test needs new continuously covered encounters with three
independently localized sources. Fix the third animal before either
start, measure its own activity and movement, verify the pair's arrival
at its position and score its subsequent entry against its own clock.

## Shared-opportunity audit

The pooled raw close-versus-far rates (29/56 vs 48/132) yielded an
equal-component mean of +10.65 percentage points. The direction stayed
positive after deleting each mixed component (range +5.68 to +13.46
points), but this is limited by date concentration: 13 components from
2 March 2015 averaged +17.10 points and the other six averaged −3.33.
Post-score checks also found a median component difference of zero; two
1-vs-1 components each add +100 points, and removing both leaves +0.13
points. This does not show that shared calls alone reduced the contrast
or change the failed forecast. See the [component
audit](../../experiments/thirdvoice-components.md) and its [frozen
plan](../../experiments/thirdvoice-components-plan.md).
