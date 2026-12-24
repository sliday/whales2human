# Does a longer final gap hand over the turn?

T02 · 23 December 2026 · @eugeneasib with OpenAI Codex · [Plan](../../experiments/gap-order/plan.md) · [Replay](../../experiments/gap-order/README.md)

**The planned two-part prediction failed.** Another local role started
first within two seconds in 44 of 150 longer-last calls and 45 of 150
matched calls with a longer penultimate gap. Giving calendar blocks equal
weight produced a positive estimate, driven by small days. When the gap
had to be the longest in the entire call, only five pairs qualified. That
stricter question remains unresolved.

## What changes relative to the earlier tests

[#1762](https://github.com/DenisSergeevitch/whales2human/pull/1762)
describes the position of a long gap. Prior studies of [another start](https://github.com/DenisSergeevitch/whales2human/pull/240),
[role order](https://github.com/DenisSergeevitch/whales2human/pull/689)
and [delay](https://github.com/DenisSergeevitch/whales2human/pull/1290)
use some of the very same recordings. We compare opposite orderings of
similar final gaps. We separately count the other role starting first,
starting at all, and the original role continuing. A longer pause by the
original role could by itself produce an apparent change of turn.

We used the [S19A reannotation](../../SOURCES.md#s19a-retagged-deployment)
by Assayag et al. of Dominica Sperm Whale Project recordings and checked
[S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al. on the
shared dates. These are familiar observations. One tag per date, no training
or untouched encounters. No claim about independent animals.

**Context added after scoring.** The [corrected #1762 analysis](https://github.com/DenisSergeevitch/whales2human/pull/1762#pullrequestreview-6471025621)
finds different directions in the two Caribbean clans. That is a comparison
of how often the last gap is longest. Here we condition on having two orders
to compare. Neither the pooled result nor a local role label can establish a
clan rule. Related [#537](https://github.com/DenisSergeevitch/whales2human/pull/537)
and [#545](https://github.com/DenisSergeevitch/whales2human/pull/545) studied
returns. [#2204](https://github.com/DenisSergeevitch/whales2human/pull/2204)
asked about the next click. Our sample includes windows without a return
and compares the order of two similarly sized gaps, with no change to the
[existing pause decision](../current/shared-rhythm.md#when-to-revisit-a-timing-question).
The local plan was uploaded after the results were known.

## Where the records went

Of 3,933 S19A rows, 892 belonged to alternate views. In order, 65 more
failed click-count or data checks, 58 the attachment margin, 330 the
window screen, 1,337 intersected another call and 91 had a difference
below 2 ms. There were 510 L (longer last) and 650 P (longer penultimate)
anchors. The fixed matching rule kept 150 pairs in 47 excerpts on 12 of
14 dates. No pair survived on either May 2016 date. The two calls in
each pair have the same local role, excerpt and click count, with limits
on elapsed time, duration and the two sorted gap sizes. Earlier rhythm
and activity contribute to the matching distance. Calls were observed,
not experimentally rearranged.

Within two seconds of the labelled end, here is the first marked start.

| Outcome | L | P |
| --- | ---: | ---: |
| Other role B first | 44 | 45 |
| Same role A first | 4 | 6 |
| No start marked | 102 | 99 |
| Total | 150 | 150 |

B appeared at any point in 44 and 46 windows, A in 6 and 8. B was
unmarked on both sides of 82 pairs. A missing mark receives the two-second
cap. This measure combines whether and when a mark occurs. It cannot
estimate the mean latency of audible replies. With equal weight per pair,
B's capped mean was 1.677 vs 1.626 s, about 51 ms longer for L.

## Planned comparison

We averaged within days, then within groups of dates at most three days
apart, then equally over ten represented blocks. Both primary estimates
exceeded the planned size thresholds. Neither cleared the uncertainty rule.

| Endpoint | Estimate | Leave one block out | One-sided sign flips |
| --- | ---: | ---: | ---: |
| B first, L minus P | +13.38 pp | +3.75 to +17.64 pp | 224/1,024 = .219 |
| B capped wait, P minus L | +287 ms | +139 to +340 ms | 72/1,024 = .070 |

Both fractions had to be at most .05. These are symmetry references,
with no guarantee of independent blocks. The A-first contrast was
+2.71 pp and A's wait contrast +3 ms. No-start windows fell 16.09 pp
with equal block weights. The two B endpoints are related.

| Date | Tag | Pairs | B first L / P | B wait P minus L (ms) |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 1 | 0 / 0 | 0 |
| 2014-04-24 | 114b | 4 | 2 / 3 | −5 |
| 2014-04-29 | 119b | 10 | 0 / 0 | 0 |
| 2015-03-02 | 061b | 79 | 26 / 30 | −184 |
| 2015-03-19 | 078a | 12 | 4 / 4 | +49 |
| 2015-03-26 | 085a | 17 | 4 / 4 | +30 |
| 2015-03-31 | 090b | 13 | 2 / 1 | +10 |
| 2015-04-01 | 091b | 4 | 1 / 1 | +58 |
| 2015-04-07 | 097a | 1 | 1 / 0 | +1,669 |
| 2015-04-10 | 100b | 5 | 2 / 1 | +182 |
| 2016-04-12 | 103a | 3 | 1 / 1 | +403 |
| 2016-04-24 | 115b | 1 | 1 / 0 | +1,623 |

## The stricter claim and sensitivity

Only five matched pairs on three dates had the global maximum in the
required position on both sides. B came first on 2 L and 3 P. This falls
short of 40 pairs across six blocks. The relative-order test cannot settle
that stricter claim.

| Planned check | Pairs | Blocks | B first (pp) | Capped wait (ms) |
| --- | ---: | ---: | ---: | ---: |
| Strict maximum | 5 | 3 | −16.67 | +250 |
| Nonoverlapping outcome windows | 142 | 10 | +12.68 | +287 |
| Longer gap at least 20% above shorter | 5 | 3 | +77.78 | +596 |
| Match earlier gaps more closely | 142 | 10 | +12.96 | +286 |
| Equal prior counts | 131 | 10 | +12.96 | +275 |
| Look backwards from onset | 150 | 10 | −2.18 | −9 |
| S19A, 13 shared dates available | 147 | 9 | +14.86 | +275 |
| S01, same dates available | 153 | 9 | +14.64 | +275 |

**Checks chosen after scoring.** The 79 pairs on 2 March 2015 give
one block. The one pair on 24 April 2016 also gives one. That day
and 7 April 2015 contributed +15 pp and +246 ms together. On each,
B appeared after L and the P window had no start. Dropping all three
single-pair dates leaves 147 pairs across eight blocks, −0.78 pp and
+64 ms. This diagnoses the leverage and does not replace the primary test.
There were 139 five-click pairs and 11 four-click pairs. In 82 pairs the
excerpt had more than two roles. With just two observed roles (55 pairs)
the block estimates were +12.79 pp and +317 ms, versus +1.82 pp and
+121 ms pooled. Among 300 anchors the largest mismatch between duration
and summed rounded gaps was 2 microseconds. The primary implementation
initially compared sign-flip sums to 1e-12 tolerance. Applying that tolerance
to means as planned left every output unchanged.

**A check prompted by [#2317](https://github.com/DenisSergeevitch/whales2human/pull/2317).**
After scoring, we kept the sets of marked starts within the next two seconds
fixed and sorted each by completion instead. Completions could occur later
than the two-second cutoff. Of 48 L and 51 P windows with a start, 8 and
10 contained several. There were no ties for earliest start or completion.
The first local label changed twice on L and never on P. Both changes
exchanged one other role for another. None of the 99 changed A versus
any B. This checks ordering of follow-up marks only. We already excluded
anchors intersecting other calls. Thirteen of the 150 pairs came from
excerpts with just one observed role and could never contribute a B mark.

**Limits.** Windows are inside annotated exchanges. The last click is
recognized retrospectively. Local role labels, overlapping recording views,
echoes, masking, shared activity and movement can all complicate the
interpretation. We have no independent source locations, arrival bounds
or complete coverage. A gap without a mark cannot demonstrate silence.
Nothing here establishes turn allocation or meaning.

A decisive follow-up needs known callers and listeners, timed arrivals,
continuous recording, prior movement and more encounters containing both
orders of the largest gap. Count that support before looking at responses.
