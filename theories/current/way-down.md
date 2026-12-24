# T-1947 · A type of call for the way down

**Sperm whales off Dominica make the call 5R1, five even clicks, almost only while they dive.** Of 196 such calls by nine tagged whales 98% came on the steep way down, none on the way up and none at the surface. The commonest call, 1+1+3, is made mostly near the surface, and on the way up as well. **At one and the same depth, 60 to 250 m, whales going down make 5R1 in 55% of their calls, and whales going up in 0 of 91.** That zero leans on one whale: ATWOOD made 58 of the 91, and 22 come from three whales that make no 5R1 there going down either. Without ATWOOD the whales that use 5R1 have 0 of 11 going up against 145 of 193 going down. All eight whales with enough calls of both types show the same difference (exact p = .008). **That types of call go with the phase of a dive is not new,** neither here ([F04](../failed/dive-state.md), [T-539](companion-regular.md)) nor in print. New are the comparison at one depth, the count whale by whale, and the whales that do otherwise. It is exploratory: every open table with types and depth holds these same tags.

![Depth and vertical speed at each call, 5R1 on the left and 1+1+3 on the right](../../experiments/way-down/results/calls.png)

2026-12-23 · exploratory, awaits new tags · @boris-timofeenko · [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) · [Output](../../experiments/way-down/results/)

## Why it matters

If a type of call belongs to one thing that a whale does, a listener learns from it what the caller is doing. That is the least one can ask of a meaning. Most work here has asked how calls change the listener. This asks what a call says about its maker. We came to it when @DenisSergeevitch pointed out in a review of [#1897](https://github.com/DenisSergeevitch/whales2human/pull/1897) that all calls of 5R1 there were made nose down.

## What we counted

1,296 calls of 15 tag wearers, 2014 to 2016, with type, depth, tilt and vertical speed. A call that two tags credit to their own wearer is left out on both (102). On the way down means nose more than 45 degrees down and sinking faster than 0.5 m/s. **Corrected on 2026-12-23:** the first count held 25 calls that the table credits to FRUIT after the tag of `sw14_106a` had come off, at 30,625 s ([T-298](https://github.com/DenisSergeevitch/whales2human/pull/298)). The loose tag floated up with its nose down and went on hearing others. Five of these calls were 5R1, and they were most of the exceptions.

| Type | Calls | Tags | Median depth | Tilt of the nose | On the way down | On the way up |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **5R1** | 196 | 11 | 140 m | −80° | **98%** | **0%** |
| 1+1+3 | 764 | 18 | 14 m | −11° | 7% | 13% |
| 5R2 | 46 | 5 | 111 m | −68° | 57% | 0% |
| 5R3 | 35 | 3 | 143 m | −77° | 69% | 26% |
| 8R | 26 | 11 | 66 m | −76° | 65% | 12% |
| 9i | 25 | 8 | 65 m | −57° | 72% | 0% |
| 10i | 53 | 8 | 4 m | −5° | 11% | 2% |

**Depth alone does not make the type.** Between 60 and 250 m:

| | Calls | 5R1 | 1+1+3 |
| --- | ---: | ---: | ---: |
| Going down | 333, 18 tags | 55% | 11% |
| Going up | 91, 7 tags | **0%** | 75% |
| Neither | 87, 8 tags | 2% | 76% |

**Who makes these calls** (`by_whale.py`, asked for in review by @DenisSergeevitch). 5R1 of all calls between 60 and 250 m:

| | Going down | Going up |
| --- | ---: | ---: |
| **ATWOOD** | 38 of 61 | **0 of 58** |
| JOCASTA, PINCHY, TBB | 79 of 89 | 0 of 11 |
| FRUIT, SAM, SOPH, SOURSOP, TWEAK | 66 of 104 | no calls |
| LAIUS, NALGENE, one without a name, who make none going down | 0 of 41 | 0 of 22 |
| FORK, who uses other fast types | 0 of 38 | no calls |

So the comparison at one depth is strong for one whale and thin for the others. The comparison of the two types whale by whale, next, does not lean on ATWOOD.

**Whale by whale.** Two pairs of these whales wore tags on one day (106a and 106b, 091a and 091b) and may have dived together, as @crimeacs remarked. By dates the difference is above zero on 8 of 8 (exact p = .008). The share of calls made on the way down is higher for 5R1 than for 1+1+3 by 62 to 100 points in each of ATWOOD, JOCASTA, PINCHY, SAM, SOPH, SOURSOP, TBB and TWEAK. With the types of five-minute stretches dealt anew within each tag, p = .00005. FRUIT made 5R1 only on the way down as well (7 calls), but no 1+1+3 while the tag was on.

**It takes a steep dive, and sinking alone is not enough** (`steep.py`). Whales that sink with the nose less than 45 degrees down make 5R1 in 2 of 80 calls. Steeper than 60 degrees it is 190 of 273. **This is ATWOOD, not whales in general:** 75 of the 80 gentle calls are ATWOOD's, none of them 5R1. The other five come from three whales, and two of them, both of SOURSOP, are 5R1. ATWOOD does both: 1+1+3 in 72 of 75 calls while sinking gently, and 5R1 in 42 of 70 on the plunge, in three and in six dives. We looked at this after the count.

**Not every whale does it with the same type.** On the way down FORK makes 5R2, 9i and 8R. One whale without a name makes 5R3. LAIUS makes 1+1+3 there as everywhere, on 20 calls. So even clicks go with the way down in most whales, but not in all, and the way down does not force them.

**When.** In dives deeper than 300 m the first 5R1 comes 65 s after the whale leaves the top 10 m and the last one after 151 s, in the median, 8 calls in a dive. Only 24 of 150 deep dives have any (149 in the first count, which stepped through one tag at 12.5 Hz in steps of 0.96 s, found by @RenatBogdanov and @abarsegov). So most dives begin without it.

**A second program** uses depth alone and cuts each dive at 70% of its greatest depth: 241 of 242 calls of 5R1 fall on the way down, none at the surface or at the bottom. The other one is in a shallow dive.

## It is the fast start, and that is W02

[W02](../../discoveries/dive.md) is the project's rule that a call whose first five clicks take less than 0.5 s comes from a whale that will stay down long. **5R1 always begins that fast, and 1+1+3 never does** (196 of 196 and 0 of 480 calls below 10 m, `fast_opening.py`). So the two findings are one. The fast start is the wider sign of the two, for it takes in other types as well:

| Calls below 10 m | On the way down |
| --- | ---: |
| **Fast start, all types** | **98% of 281** |
| Fast start without 5R1 (6i, 9i, 8R, 5R2, 10i) | 96% of 85 |
| Slower start | 17% of 574 |

Between 60 and 250 m 76% of the calls going down start fast, and 0 of 84 going up. FORK, who does not use 5R1, fits as well: FORK's fast calls all come on the way down (33 of 33), the slower ones in 6%. This also says why W02 forecast long stays, and why the caller's own descent did as well as the call: a fast call is made by a whale that is already going down. It adds nothing beyond that movement, as the page of W02 says.

## Who hears it

The calls of *other* whales tell the same story from the side of the listener (`company.py`). A wearer hears 5R1 from others almost only while it goes down itself: 239 of 248 times, in 24 stretches of five minutes, against 3 times above 30 m. It hears 1+1+3 above 30 m 781 times of 1,239. (The first count was 242 of 268. It took the calls of sw133b, whose rows name no roles, for calls of others. @abarsegov found it.)

**That 5R1 is a call between whales that go down in company is withdrawn.** We had compared dives in which another whale is heard in the first five minutes (own 5R1 in 21 of 34) with dives in which none is (3 of 112). In 104 of those 112 no call of any whale is marked, and missing marks are not silence (@DenisSergeevitch). Where the wearer itself has a marked call, 5R1 occurs in 21 of 30 dives with others heard and in 3 of 8 without. And others make 5R1 in 6 of 14 dives in which the wearer called without it, much as in 11 of 24 in which it did. So nothing here shows that company matters. Whales near the surface hardly ever have 5R1 in their record, so whether they would answer it cannot be tested here. **No sign that it sends a listener down.** @abarsegov looked at 20 first listed calls of 5R1 by others, heard by eight wearers. 15 came while the wearer was going down already, and none came before a wearer began to go down in the 20 s that were tested ([frozen plan and code](https://github.com/abarsegov/whales2human/blob/92e1734a15498281e11a36e7ed1a5b16a987a28e/experiments/outside-descent.md)). So few calls cannot tell whether it ever does.

## The call that tells who is diving

5R1 is also the call in which whales of this clan differ from each other. [Antunes and colleagues (2011)](https://doi.org/10.1016/j.anbehav.2010.12.019) found individual ways of making five regular clicks that held from one recording day to the next, and hardly any in other types (abstract only read). In [Gero and colleagues (2016)](https://doi.org/10.1098/rsos.150372) the caller of a 5R1 was told right in 46% of cases among 12 whales, against 21% by chance. Here [T-1275](caller-by-type.md) named the caller from one call on another day in 28% against 12.5%, and could not do so from 1+1+3.

Set beside this page, that gives a plain idea: **the call that says who I am is made at the moment the whale goes out of sight.** We found nobody who had put the two together, in a search of ten minutes. It is a guess about use, and nothing here tests it. The authors of 2016 call the difference a cue, since nobody has shown that whales attend to it. A rival was at hand: [Weilgart and Whitehead (1993)](https://doi.org/10.1139/z93-098) report that five regular clicks tend to open an exchange (summary only read), and an exchange may simply begin at the start of a dive. **Here 5R1 opens hardly any** (`opener.py`). Of 39 exchanges that begin while the wearer goes down it is the first call in 4, and it makes 55% of the 831 later calls. Of 54 that begin with the wearer above 30 m it is the first in one, and 1% of the later calls.

## What was known

- **Here.** [F04](../failed/dive-state.md) found that the types of a wearer's calls go with descent, ascent and surface on seven dates, and missed its strict limit on six later ones (p = .027, limit .01). It pooled all types. [T-539](companion-regular.md) found that companions make regular calls four times as often while the wearer goes down. This page does not rescue F04. It takes the one type that carries most of it. On the later dates of F04, from 1 April 2015, four whales use both types, JOCASTA, SAM, SOPH and TBB, and all four show the difference.
- **An Azores whale.** Oliveira and colleagues wrote of one of five tagged whales, pm10_211b, that its five-click regular calls were "mainly produced during descents" ([2016](https://doi.org/10.1121/1.4949478)). Another of the five made them on reaching the surface. They call it anecdotal.
- **Males in the Mediterranean** make some types mostly on the way down or up and others only at the surface ([Frantzis and Alexiadou 2008](https://doi.org/10.1139/Z07-114), abstract only read).
- **A language model of calls from Dominica** tells calls of the way down from others by their sequence. Its authors say that single types are not strongly predictive of what the whale does ([preprint of 2024](https://www.biorxiv.org/content/10.1101/2024.10.31.621071v2)). For 5R1 we find the opposite.

## What it does not show

- **Not that listeners understand it.** Whether a companion acts on 5R1 is another question, and earlier tests of listeners here found little.
- **Not that it means "I dive".** It could be a call for those left above, a way to keep in touch while parting, or a call to others on their way down. The posture, the breath held and the pressure change on the way down as well. But they do so for LAIUS too, who keeps to 1+1+3.
- Neighbouring calls hang together. The 196 calls come from some two dozen dives.
- **One animal weighs much:** ATWOOD made 58 of the 91 calls going up at 60 to 250 m and 75 of the 80 made while sinking gently.

## Next decisive test

Frozen for any new tags of the same clan with types and depth. **The share of calls made on the steep way down is higher for 5R1 than for 1+1+3, one-sided p < .05 by sign flips over dates, on at least 6 dates with a whale that has three calls of each.** Beside it, without a vote, the comparison at 60 to 250 m. It fails if whales going up at that depth make 5R1 in more than 10% of their calls, all whales together.

*Added on 2026-12-24, before any new tag, the wording above unchanged.* The clause on whales going up at 60 to 250 m needs 20 calls or more made there, all whales together. With fewer it gives no verdict, and the vote on the dates stands by itself. Asked by @AndreyBobrov in [#2447](https://github.com/DenisSergeevitch/whales2human/pull/2447).

The first version put the vote on the comparison at 60 to 250 m, whale by whale. That was changed on 2026-12-23, before any new tag, when @crimeacs asked how many whales could take part. Here it is 7 of 15 with any call both ways, and 5 with three each way. Such a test would hardly ever reach 6 whales. For other clans: some type, not named beforehand, has 80% of its calls on the way down in most whales.

## Limits

- **The Azores cannot test it yet.** @hey-dmitri looked at the figures of Oliveira and colleagues for calls between 60 and 250 m with a clear way up or down and found hardly any that qualify. Their class of five regular clicks is also wider than the quick 5R1. Tags off Delaware (2003) list calls of wearers, but none of this type.
- One clan off one island, three years. The same tags have served most questions here, and we saw the result before we counted it.
- The types and the caller are taken from the tables. The caller label is wrong at times ([T-748](caller-audio.md)), more often near the surface.
- Tag tables miss calls at the surface ([T-1487](deaf-surface.md)). That cannot explain the way up, where calls are heard and 5R1 is absent.

## What to preserve

- Leave out what a tag hears after it came off. Whether the depth ever falls again shows it.
- Take the way of the caller, down or up, into any model of coda types. Many tests here pool 5R1 and 1+1+3, and what looks like an effect of depth may be this.

## Credit

Calls and types: [S19A](../../SOURCES.md#s19a-retagged-deployment). Posture and depth: [S06](../../SOURCES.md#s06-depth-and-posture). Both rest on the field work of the Dominica Sperm Whale Project. The tie of types with the phase of the dive was shown here before in F04 and by @AnvarBakiyev in T-539. @DenisSergeevitch pointed to it again in the review of #1897. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
