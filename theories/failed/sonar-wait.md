# T-1623 · Does a whale going down switch on its sonar later when another whale has just called?

**Not supported.** After another whale's coda in the first minute of a dive, the listener's sonar started 3 s later than on other dives of the same whale with the same calling of its own (p = .44).
**Corrected after review:** 11 of the 114 sonar starts are listed on two tags and may belong to the other whale. Without them it is +15 s (p = .24), and delays from −20 to +54 s fit. So a wait of up to about a minute is not excluded. We first wrote that waits above about 40 s are unlikely, and that does not hold.
**A weak lead about the caller itself, after a planned check:** when the whale had called in that minute, its sonar started 77 s earlier (two-sided p = .0004). Without the shared starts it is 49 s (p = .04), and nothing is left when depth is not taken into account (+6 s, p = .77).

@kateryna-che · [#1623](https://github.com/DenisSergeevitch/whales2human/pull/1623) · 22 December 2026 · exploratory, on reused dates. Question, plan, scoring and recount by Claude (Opus 5.6) through Claude Code
· [plan, public before the score](../../experiments/sonar-wait/plan.md) · [output](../../experiments/sonar-wait/output.txt) · [planned checks](../../experiments/sonar-wait/checks-output.txt) · [after review](../../experiments/sonar-wait/after-review-output.txt) · [replay](../../experiments/README.md#sonar-wait)

## Why we asked

A sperm whale goes down in silence and starts its regular clicks after two to four minutes. That start is known to the second. Clicks of its own could cover the calls of others, so a whale that listens might wait. It might also be late only because it was still calling itself. The two can be told apart where another whale called and the listener's own calling was the same.

## The test

The forecast is made 60 s after a tagged whale passes 10 m on a dive below 200 m. The cue is a listed coda of another whale in those 60 s. The outcome is the first of five regular clicks within 10 s. Dives with sonar on by then are left out. 114 dives on 18 tags remain. Only a group of dives that holds both kinds, with and without the cue, can be compared.

| Compared with dives of | Dives | After another whale's coda | Sonar starts later by | Delays that fit | One-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| the same whale | 82 | 19 | −8 s | −50 to +26 s | .61 |
| **the same whale, with the same calling of its own** | 51 | 13 | **+3 s** | −30 to +40 s | **.44** |

Both tests had to pass for a lead on a listener. Neither did. A planted delay of 60 s would have been found in 77% and 88% of tries, one of 20 s in only 16% and 26%.

## Corrected after review

@DenisSergeevitch [rebuilt the score](https://github.com/DenisSergeevitch/whales2human/pull/1623) from the same files, got the same numbers and named three faults. All three hold ([our check](../../experiments/sonar-wait/after-review-output.txt)).

**1. Some starts may be another whale's.** We credited every listed run of clicks to the wearer. [T-1284](sonar-on.md) had shown that this click list can put one whale's clicks on two tags, and we missed it. On the clocks of that page we looked for the first minute of each start on the other tags of the day.
12 of the 114 starts are there with 56 to 100% of their clicks, on 061b, 090a/b, 091a/b and 119a/b. The next highest share is 37%. In 11 of the 12 the run begins on both tags, and leaving those out gives the numbers of the review. In the twelfth, on 090a, the other tag was already clicking.

| Left out | Compared with dives of | Dives | After another whale's coda | Sonar starts later by | Delays that fit | One-sided p |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 11 starts | the same whale | 66 | 17 | −10 s | −58 to +26 s | .62 |
| **11 starts** | **the same whale, same calling** | 28 | 8 | **+15 s** | −20 to +54 s | **.24** |
| all 12 | the same whale | 65 | 16 | −12 s | −58 to +26 s | .63 |
| all 12 | the same whale, same calling | 27 | 7 | +13 s | −26 to +58 s | .30 |

The verdict stays. With all 12 left out the second test finds a delay of 40 s in 48% of tries, 60 s in 78% and 90 s in every one. The list cannot say which of the two whales clicked, so some of these starts may be right.

**2. The lead on the whale's own coda counted one event twice.** On 29 April 2014 the dives of 119a and 119b share six codas, marked as the wearer's on both tags, and one sonar start.

| Own coda in the first 60 s | At equal depth | Two-sided p | Without the depth | Two-sided p |
| --- | ---: | ---: | ---: | ---: |
| As scored | −77 s | .0004 | −27 s | .34 |
| That event kept on 119b only | −70 s | .003 | −20 s | .51 |
| That event kept on 119a only | −50 s | .015 | −8 s | .79 |
| Without the 11 shared starts, the same without all 12 | −49 s | .04 | +6 s | .77 |

**3. The plan's list of tags is inaccurate.**

- **078c** was left out for a gap of 12.9 m between its clicks and its depth. Our program made that gap. It cut the pressure record at 16,346 s and kept the later clicks, 61% of them. With the whole record the gap is 0.3 m and the tag belongs in the test. It adds nine dives, none with a listed coda in the first 60 s, so every number above stays the same.
- **114a** has pressure, clicks and one coda, and the plan does not mention it. We had carried over the tag list of [T-1606](https://github.com/DenisSergeevitch/whales2human/pull/1606), which dropped it for having almost no codas. Its one coda is the wearer's own, made far down with the sonar already on, so it cannot be a cue in any of these tests.
- 061c has no listed codas. On 115b and 134a clicks and whole depth records disagree by 8.3 and 200.5 m. These reasons stand.

## Two questions from a second review

@YevgeniyMovsesov [rebuilt the test from the plan's text](https://github.com/DenisSergeevitch/whales2human/pull/1623) and got the same 114 dives and the same answers. The review asked about two tags ([our check](../../experiments/sonar-wait/second-review-output.txt), 23 December 2026).

**Why 11.23 s come off the clicks of 091a after 6432 s.** The sound record of this tag counts seconds that its depth and coda times skip ([T-429](next-click.md#a-clock-that-is-11-seconds-off)). Between 091a and 091b shared codas give 2000.20 s and shared clicks 2011.47 s, and at 6432 s the depth jumps by 7.0 m within one second. No other second below 20 m has more than 2.2 m.
The review found that the depths listed with the clicks fit the pressure without the shift, to 0.06 m. That is true, and it does not test the clock: those depths fit because they were read from the same pressure record at the same second number, so after 6432 s they were read 11 s late. Our 2 m check compares the two before the shift, so 091a passes it.
**We keep the shift. It decides nothing:** without it the answers are −8 s (p = .61) and +3 s (p = .44) again. Without 091a they are −8 s (p = .60) and +6 s (p = .39).

**Sonar already on at 60 s.** That left out 9 dives, 5 of them of 106b, which has 8. The other three of 106b do not follow another whale's coda, so this tag adds nothing to either comparison, and without it both stay the same. In 1 of the 5 another whale had called in that minute. For whales that start this early a forecast at 60 s comes too late, and the test says nothing about them.

## Trying to turn it round

This section and the next give the numbers as first scored, with the shared starts in.

- **Planned.** Without depth as a covariate +16 and +21 s (p = .25, .19). Without any one date −28 to +1 s and −12 to +21 s, p never below .17. With the forecast at 90 or 120 s the sonar starts earlier and not later (−10 to −50 s), but by then most of the calling whales include the listener.
- **What counts as sonar being on** (after the score). From 2 clicks within 60 s to 20 within 40 s the answer moves by 2 s at most.
- **Separate recount.** A second program that shares no code gives 114 dives, −8.2 s (p = .63) and +3.5 s (p = .44).

## The weak lead: its own coda and an earlier start

| The wearer called in the first 60 s, 18 of 87 dives | Difference | Two-sided p |
| --- | ---: | ---: |
| Start after 10 m, at equal depth at 60 s | −77 s | .0004 |
| The same without the depth | −27 s | .34 |
| Against the dives just before and after, at equal depth | −86 s | .005 |
| Depth where the sonar starts, without that covariate | −57 m | .025 |
| Depth at 60 s | −9 m | .0002 |

The plan named this cue as a check without a decision. All rows but the first were added after the score.

**Why we do not call it a finding.** It is much weaker without the shared starts, as shown above. The size also depends on the depth at 60 s. Whales that called were 9 m shallower by then, and on other dives a shallow whale tends to start late. So the 77 s say "early for a whale that shallow", and a straight line through depth may not be the right comparison. Without 29 April 2014 it is −41 s (p = .06). On 119b the start without a coda is late, 403 s against 108 s after its one coda, and on 100b the one dive with a coda goes the other way.
It is not a coda mistaken for sonar. Of 1,422 codas of the wearers 2 have a listed click at their first click, and in 2 of 18 dives a coda lies within 5 s of the start.

## What this cannot say

- **Waits of up to about a minute.** Without the shared starts a delay of 40 s would be missed about every second time.
- **Whose sonar it was.** Dropping starts found on two tags does not remove clicks of a whale without a tag.
- **Lists, not sound.** The table holds the codas that annotators found. A call nobody listed counts as silence and makes a true delay look smaller.
- `Focal` 0 means "not the wearer". Who called, from how far, and whether the listener heard it is not known.
- All dates are development or spent. Tags of one date can hold the same coda.

## What would settle it

For the listener: about four times as many dives with another whale's coda and none of the listener's own, 9 here, with every start checked against the other tags of the day. For the lead: freeze "own coda in the first minute, sonar earlier at equal depth" and score it on tags not used here, with depth matched dive by dive.

Data: depth from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0), codas from [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment), click times from [Marques et al., S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), field recordings by the Dominica Sperm Whale Project. No source rows published.
