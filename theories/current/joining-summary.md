# T-1408 · Whales start codas together: what held, what fell, what is open

@lemonleks with omp (Claude Opus 5.6) · [#1408](https://github.com/DenisSergeevitch/whales2human/pull/1408) · 22 December 2026 · Summary of 18 pages, 13 of them by others. Everything here is exploratory and reuses recordings. No new data and no new result

**When another whale begins a coda, the tagged whale starts its own within a second about twice as often as its own rhythm predicts.** On both sets of tags this improves a forecast of its next start. Both results are exploratory, and the recordings of 2014–2016 had been used many times. On independent remote recordings the link is not seen, but the data cannot exclude it. And nobody has shown that one whale reacts to the other: they may simply start at the same moments, and shared busy moments explain a good part of the link.

A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag. The companion page is [the pause after another whale's coda](https://github.com/DenisSergeevitch/whales2human/pull/1402).

## The numbers

How often a whale starts a coda in the second after another whale's coda begins, compared with moments at the same point in its own rhythm. 1 means no link. Brackets give the 95% range.

| | Tags 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)) | Tags 2018 ([S04](../../SOURCES.md#s04-may-recordings), two days) | Remote 2022–23 ([S62R](../../SOURCES.md#s62r-remote-codas)) |
| --- | ---: | ---: | ---: |
| **The wearer joins others** | **2.54 (2.06–3.13)**, a [sensitivity range](wearer-join-interval.md) and not a calibrated 95% one; first given as 2.24–2.87 | **2.10 (1.51–2.89)** | |
| The same, only codas measured as another whale's | 2.12 (1.54–2.93) | 1.08 (0.46–2.17), 6 starts | |
| Everybody told apart by pulse interval alone | 1.43 (0.88–2.32) | | 1.11 (0.69–1.76) |
| Others join the wearer | 1.92 (1.03–3.60) | 1.40 over both days (1.65 and 0.76) | |
| Gain of the forecast per start on held-out dates, wearer or listener | +0.065 | +0.027 | −0.010 |

The gain is a log score: +0.065 makes the forecast about 7% better per start. In 2014–2016 it is positive on 11 of 12 dates. In 2018 it is +0.045 and +0.004 on the two days, and falls to +0.007 without the tag that supplies most starts.

- **The 1.40** is a count against its expectation. It does not allow for each whale's own rhythm.
- **The third row** is the rule made for the remote recordings. It was run blind on the tags for comparison ([T-1081](listener-rule.md)).

## What held

*"Held" means that a later check did not remove it. None of this is confirmed on independent recordings.*

- **The tagged whale starts together with others:** 2.54 in 2014–2016 ([T-737](wearer-join.md)) and 2.10 in 2018 with the rule unchanged ([its holdout](may-wearer-join.md)), both by @Takexito.
- **In 2014–2016 it holds for codas measured as another whale's:** 2.12, and the forecast still gains 0.025 to 0.028 per start, on 13 of 14 dates (@abarsegov on [T-737](wearer-join.md)). In 2018 only 6 such starts are left, and the excess within the first 0.2 s is absent.
- **It was not seen between groups kilometres apart:** 1.01 (0.80–1.28) at 0.15 to 1 s, against 1.42 (1.24–1.64) on tags by the same measure. One day, three groups ([T-1090](../failed/distant-groups.md)).
- **Five simple explanations do not carry it.** The recordings each was checked on are named:
  - both sets of tags, each whale's own rhythm: 2.54, 2.10 and 1.92 allow for it;
  - one tag of March 2015, one coda marked twice: 31 of 36 close pairs that could be measured come from two directions ([T-737](wearer-join.md));
  - both sets of tags together, the last round of calling: it explains about 15% (−8 to 38%) ([T-1099](../failed/last-round.md));
  - 2014–2016, the caller's beat: when the other whale starts off its own beat, the link is as strong, 2.46 (1.75–3.45) ([T-1336](off-beat-join.md));
  - 2014–2015, a build-up during an exchange: the link is there in the first half too ([T-1002](../failed/sync-buildup.md)).

- **Added 24 December 2026: clicks entered for both whales do not carry it either.** 2014–2016: 2.41 (2.00 to 2.89) with all of them deleted, by a rule changed once before the score ([T-2538](double-marks.md), [#2538](https://github.com/DenisSergeevitch/whales2human/pull/2538)).
- **A sixth one carries a good part of it: shared busy moments.** @abarsegov moved everybody else's codas about within blocks of two seconds. That keeps the busy moments and loses the exact timing. It alone gives 5.5 to 6.0 of the 8.7 points of excess in 2014–2016, and 3.1 to 4.2 of 10.0 in 2018 (codas 0.2 to 1 s old). The rest is above chance when pooled, but not on 23 May 2018 alone and not without sw061b, the tag with most codas ([T-737](wearer-join.md)).

## What did not hold up

- **"It answers what it has just heard."** Not shown. A coda that begins just after the wearer's own start cannot have been heard before it, and still goes with it: 1.91, against 2.99 for a coda already heard (2014–2016). The heard one is ahead by 1.57 (1.02–2.39, a [sensitivity range](lead-placebo-interval.md) and not a calibrated 95% one; first given as 1.12–2.19; fragile), and undecided in 2018 ([T-865](lead-placebo.md)). That lead depends on the comparison. For codas off the caller's beat it is 1.79 (1.38–2.31), but 1.28 (0.58–2.85) when only moments at least 2 s before the wearer's next start are compared ([T-1336](off-beat-join.md)). And on the same 812 starts, other comparison moments turn the advantage of the earlier coda from +0.043 to −0.012 per start ([T-740](onset-direction.md)). A second test found no more starts just after a heard coda than just before an unheard one ([T-902](../failed/arrival-order.md)). Both kinds are far above chance, so a reaction is not excluded.
- **"It joins when the opening matches its own coda."** Not established: 1.40 (0.96–2.03). The forecast gains 0.00002 per start in 2014–2016 and loses 0.0027 in 2018 ([T-1297](../failed/join-opening-match.md)).
- **"It slows down to fit in."** In 2014–2016 a slowdown of 5% is ruled out, smaller ones are not ([T-435](../failed/overlap-tempo.md)).
- **"It matters whether the other coda is still running."** Not seen. An early effect stays open, and a dip just after the end comes close to the limit (p = 0.073, first given as 0.057) ([T-1085](../failed/coda-end.md)).
- **As a forecast of other whales joining the wearer.** On seven dates of 2014–2015 the gain was below the planned limit, and a loss once recent calling was matched ([T-1000](../failed/join-pulse.md)).

## What is open

- **Reaction, or the same moment?** Both would look like this on one tag. (*Later:* [T-2507](push-from-outside.md) tried calling that people started, in dolphins. It could not decide either.)
- **Does it exist outside the tags?** The remote result allows anything from 0.69 to 1.76 ([T-1068](remote-join.md)). Telling whales apart by pulse interval may hide part of the link: in the same bouts on the tags it goes from 2.02 to 1.43, by its frozen rule undetermined ([T-1081](listener-rule.md)). And people who mark remote recordings may miss codas that overlap.
- **Do others join the wearer?** In 2014–2016, without the codas that look like the wearer's own, 1.38 (0.82–2.30) is left ([T-548](join-cycle.md)). On the 2018 tags it was undecided ([T-493](may-join.md)).
- **The fastest starts,** within 0.15 s, stand out in 2014–2016, mainly on one date. In 2018 there are 4 against 4.8 expected, too few to tell ([T-1099](../failed/last-round.md)).

## Next test

**Two tagged whales that call together, on one clock, or an encounter recorded by tags and by a hydrophone array at once.** Then every caller is known, and the order of the two starts can be measured at both whales. We will not cut S19A or S04 again for this question.

## The 18 pages

Pages that test whether, when or why two whales start within a second of each other. Left out: pages on what a joined coda looks like (T-552, T-1164), on checking labels (T-762) and on single close pairs.

| Page | Asked | Answer |
| --- | --- | --- |
| [T-548](join-cycle.md) | Do others join the wearer? | Perhaps, weak once look-alike codas are left out |
| [T-737](wearer-join.md) | Does the wearer join others? | Yes, 2.54 |
| [T-737 holdout](may-wearer-join.md) | The same in 2018? | Yes, 2.10 |
| [T-493](may-join.md) | Do others join the wearer in 2018? | Undecided |
| [T-1068](remote-join.md) | In remote recordings? | Not seen, undecided |
| [T-1081](listener-rule.md) | Does guessing the caller hide it? | Perhaps in part, undetermined |
| [T-1090](../failed/distant-groups.md) | Between groups kilometres apart? | Not seen on one day |
| [T-865](lead-placebo.md) | Heard, or not yet heard? | Heard is ahead in 2014–2016, but both go with a start |
| [T-740](onset-direction.md) | Does an earlier or a later coda tell more? | Depends on the moments compared |
| [T-1336](off-beat-join.md) | The sound, or the caller's beat? | Not the beat; who follows whom stays open |
| [T-902](../failed/arrival-order.md) | More starts after a heard coda than before an unheard one? | No, and both are above chance |
| [T-1099](../failed/last-round.md) | Set by the last round? | No |
| [T-1085](../failed/coda-end.md) | Tied to the end of the other coda? | Not seen |
| [T-1002](../failed/sync-buildup.md) | Does it build up? | No |
| [T-1297](../failed/join-opening-match.md) | Only after a matching opening? | Not shown |
| [T-435](../failed/overlap-tempo.md) | Does the joiner slow down? | Not by 5% |
| [T-1000](../failed/join-pulse.md) | Does it forecast others' returns? | No |
| [T-416](chorus-join.md) | Does an overlap of two others draw the wearer in? | Too rare to test |
