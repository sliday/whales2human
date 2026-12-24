# T-1742 · Does a clan show its colors more when strangers are near?

**No sign that it does. If anything, less.** Pacific clans click in a way that gives them away. If that were a badge, it should be plainer when another clan is close. In 33 stays with another clan in the same waters within three days, calls were *less* typical of the own clan in manner than in 49 stays far from strangers: −0.60 usual spreads (−1.06 to −0.15), p = .007. That passes the limit we froze. **But we do not read it as a change of accent.** Among calls of one and the same type no such difference is left (+0.20, p = .45), and the calls do not move toward the clan that is near.

2026-12-22 · exploratory · @boris-timofeenko · [#1742](https://github.com/DenisSergeevitch/whales2human/pull/1742) · follows [T-1709](https://github.com/DenisSergeevitch/whales2human/pull/1709) · [Plan](../../experiments/near-strangers/plan.md) in [b07d960](https://github.com/boris-timofeenko/whales2human/commit/b07d960634c272e07bde222c1d5aaf929fbe60d5), before calls near and far were compared · [Output](../../experiments/near-strangers/results/)

## Why ask

[T-1709](https://github.com/DenisSergeevitch/whales2human/pull/1709) shows that clans have an accent. It does not show that whales use it. People stress their dialect among outsiders, or drop it to fit in. Either would be a sign of use.

## Result

A stay is one clan at one place on days at most three days apart, each with 10 calls or more. *Near* means that another clan was recorded there within three days, *far* that none was within 14. Stays are compared inside each clan, and the labels are dealt out anew 10,000 times. Above zero means more typical of the own clan. The unit is the usual gap between two stays of one clan. The bands are the observed value plus and minus the reach of 95% of the dealt sets. They would be confidence intervals only if strangers shifted every stay by the same amount.

| | Near, far | Difference (shuffle band) | p |
| --- | ---: | ---: | ---: |
| Choice of calls | 33, 50 | −0.33 (−0.82 to +0.16) | .19 |
| **Manner of clicking** | 33, 49 | **−0.60 (−1.06 to −0.15)** | **.0067** |
| Manner, inside clan *and* place | 14, 11 | −0.48 (−1.41 to +0.44) | .36 |
| Manner, strangers within one day | 23, 49 | −0.58 (−1.10 to −0.06) | .030 |

The plan set p < .025 for each of the two measures. By that rule the manner speaks for *fitting in*. Badge is not supported by either. A true change of half a spread would be found in only 48% of tries, one of a full spread in 95 to 98%.

## Others who asked

[Leitão and colleagues 2025](https://doi.org/10.7554/elife.96362.3) found that calls other than the identity calls are *more* alike in style between clans that share more waters. That is about years and maps, this page about days. A less typical manner near strangers points the same way, but we cannot tell it from an effect of place. [T-1730](https://github.com/DenisSergeevitch/whales2human/pull/1730) by @AndreyBobrov compares days before and after a neighbor was near, on the same table: 3.8% of the way toward the neighbor (−5% to +27%), undetermined. Neither page shows borrowing.

## Why we do not call it fitting in

These checks were chosen after the score. The program for them shares no code with the first and gives the same −0.60 (p = .009).

- **Same type, no difference shown.** Compare each call only with calls of its own type, and −0.60 becomes +0.20 (p = .45). This uses the 10,538 of 18,947 calls that have both a distance to their own clan and one to another clan, since a type needs 10 calls in a clan. The loss of calls is not the reason: with only the number of clicks held, the same calls still give −0.52 (p = .024). *(Corrected after review by @DenisSergeevitch. The first version gave −0.11, p = .64, and had averaged the two distances over different calls.)* So the difference seems to lie in *which* calls are made at one number of clicks, and not in how a given call is clicked. Types are defined by their rhythm, though, so this check could also hide a real shift that turns one type into another.
- **Not toward the neighbor.** Calls near a clan are no closer to that clan than to the others (p = .54, 15 of 33 stays closer).
- **Place is not ruled out.** Clans meet mostly off the Galápagos. Without those stays the difference is −0.48 (p = .07). Inside clan and place only 25 stays remain, too few to tell.
- **It does not hang on one clan.** Without any one clan it stays between −0.52 and −0.78 (p at most .067).

The second program of the plan looked only at the choice of calls, with ranks: −6.7 points, p = .34. It agrees that nothing is shown there.

## What would settle it

The same clan at the same place, with and without another clan near, in new recordings. The prediction to beat: at one place, manner is less typical of the own clan near strangers, below zero with p < .05. If it fails, the difference belongs to the place.

## Limits

- *Near* means the same waters within three days. Whether the groups heard each other is unknown.
- No day in the table has two clans. A crew may have stayed with one and missed another, so some *far* stays may be near ones.
- Two measures and three extra views were planned, and about twenty checks came later. One p of .007 among them is a lead.
- We had already used this table for other questions, including the accent itself.

## Credit

Codas, clans and types: Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
