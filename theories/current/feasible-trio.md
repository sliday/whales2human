# T02 · Does trio order survive a change of pace?

**Four of 16 repeats were forced by the tempo condition.** In two
other windows repeating the order was impossible. Where both outcomes
were possible, the previous order returned 12 times in 16. All 22
common changes come from one date. The result is exploratory and
inconclusive for coordination.

## The six starts in #315

In [the earlier example](tempo-loop.md), S01 lines 572–577 show
roles 3, 1, 2 followed by 3, 1, 2 again. Set line 572 to zero.
For each role to accelerate, it must return before its last interval
expires. These deadlines are 4.4994, 5.7211 and 6.2339 seconds.
The three observed returns are at 2.7903, 5.5553 and 6.2234 seconds.
Only role 2 can take the last time while still accelerating. Of
the remaining roles, only 1 can take the middle time. The order
therefore follows from the timestamps **once we require all three
to accelerate**. The last margin is only 10.5 ms. This conditions
on information unavailable before the returns.

## Compare all six assignments

At the third distinct consecutive start, predict the same order
ABC for the next three marks. The clock alternative ranks each
role's last start plus its previous interval. For the same trio
returning once each, enumerate assignments to those fixed return
times that preserve the observed class. Compare hits with a uniform
draw among those orders. This descriptive comparison does not imply
all orders have equal biological probability.

| Change | Windows | ABC hits | Clock hits | Expected ABC hits |
| --- | ---: | ---: | ---: | ---: |
| All faster | 13 | 9 | 5 | 4.92 |
| All slower | 9 | 7 | 6 | 4.00 |
| Mixed or unchanged | 50 | 30 | 19 | 8.95 |

The primary common-change result is 16/22 versus 8.92 expected
(+32.20 percentage points). The 16 genuine choices contribute 12
hits vs 4.92 expected. Lines 484–489 repeat with all six orders
feasible. Lines 346–351 swap the first two roles despite the same
freedom. Repetition is also frequent with mixed changes. These
counts cannot isolate a special response to changing pace.

Greedy nonoverlapping six-row windows give 8/12 vs 3.42 expected.
The 20 ms adjacent-start screen retains all 22. It cannot protect
against uncertainty in the interval comparisons. No second date
remains for a date omission check. The [plan](../../experiments/feasible-trio-plan.md)
at f51f1b7 required 20 genuine choices across three dates.

After scoring, [the track assignment problem](role-free.md)
motivated a stricter comparison (b0f4d29). Disallow returns before
or at the end of the same role's first annotated series. All 22
observed assignments survive. Expected hits rise to 9.33.

| March 2 recording | Hits / cases | Stricter expectation |
| --- | ---: | ---: |
| sw061b002 | 1/1 | 0.50 |
| sw061b002_14375 | 2/6 | 1.50 |
| sw061b003 | 13/15 | 7.33 |

Dropping one recording at a time leaves +14.29 to +38.54 points.
These excerpts share a tag and day. Sliding windows also share
history. Neither calculation provides independent replication.

## Coverage and replay

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues),
collected and annotated by Gero and the Dominica Sperm Whale Project.
All available REC segments on each view below were previously used
in [#315](tempo-loop.md). No training or reserved dates. The
[related S19A analysis](three-role-order.md) shares field material
and is excluded along with alternate tags and all later dates.

| Development date | S01 tag | Common / mixed windows |
| --- | --- | ---: |
| 2014-04-16 | 106a | 0/0 |
| 2014-04-24 | 114b | 0/0 |
| 2014-04-29 | 119b | 0/0 |
| 2015-03-02 | 061b | 22/45 |
| 2015-03-19 | 078a | 0/5 |
| 2015-03-26 | 085a | 0/0 |
| 2015-03-31 | 090b | 0/0 |

Of 2,453 rows, 196 lacked two predecessors, 1,982 lacked a timely
distinct trio and 81 failed history or tie rules. Of 194 forecasts,
12 lacked usable follow-up and 110 had a different composition,
missing both predictions. Across all 182 scored forecasts ABC got
46 and the clock 30. Only 72 allowed the tempo comparison.

Run `python3 -I experiments/feasible_trio.py ../dialog.csv` with
the pinned S01 dialogue file outside the checkout. Cases list REC,
six CSV lines, class, observed and clock order (0,1,2 denote A,B,C),
number of feasible orders, ABC probability, disjoint and timing flags.
A separate integer-time reverse scan reproduced all 72 classes,
option counts and ABC probabilities. No manual scoring.

Only local TsTo marks on one receiver per day are compared. No
waveform peaks, propagation bounds, clock drift or independently
localized speakers were established. Missing marks can alter adjacency.
Test new localized trios against individual pacing and verified
coverage where several assignments remain possible.
