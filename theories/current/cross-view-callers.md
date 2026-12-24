# T-1940 · Do the two views of one coda name the same caller?

@aklto with Claude Code · 2026-12-22, revised 2026-12-23 after independent review and the maintainer's review · [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) · reused recordings

**The frozen gates were met, but they could not settle the question. The progress bar does not move.**
*(Replaced: "The frozen gates passed, but on one date.")*
A coda logged on two tags of one day is one call by one whale. We used
those codas to check caller rules. A pulse-interval rule chosen on
31 March 2015 never gave a held-out coda to both wearers (0 of 57
decided). Where two of its calls in one excerpt could be timed against
each other, relative arrival order agreed with it in 73 of 77
comparisons. That meets every frozen gate. Agreement means that the call
it gave to A's wearer reached tag A earlier, relative to tag B, than the
call it gave to B's wearer did. With the clock zero unknown, the test
cannot show which tag heard either call first. Both calls could have
reached the same tag first. **Post hoc, after an
independent review, the first gate turns out to test nothing.** The two
views of one coda carry almost the same pulse interval. A rule that
always names the wrong whale (the two signatures swapped) also gives
0 of 57. Only its arrival score changes, to 4 of 77. So only the arrival
gate carries information. It rests on 38 codas in two bouts on
**1 April 2015**, a spent date. There the timing gaps are under 1 ms in
three of the four excerpts; the fourth, with 33 of the 77 comparisons,
has +4.3 ms. Only 1 of the 73 concordant comparisons
clears the motion allowance of [#81](two-tag-order.md). *(Replaced
2026-12-23: "There the timing gaps are under 1 ms". The fourth excerpt
has +4.3 ms.)* Even a clean pass could not have ruled out the
plan's rival, because the signatures come from `Focal` credits on the
same dates. On the development date the rule contradicted itself on 8 of
79 codas, and arrival order there was no better than chance. The authors'
`Focal` credits gave the call to **both** wearers on 51 of 213 decided
matched codas, and on 37 of 61 on 29 April 2014. Where only one tag
credits its wearer, relative arrival order agreed with the credits in
149 of 153 held-out comparisons. These comparisons reuse 62 codas, and
only 1 of the 149 clears the motion allowance of #81.
*(Replaced 2026-12-23, after the maintainer's review: "the whale it
named was the one whose tag heard the call first in 73 of 77
comparisons" and "that tag heard the call first in 149 of 153 held-out
comparisons". The test compares the offsets of two calls in one excerpt,
so it gives relative order only.)*

[Plan](../../experiments/hear-who-cross-view-plan.md) (first commit; git shows order only) ·
[Matcher](../../experiments/hear_who_match.py) ·
[Scorer](../../experiments/hear_who_score.py) ·
[Post hoc checks](../../experiments/hear_who_posthoc.py) ·
[Review checks](../../experiments/hear_who_review.py) ([output](../../experiments/hear-who-review-output.txt)) ·
[Independent recount](../../experiments/hear_who_check.py) ·
[R1 arrival check](../../experiments/hear_who_r1_arrival.py) ([output](../../experiments/hear-who-r1-arrival-output.txt)) ·
[Clock table](../../experiments/hear-who-clocks.tsv) ·
[Replay](../../experiments/README.md#cross-view-callers)

## Why this test

Every later stage needs to know who made each call. On tag pairs the
caller rule in use is the `Focal` credit of
[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero,
Paradise and Diamant; Dominica Sperm Whale Project recordings). Earlier
work scored pulse-interval votes **against** those credits
([T-650](../failed/credit-check.md)), split a fitted clock by credit
([T-877](depth-credit.md)) or set S01 roles against arrival differences
([T-395](role-arrival.md)). Here the credit is one rule under test. The
ground truth is the match itself. The two views are one call, so a rule
must name one whale in both. Arrival order adds a physical check that
needs no clock zero. Within one excerpt, a call by A's wearer should give
a smaller `tA − tB` than a call by B's wearer a few seconds later. This
is a relative order only. It cannot say which tag heard either call
first.

**Related work.** The closest earlier cross-view test of pulse intervals
is [#1825](https://github.com/DenisSergeevitch/whales2human/pull/1825)
(merged, "voice recorder" page): switching only the S19A recorder of a
coda changed 23 of 174 pulse-interval caller choices.
[#747](pair-voice.md) found that pulse intervals 0.188 ms apart separate
the two credited wearers coda by coda on 1 April 2015, but only by bout
on 31 March. That is the same pattern as here: 091a/b works, 090a/b does
not. [#748](caller-audio.md) found `Focal` labels almost perfectly
predicted by click level on four other tags (AUC 0.94–0.99), so
agreement with them cannot separate a wearer from a loud companion.
[#297](pair-range.md) found that codas credited to the two wearers reach
the two tags with nearly the same delay (two-way path difference
0.4–2.7 m). [#14](paired-descent.md) found the expected arrival sign for
nearby opposite-wearer credits in 10 of 11, 3 of 3 and 3 of 3
comparisons on three dates. [#81](two-tag-order.md) set the motion
allowance (2 ms plus 6 ms per second between calls) that T-395 applied
to 1 April 2015. The open
[#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182) times
two-tag dates both ways (inconclusive, 3 close pairs).
[#1858](https://github.com/DenisSergeevitch/whales2human/pull/1858) and
[T-1435](adeon-click-attribution.md) score single-hydrophone attribution
against independent 3D direction-of-arrival tracks, a ground truth this
design lacks. Also related: the open
[#66](https://github.com/DenisSergeevitch/whales2human/pull/66) (45
double credits unresolved by reannotation) and the merged #1418
(physical wearer-vs-other features, retired), #1538 (open-set caller
verification), #1512 (overlap coverage on two tags) and #1514 (seconds of
disagreement between two tags on one Norway whale). *(Replaced: "Related
open work: #1418 …, #66 …, #1538 …, #1512 … and #1514 …". All but #66
were merged by the time of review.)*

## Matching and clocks (label-free)

Rows on two tags of one date match when click counts agree (≥3) and every
inter-click interval agrees within 2 ms. Offsets within 5 s of the
pair's mode are kept and made one-to-one. Hebrew month names in `Date`
are normalised first. The matcher reads no label or pulse interval.

| Pair | Date | Matched | Offset median (s) | Range (s) | Drift (ppm) |
| --- | --- | ---: | ---: | --- | ---: |
| 090a/b | 31 Mar 2015 | 176 | 1449.7150 | 1449.6454–1449.8057 | −5.65 (resid SD 1.49 ms) |
| 119a/b | 29 Apr 2014 | 75 | 1870.1607 | 1870.1469–1870.1732 | +4.76 (5.50 ms) |
| 091a/b | 1 Apr 2015 | 60 | 2000.2020 | 2000.1958–2000.2448 | −6.15 (1.58 ms) |
| 078a/c | 19 Mar 2015 | 9 | 2466.8383 | 2466.8277–2466.8862 | −463 (one bout, not a drift) |
| 078b/c | 19 Mar 2015 | 4 | 1242.6144 | 1242.6128–1242.6157 | one bout |
| 133a/b | 12 May 2016 | 9 | 109.2380 | 109.2366–109.3769 | −10.3 (2 excerpts) |
| 100a/b | 10 Apr 2015 | 1 | 10047.3368 | — | — |

The offset is `TsTo` on the first tag minus `TsTo` of the same coda on
the second tag. So on 090a/b it is +1449.7 s: 090a's clock reads about
1449.7 s more than 090b's. Pages that quote −1449.7 s for 090a/b use the
other order, second tag minus first. The plan's "−1449.806 s to
−1449.645 s" carries that other sign; its magnitudes are the ones in this
table. *(Replaced: "Earlier pages quote −1449.7 s for 090a→090b. The two
conventions are the same.")* The
[clock table](../../experiments/hear-who-clocks.tsv) gives every excerpt
pair (n, first time, median, range, SD) and each pair's OLS drift and
residual SD. Of the 39 excerpt pairs with at least two matches, 29 span
2 ms or less and 10 span more, up to 10.2 ms (one 119a/b excerpt).
*(Replaced: "Within one excerpt the offsets span about 0.1–2 ms.")* Over
the 7.95 h between the first and last matched coda on 090a/b the offset
drifts by 160 ms, at −5.65 ppm (about 0.49 s per 24 h). A single constant
offset per pair is therefore wrong by up to ±80 ms on that pair.
*(Replaced: "Across a day they drift by up to 160 ms (090a/b).")*

## Results

| Rule | Set | Decided | Contradictions | Rate (Wilson 95 %) | Excerpt bootstrap 95 % | Arrival concordant / discordant |
| --- | --- | ---: | ---: | --- | --- | --- |
| R1 `Focal` | dev 090a/b | 86 | 8 | .093 (.048–.173) | 0–.253 | 4 / 3 |
| R1 `Focal` | held-out | 127 | 43 | .339 (.262–.425) | .105–.638 | 149 / 4 |
| R1 · 119a/b | held-out | 61 | 37 | .607 (.481–.719) | .189–.976 | 28 / 1 |
| R1 · 091a/b | held-out | 58 | 6 | .103 (.048–.208) | 0–.383 | 121 / 3 |
| R2 IPI, δ = 0.025 ms | dev 090a/b | 79 | 8 | .101 (.052–.187) | .046–.164 | 15 / 8 |
| **R2 IPI, δ = 0.025 ms** | **held-out** | **57** | **0** | **0 (0–.063)** | 0–0 | **73 / 4** |
| R2-own | held-out | 51 | 0 | 0 (0–.070) | 0–0 | — |

R1 is a recount. Earlier PRs had published the double-credit counts
before the plan. Git shows only the order of the plan, scorer and results
commits. All three were made within 6 minutes, and the scorer commit's
message already reports PASS, so the history cannot show that the plan
existed before the scoring was run. It shows that the plan and the scorer
did not change afterwards. δ was chosen on 090a/b. No grid value reached 5 % there
(best .101 at 0.025 ms), so the plan's fallback took the smallest δ.
**Frozen verdict: PASS** (57 decided on 2 dates, 0 contradictions, Wilson
upper .063, arrival .948 over 4 excerpts). The
[recount](../../experiments/hear_who_check.py), written separately with
the standard library only, gives the same matches, counts and verdict.
After review it also recomputes the δ grid and the fallback on 090a/b
instead of taking δ = 0.025 ms as given, and it chooses the same δ.

The plan promised a bootstrap over excerpt pairs. The scorer prints it,
but the first version of this page left it out. For R1 it is much wider
than the Wilson interval (held-out .105–.638 against .262–.425; 119a/b
.189–.976 against .481–.719), because double credits cluster in a few
excerpts. With no contradiction to resample, the R2 bootstrap is 0–0.

## The contradiction gate cannot tell a right rule from a reversed one (post hoc, after independent review)

These checks came after an independent review of the frozen result
([script](../../experiments/hear_who_review.py),
[output](../../experiments/hear-who-review-output.txt)). They are not
gates.

- **Swap test.** Give each pair's wearers each other's signature, so
  that R2 names the other whale every time it names anyone. On the
  held-out pairs it still decides 57 codas on 2 dates with
  0 contradictions (Wilson upper .063). Every swapped call is the mirror
  of the frozen one, on all 148 held-out codas, because the rule treats
  the two signatures alike. Only arrival changes, to 4 concordant and
  73 discordant (.052), which the frozen criteria score as a fail. So the
  contradiction gate is blind to which whale is named. Only the arrival
  gate can tell.
- **Why the first gate cannot fail here.** On 091a/b the two views'
  pulse intervals differ by a median of 0.029 ms. A contradiction needs
  the two views at least the signature gap minus 2δ apart, 0.14 ms for
  that pair's 0.19 ms gap. Only 6 of its 60 codas are that far apart.
  Over 2,000 random signature pairs (each drawn from 2.7–3.5 ms, at least
  0.19 ms apart) the rule made 4 contradictions in 21,021 decisions on
  091a/b. Any signatures that far apart are self-consistent there by
  construction. The reviewer's own draws gave 9 in 21,632.
- **The arrival gate is two bouts on one date.** Its 77 comparisons use
  38 codas in 4 excerpts, all on 091a/b on 1 April 2015. The excerpts
  form two bouts, at about 7,865–8,000 s and 15,107–15,189 s on 091a.
  Three excerpts separate the two wearers' calls by +0.35 to +0.55 ms, a
  two-way path difference of 0.5–0.8 m. The plan's bound of about 0.2 ms
  covers clock drift only. Whale or tag motion of well under a metre
  within 30 s would cover these gaps.
- **Only one comparison clears the motion allowance.** Under the
  allowance of #81 (2 ms plus 6 ms per second between the two calls),
  which T-395 applied to this date, 1 of the 73 concordant comparisons
  stands on its own. It is rows 2684/2754 against 2685/2755, 0.06 s
  apart, 4.3 ms against an allowance of 2.39 ms. This is the pair #81
  already reported. No discordant comparison clears it either.
- **Steady drift does not explain the order.** Removing a straight line
  in time from each excerpt's offsets (fitted on all its matched codas,
  without labels) leaves 71 concordant to 6 discordant. Pairs at most
  5 s apart give 22 to 2. This is T-395's 1 April pattern again. In one
  date's interleaved calls the order goes with the labels as a whole, so
  motion would have to mimic the labels. But no single comparison beyond
  the one above is decisive.
- **The rival was out of reach.** The signatures are fitted from
  `Focal` codas on the test dates themselves. #748 found `Focal` almost
  perfectly predicted by loudness on four other tags. At most, relative
  arrival order puts one call's source nearer tag A, relative to tag B,
  than another call's source. It cannot tell a wearer from a loud
  companion beside the wearer. *(Replaced 2026-12-23: "Arrival order puts
  a source nearer one tag. It cannot tell that tag's wearer from a loud
  companion beside it.")* So even a clean pass would not have ruled out the
  plan's rival, that credits follow loudness rather than the source.
  This design could not move "settled".

## Why the bar stays at 3 of 4 (post hoc checks)

- **The contradiction gate is not diagnostic** (section above). A rule
  that always names the wrong whale meets it too.
- **One date carries it.** 091a/b gives 50 of the 57 decided codas and
  all 77 timed comparisons. The second date, 078a/c, adds 7 codas and no
  timed comparison. Without 1 April 2015, R2 decides 7 codas on 1 date,
  below the gate. This 1 April date is listed as
  [spent](../../experiments/README.md#which-recordings-count), and other
  pages flag its early timing. [T-395](role-arrival.md) found the same
  pattern with S01 `Whale` roles. Roles tracked arrival difference
  (p = .0002), but without 1 April 2015, p = .287. Our arrival check
  shows nothing new beyond that date.
- **The hardest pair cannot be scored.** 119b has only one unmatched
  `Focal` coda with a pulse interval, so it has no signature. R2 decides
  nothing on 119a/b. That is the pair where `Focal` credits both wearers
  on 37 of 61 codas.
- **The rule depends on the signature gap.** The gaps between wearer
  signatures are 0.19 ms on 091a/b, 0.36 ms on 078a/c and 0.11 ms on
  090a/b. The rule works where the gap is wide and fails on the
  development pair, where it is narrow. With wider δ on the held-out
  pairs, contradictions rise to 1, 2 and 5 at 0.05, 0.075 and
  0.10 ms, out of 68 or 69 decided.
- **Arrival evidence is real but small.** Shuffling R2's calls among
  decided codas within each excerpt gives a one-sided p of .0005 on the
  held-out pairs (2,000 shuffles) and .21 on 090a/b. In three of the four
  091 excerpts the median offset gap is only +0.35 to +0.55 ms. Clock
  drift inside a 30 s window is at most about 0.2 ms, but that bound does
  not cover whale or tag motion. The calls interleave in time. *(Replaced:
  "Drift inside a 30 s window is at most about 0.2 ms, and the calls
  interleave in time.")* The fourth excerpt has +4.3 ms. On 090a/b the
  gaps are −1.15 to +0.15 ms. Either the wearers were too close to
  separate, or the calls are wrong. Nothing here can tell which.
- **Not independent of the credits.** Signatures come from each tag's
  unmatched `Focal` codas. R2 agrees with single `Focal` credits on 48 of
  49 held-out codas. The two views' pulse intervals differ by a median of
  only 0.033 ms, which may mean shared processing. It resolves 5 of the
  43 held-out double credits, all to 091b's wearer.

## What this shows and what it cannot

- On tag pairs, a `Focal` credit on one tag only is consistent with
  relative arrival order on the excerpts that can test it (149 / 153).
  These 153 comparisons reuse 62 codas (46 on 091a/b, 16 on 119a/b), and
  only 1 of the 149 clears the motion allowance of #81, the same pair as
  for R2 ([output](../../experiments/hear-who-r1-arrival-output.txt)).
  *(Replaced 2026-12-23: "consistent with arrival order on the excerpts
  that can test it (149 / 153)".)* A credit on
  both tags is always wrong for one of them. Such double credits make up
  9 % of decided matched codas on 090a/b, 10 % on 091a/b and 61 % on
  119a/b. Over all 334 shared codas that is 51, or 15 % (24 % of the 213
  credited on the scored pairs). Any listener design that takes `Focal`
  as the caller should drop matched codas credited on both tags, or
  resolve them with an independent cue.
- A narrow pulse-interval rule (δ = 0.025 ms) is self-consistent on the
  pairs whose wearer signatures differ by at least 0.19 ms. The same rule
  with the signatures swapped is just as self-consistent, so this says
  nothing about which whale is named. Its arrival support rests on two
  bouts on one date. *(Replaced: "… differ by at least 0.19 ms. This
  rests on one date.")*
- Nothing here checks untagged callers. "Nobody" answers are not tested.
- All dates are reused, so this is not biological replication.

## Next decisive test

Score the frozen rule unchanged (δ = 0.025 ms, signatures from unmatched
`Focal` codas) on a tag pair from a date not in S19A that has
synchronized clocks and at least 30 shared codas, with wearer signatures
at least 0.15 ms apart. Drop the contradiction gate, which cannot fail
for well-separated signatures. Score arrival order only on comparisons
that clear the motion allowance of #81, and set it against the same
count for the swapped rule. To reach "settled", the signatures or the
check must not come from loudness-driven labels, for example caller
positions from independent localisation as in T-1435. Pass needs this on
at least two such dates. *(Replaced: "Pass needs the same gates on at
least two such dates.")*
