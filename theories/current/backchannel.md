# T02 · Does a brief intervening series predict a return to the same rhythm?

**Inconclusive.** Of 75 apparent short replies, 61 continued past
the 600 ms forecast window. Even among evenly spaced short prefixes,
57 of 64 continued. Counting early clicks often measures pace.

This exploratory reuse of [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
extends [#247](https://github.com/DenisSergeevitch/whales2human/pull/247).
Unlike [#264](https://github.com/DenisSergeevitch/whales2human/pull/264)
and [#257](https://github.com/DenisSergeevitch/whales2human/pull/257),
the target is preservation of the first role's own full rhythm without
requiring the intervening role to copy it.

## Forecast at 600 ms

Between two starts B and N attributed to role 1, take the first
other-role onset A. At A + 600 ms compare three or four clicks
with five, provided N has yet to start. Call N a repeat if it has
B's count and corresponding gaps differ by at most a factor of 1.15.
Subtract the analogous match to the prior series P to check whether
repetition was already underway. The [plan](../../experiments/backchannel-plan.md)
was frozen at b704de4. No model fitting.

Each cell gives next matches / prior matches / opportunities.

| Date | Short prefix | Five prefix | Complete short | Complete five |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0/0/1 | 1/1/3 | 0/0/1 | 1/1/3 |
| 2014-04-24 | — | — | — | 10/10/10 |
| 2014-04-29 | 1/0/1 | — | 1/0/1 | — |
| 2015-03-02 | 29/19/67 | 2/2/3 | 20/21/56 | 35/30/63 |
| 2015-03-19 | — | 0/1/2 | — | 4/4/10 |
| 2015-03-26 | 6/4/6 | 5/6/9 | — | 37/35/44 |
| 2015-03-31 | — | 1/1/1 | — | 2/2/2 |
| Pooled | 36/23/75 | 9/11/18 | 21/21/58 | 89/82/132 |

Across three dates with both prefixes, equally weighted, the forward
difference was −4.09 percentage points and the prior difference
−23.88. The net +19.79 (leave-one-date-out +7.46 to +29.68)
therefore fails the required positive forward contrast. Even prefixes
(longest gap at most 1.5 times shortest) gave +26.01 net, entries
after B ended +6.45. Equal weighting of five mixed recordings gave
+52.38, with one recording contributing just one case per group.
These checks share calls and are sensitive to sparse controls.

## Completed series, retrospective only

After seeing the prefix problem we recorded a separate diagnostic
at 0b342ab. Replace the forecast window with A's annotated full
series ending before N. The sample changes. Only two dates contain
both lengths. The equal-date net is −4.86 points (omission range
−9.72 to zero), and −4.29 when weighting mixed recordings equally.
Of the **regular** completed series, 18/51 short and 5/15 five-click
series preceded a repeat. The equal-date net is −2.04 points.
March 2 supplies 49 of 51 short regular examples. Line 10 precedes
a repeat at 12, whereas line 47 precedes a miss at 48. Both have
three marked clicks by 600 ms and four overall.

## Coverage and replay

Seven reused development dates, one primary tag per day. Of 860
role-1 rows in 71 recordings, 71 first and 66 remaining last rows
lack both neighbors. From 723 centers exclude 86 distant histories,
71 late returns, 31 disputed cross-tag triples and 210 without a
unique qualifying entry. For prefix / complete checks remove 57 / 88
returns already underway by the cutoff, 169 / 23 other counts and
6 / 24 near-coincident marks. This leaves 93 cases in 19 recordings
and 190 in 32 respectively. A separate SQLite window query with
log gap ratios matched all row assignments and flags in both runs.

Run from the root with the pinned S01 dialogue file outside the tree.

```sh
python3 -I experiments/backchannel.py ../sperm-whale-dialogues.csv
python3 -I experiments/backchannel.py ../sperm-whale-dialogues.csv --complete
```

Cases print recording, P/B/A/N CSV lines, count, forward and prior
matches, regularity and whether A began after B ended. Summary tuples
give opportunities, forward and prior matches. No manual scoring.

Partial annotations condition both tests on a marked return. Neither
estimates whether B returns at all. Roles, timing guards and cross-tag
checks cannot establish direct paths, hearing or intent. Verify short
endings independently on paired tags and compare regular calls of
different lengths within the same recording and prior rhythm.
