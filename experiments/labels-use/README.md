# T-1666 · How tagged sperm whales spend their time, and how to count it from the label table

2026-12-22 · descriptive · @yesetsissenov with Claude Code (Opus 5.6) · [#1666](https://github.com/DenisSergeevitch/whales2human/pull/1666) · a worked example for the [behaviour labels of #1632](https://github.com/DenisSergeevitch/whales2human/pull/1632)

**Off Dominica a tagged whale spent about two thirds of its time in deep dives, a quarter at the surface and 4% upright and still near the surface.** We call that upright rest, but it is a posture: a [check against sound](../behaviour-labels/README.md#checked-against-sound-22-december-2026) did not confirm it as rest. The dive cycle matches the one published for other seas. The budget needs no call and no test on held-out dates. **It must not be set against the calls listed in the tag tables:** [within half a metre of the surface those tables miss most calls](#do-not-relate-this-to-calls).

![Share of time in deep dives, upright rest, level at the surface and without label, for 18 whales](budget.png)

[Numbers](output.txt) · [dives](dives.csv) · [replay](../README.md#labels-use)

## The budget

The whale is the unit. A whale's tags are pooled and every whale weighs the same. Limits (95%) come from drawing whales again.

| | Mean of whales | Limits | Lowest and highest whale |
| --- | ---: | ---: | ---: |
| **All 187 hours on 19 whales, depth alone** | | | |
| Deep dives, 200 m or more | 65.6% | 57 to 73 | 13 to 88 |
| Surface | 26.3% | 21 to 33 | 12 to 76 |
| Shallow dives | 8.1% | 5 to 12 | 0 to 24 |
| **143.6 valid hours on 18 whales, all labels** | | | |
| Descent | 13.2% | 11 to 15 | 0 to 19 |
| Bottom | 37.3% | 30 to 44 | 0 to 58 |
| Ascent | 10.4% | 9 to 12 | 0 to 14 |
| Upright rest | 4.2% | 1 to 8 | 0 to 23 |
| Level at the surface | 24.4% | 20 to 30 | 14 to 60 |
| Surface or shallow, no label | 10.6% | | |

"Valid" means on the whale and `tag_position` = `ok`. A whale needs two such hours. The second method of the table gives 4.1% rest and 60.8% deep dives, against 4.2% and 60.9%. Upright rest is the least a whale rests: the card counts 3.5 more hours of equal stillness without a label.

## The dive cycle

150 deep dives were seen whole, on 19 whales. The parts of a dive need a tag that has not moved: 121 dives on 17 whales.

| | Mean of whales | Limits |
| --- | ---: | ---: |
| Dive | 44.9 min | 40 to 49 |
| Deepest point | 754 m | 679 to 816 |
| Descent, bottom, ascent | 9.8, 27.3, 7.7 min | |
| Surface, until the next dive over 10 m | 12.2 min | 10 to 15 |
| Until the next deep dive | 20.8 min (median 10.3) | 15 to 28 |

Most whales go down again after ten minutes. In 15 of 142 cases the pause was over half an hour. The mean of this pause describes no typical pause.

**Bouts.** An upright rest lasts 8.5 minutes (typical bout, mean of 7 whales), at most 24. Lying level lasts 6.7 minutes.

## How much whales differ

- **Dive length and depth differ between whales.** Without the two presumed young ones, 30% of the variance between dives lies between whales (under 8% if dives are shuffled). Most whales had one day, so whale and day cannot be parted.
- **The share of time in deep dives is mostly the hour.** Two halves of one record differ by 19 points, halves of two whales by 21. FORK spent 81% of one day and 46% of another in deep dives, LAIUS 41% and 82%.
- **Seven of 18 whales rested upright.** That says little about the other eleven: a record of a few hours can miss a rest. Two pairs [rested together](https://github.com/DenisSergeevitch/whales2human/pull/1621), so seven whales are fewer independent cases.

## Day and night

**There is hardly any night in these data:** 8.7 to 10.6 valid hours after sunset on eight or nine tags, none after midnight. Every evening is also the end of a record.

The range is there because the written tag-on times are wrong by one hour on two dates, and we cannot tell on which tag ([clock](#limits)). All four ways to mend them, none preferred:

| Written wrongly on 19 and 31 March 2015 | Valid hours after sunset | Tags | Whales with deep dives on both sides of sunset | Later dives | Later minus earlier depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| 078b and 078c, 090a | 8.7 | 8 | 3 | 7 | −226 m |
| 078b and 078c, 090b | 9.6 | 9 | 3 | 7 | −226 m |
| 078a, 090a | 9.7 | 8 | 4 | 8 | −237 m |
| 078a, 090b | 10.6 | 9 | 4 | 8 | −237 m |

*Corrected 23 December 2026 after review: the first version gave only 10.6 hours and four whales.*

- Three or four whales have deep dives on both sides of sunset. The later ones were 226 or 237 m shallower on average, in every one of these whales, but that is 7 or 8 dives. The fourth whale is TWEAK (078c), whose only night dive is a day dive if 078c is the wrong tag.
- Upright rest took 13 to 15% of the 27 to 30 hours before noon, 4% of the afternoon, and none of the 12 to 14 hours after 18:00. Few whales carry this.

## Against published budgets

| | Here | Published |
| --- | ---: | --- |
| Dive over 300 m | 46.8 min (SD 4.5) | 45 (6.3), Watwood 2006 |
| Deepest point | 781 m (96) | 985 (124) Atlantic, 644 (123) Gulf of Mexico, 827 (62) Ligurian Sea, Watwood 2006 |
| Surface after it | 11.0 min (3.4) | 9 (3.0), Watwood 2006 |
| Deep dives with the surface stay after them | 78.7% (24) | 72% (33) Atlantic and Gulf, 97% (6) Ligurian Sea, Watwood 2006 |
| At the surface | 26.3% (14) | 28% (18), Watwood 2006 |
| Resting dives | 3.9% (7.2) | 7.1% of recording time, Miller 2008 **(as quoted, not opened)**. 3.8% for males off Norway, Isojunno 2015 |

Our column follows the rules of Watwood et al. here: dives over 300 m, without a first dive in the first 30 minutes. They counted the surface to 10 m, we to 5 m with dips to 10 m. The bracket is the SD between whales. "Resting dives" are whole shallow dives with at least a minute of upright rest in valid seconds: 29 dives on six whales, as a share of all hours on the whale. Over valid hours alone they are 4.8% (8.2). *Corrected 23 December 2026: the first version had 37 dives and 4.3%. Eight of them, on 078a and 090b, lie where the tag had moved, so their posture cannot be read.* Whether Miller et al. counted the pauses between them we could not check.

**Night differs from the literature, or is too thin here.** Miller et al. (as quoted, not opened) report least rest from 6 to 12 h and most from 18 to 24 h, the reverse of ours. Aoki et al. found shallower dives at night off Ogasawara (469 against 853 m) and none of this off Kumano.

**What was read.** The parts on dives and time in the full text of [Watwood et al. 2006](https://www.marinebioacoustics.com/files/2006/Watwood_et_al_2006.pdf) and [Isojunno and Miller 2015](https://doi.org/10.1890/ES14-00130.1). Abstract only: [Aoki et al. 2007](https://int-res.com/abstracts/meps/v349/p277-287). As quoted, not opened: the abstract, through a search engine, of [Miller et al. 2008](https://doi.org/10.1016/j.cub.2007.11.003). We found no published budget for Dominica.

## What the flags are worth

Share of time, mean over the same 18 whales, if hours the card warns about are left in one after the other:

| | Hours | Rest | Level at surface | Surface, no label | Deep dives |
| --- | ---: | ---: | ---: | ---: | ---: |
| Valid hours | 143.6 | 4.2% | 24.4% | 4.0% | 60.9% |
| + position unknown | 155.1 | 3.9% | 22.9% | 3.8% | 63.2% |
| + tag moved | 182.0 | 4.0% | 21.3% | 4.0% | 66.3% |
| + before attachment | 188.6 | 5.1% | 22.3% | 5.2% | 63.2% |
| + after release (whole files) | 240.1 | 4.5% | 21.0% | **17.3%** | **53.5%** |

- **A mean hides it, a single whale does not.** Before 106a was on a whale, the rules see 1.6 hours of "upright rest" in a recorder standing upright on the boat or pole. FRUIT would go from no rest to 19%.
- **After release** the files hold 59 hours of tags off the whale. The rules label 50.5 of them as time at the surface (41.5 without a label, 8.2 level, 0.8 upright rest), 0.4 as shallow and **8.1 as deep dives** (0.5 descent, 6.3 bottom, 1.3 ascent). The table of #1632 already leaves out these and the hours before attachment. Files from the archive hold both.
- **The mark for moved tags can also hurt.** 090c keeps 2.1 valid hours without one deep dive. Over all its hours it is 64% in deep dives. So take depth-only shares from all hours on the whale, as in the first half of the budget table. Use valid hours only where posture matters: rest, level, and the parts of a dive.

## Do not relate this to calls

The obvious next step is calls per hour in each state. **With the public tag tables the answer can be wrong by a factor of ten for the time spent within half a metre of the surface**, and calls while the tag is deeper than 400 m are missing altogether. *Corrected 22 December 2026 after review: the first version put upright rest among the states hit hardest. It is not.*

- [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) compared two tags. A tag at 0 to 0.5 m lists 14 of 147 calls that the other lists. From 0.5 to 2 m it is 9 of 12, too few to say much, at 2 to 5 m 52 of 55 and at 5 to 50 m 350 of 359. Deeper than 400 m it is 0 of 54. A whale that calls equally everywhere would seem to call **ten times less** at 0 to 0.5 m.
- Whole exchanges are missing: 6 of 8 with the tag above 2 m have no listed call. So this is no random thinning that more hours would average out.
- [Our #1630](https://github.com/DenisSergeevitch/whales2human/pull/1630) shows what follows: a test of "calls come after leaving the surface" passes in about 80% of planted worlds with equal calling.

So it matters how deep the tag is in each state. Share of valid time by raw depth, which #1487 used ([numbers](state_depth.txt), also for corrected depth and by whale):

| State | Hours | Median of tags | 0 to 0.5 m | 0.5 to 5 m | 5 to 50 m | Deeper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Upright rest | 7.1 | 11 m | 0% | 0.4% | **97%** | 3% |
| Level at the surface | 32.1 | 0.1 m | **85%** | 13% | 2% | 0% |
| Surface, no label | 4.9 | 0.4 m | 50% | 42% | 7% | 0% |
| Shallow, no label | 7.0 | 15 m | 0% | 0.6% | 86% | 13% |
| Descent | 20.1 | 396 m | 0% | 0% | 6% | 94% |
| Bottom | 56.4 | 688 m | 0% | 0% | 0% | 100% |
| Ascent | 16.1 | 349 m | 0% | 0% | 8% | 92% |

- **Lying level is hit hardest**, and the unlabelled time at the surface by half. A comparison with these two states is not safe.
- **Upright rest is not hit by the surface loss.** It happens with the tag at depths where about 97% of calls are listed. **One tag is an exception: 078b.** #1487 leaves it out of the 97%, because it shares fewer than five calls with another tag. On the clock of the four it shares, it lists [only 8 of 50 calls](../../theories/current/deaf-surface.md#did-the-tag-miss-the-calls-or-did-nobody-annotate-them) at 2 to 200 m. It holds 0.8 of the 7.1 hours of upright rest, and all of NALGENE's. **Leave 078b out of any comparison of rest with calls.** That leaves 6.3 hours on six whales, and this small amount is the main limit. *Added 23 December 2026 after review.*
- **Bottom is hit from below**, and descent and ascent in part.

**What a correction needs.** For each state, the chance *p* that a call there is listed, measured on a second tag that is under water at the time. Then divide the listed calls per hour by *p*, or put log *p* + log hours into a count model as an offset. *p* must be estimated per exchange, with whole dates drawn again, and its error carried along. Today *p* near the surface rests on 8 exchanges from one or two dates. That is not enough. The clean way is to mark the sound of the surface hours again.

## Limits

- **27 files, 20 wearers at most.** [Names](https://github.com/DenisSergeevitch/whales2human/pull/907) come from S19A. 061a, 061c, 090c and 115a have none and count as four whales. With named whales only: 5.0% rest, 62.9% deep.
- **Whales of one day are not independent.** With dates as the unit: 4.4% rest (1 to 9), 65.9% deep (59 to 73).
- **Tags go on at the surface by day**, and records end when they fall off. The first hour changes little: without it 4.9% rest, 61.9% deep.
- **Clock.** Sunset uses the tag-on time of S19A as local time. On two dates these times contradict the calls that two tags share, by one hour. On 31 March 2015 they put 090b 2,150 s before 090a, 169 shared calls put it 1,450 s after. On 19 March 2015 they put 078c 6,066 s after 078a, nine shared calls 2,467 s (first found by the [T-208 run](../own-tag-reply-run.md), counted again here from S19A). 078b goes with 078c to a minute. Nothing here shows which tag is wrong, so [day and night](#day-and-night) are given both ways. The written times fit the shared calls to 10 s on 091a/b and 119a/b. The other tags could not be checked this way, among them 106b with 4.6 of the hours after sunset. The budget and the dive cycle use no clock. *Corrected 23 December 2026: the first version said 12 minutes.*
- **Labels are candidates.** They were made without video or sound. The label card has since [compared them with sound](../behaviour-labels/README.md#checked-against-sound-22-december-2026): it supports the dive phases, and does not confirm upright rest or lying level. For rest the comparison had no power, so it does not speak against the label either. Read "rest" as a posture. `bottom` is not feeding.
- **Table version.** Labels as corrected in the review of #1632 (4,099 rows), made again from the 27 tag files after their hashes matched. With the first version lying level was 24.5% instead of 24.4%, its bouts 6.5 instead of 6.7 minutes.
- One agent wrote the budget and a [second count](recount.py) with other code. The main shares, 150 dives, 44.9 min and 754 m agree.

## Credit

Recordings: Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Dive depths here are derived from it, under the same terms. Wearers and tag-on times: Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment). Published budgets: [S814W](../../SOURCES.md#s814w-published-dive-cycles). None of them has endorsed this.
