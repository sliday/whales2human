# T-1684 · Which public Watkins cuts hold codas?

T-1684 · [#1684](https://github.com/DenisSergeevitch/whales2human/pull/1684) · @yesetsissenov, prepared with Claude Code (Claude Opus 5.6) · 2026-12-22 · [codas](watkins-table/codas.csv) · [by tape](watkins-table/by_tape.csv) · [output](watkins-table.txt) · [how to repeat](README.md#watkins-table)

**We marked 257 different codas in 69 of the 987 different stretches of sound in the public sperm whale cuts of the [Watkins archive](../SOURCES.md#s63w-watkins-database), 1961 to 1995.** Pictures were judged without the catalogue notes. The notes, opened afterwards, mention codas for 62 of the 69. The marks are those of one reader. A second blind reader is sure of 234 of them, but it is the same AI model, so the two may share mistakes. Some are chance groups and some codas were missed, so it is neither a minimum nor a total. It says nothing about how often whales call, because somebody chose what to cut.

## Corrected on 23 December 2026

The first version said "at least 294 codas in 89 of 1,255 moments". [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1684#pullrequestreview-6468190694) showed that this counted some codas twice: the archive holds long and short cuts of the same tape, and only exact copies had been joined. [@RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/pull/1684#pullrequestreview-6467897472) showed that "unsure" marks of the second reader had been counted as agreement.

**The second reader was then replaced.** It had been a smaller model, Claude Haiku 5.5, that missed most planted codas. Claude Opus 5.6 read the same pictures again, blind, and its marks were saved before they were compared with anything. The rule for a sure coda did not change: a group that is cut off or has three clicks counts only if the second reader is sure of it. That adds ten codas in two more stretches and removes none. The Haiku reading is kept beside the new one.

| | First version | After the reviews, Haiku second | Now, Opus second |
| --- | ---: | ---: | ---: |
| Different codas | 294 | 247 | **257** |
| Different stretches with a coda | 89 | 67 | **69** |
| Different stretches | 1,255 | 987 | **987** |
| Different minutes | 332.4 | 264.5 | **264.5** |
| Codas on tapes S28V does not list | 99 | 71 | **75** |
| Codas on tapes S28V lists | 195 | 176 | **182** |
| Codas the second reader is sure of too | 64 | 25 (and unsure of 37 more) | **234** (and unsure of 18 more) |
| Stretches whose note mentions codas, of those with a coda | 82 of 89 | 60 of 67 | **62 of 69** |

Of the 47 codas that went after the reviews, 45 were the same coda in another cut: 26 on tape 72009, 12 on 95001 and 7 on 84016. The other two were cut off or had three clicks and were backed only by an unsure second mark, so they became unsure. The Opus reader is sure of both, so they count again. They are two of the ten. No mark was deleted: [codas.csv](watkins-table/codas.csv) keeps all 404, and `same_as` names the one that is counted.

## Totals

| Decade | Cuts | Different stretches | Minutes | Stretches with a coda | Codas | Second reader sure too | Unsure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1950s | 3 | 3 | 0.2 | 0 | 0 | 0 | 0 |
| 1960s | 82 | 81 | 1.6 | 5 | 9 | 8 | 12 |
| 1970s | 233 | 176 | 39.4 | 6 | 28 | 23 | 6 |
| 1980s | 450 | 329 | 57.4 | 15 | 35 | 33 | 19 |
| 1990s | 654 | 398 | 165.9 | 43 | 185 | 170 | 58 |

| Place, in our own words | Cuts | Minutes | Stretches with a coda | Codas |
| --- | ---: | ---: | ---: | ---: |
| Dominica | 679 | 195.7 | 52 | 213 |
| Off the US east coast | 38 | 20.4 | 6 | 32 |
| Mediterranean | 290 | 26.0 | 6 | 7 |
| Nova Scotia | 202 | 19.7 | 5 | 5 |
| Madeira, Canary Islands, Bermuda, St Vincent and Bequia | 213 | 2.7 | 0 | 0 |

**Corrected on 24 December 2026.** Until then 86 cuts of tapes 90033, 90039, 90043, 90046 and 90065 (13 stretches, 25 codas) stood outside the decades, because the converted copy of the catalogue that we read has lost their dates. [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1684) pointed to the archive's original catalogue, `raw-source.csv`, which puts all 86 between 14 and 22 October 1990. They are now in the 1990s. The totals do not change. For the other 1,336 cuts the two catalogues give the same day.

**Three units.** The catalogue lists 1,422 sperm whale *cuts* and 1,421 have a file. Channels of one cut joined give 1,255 *moments*, the unit that was judged. Moments that share sound joined give the *different stretches* of the tables. "Codas" leaves out the unsure ones. Most have five clicks (136), then seven (38) and eight (28).

## Which cuts share sound

[recuts.py](watkins-table/pipeline/recuts.py) compares every pair of moments of a tape in three ways. None of them knows where codas are.

- **Tape times** name the pairs that should overlap and where.
- **Click times.** Five clicks in a row with the same proportions of gaps give a speed and a start. The straight map is then tested on all clicks of the shared part (10 ms) against 232 shifted maps. Of 1,919 pairs from different tapes, tried the same way, 5 pass.
- **Sound.** The wave form at equal speed, for cuts under 200 s, and the click level of up to five blocks at speeds 7% apart either way, which must fall on one line. No pair of long cuts from different tapes of one year does.

This links 318 pairs ([recuts.csv](watkins-table/recuts.csv)). Speeds differ by up to 1% on tapes 72009 and 95001 and by 4 to 7% on 84016 and 90046, which is why equal gaps within 5 ms did not find the copies. The tape times alone would mislead: cut `84016008` starts 41 s later inside `8401600B` than they say. Two marks are one coda if they lie within .35 s on the common clock, the rule used before for two windows of one cut. Of the 52 pairs of marks joined this way, 36 lie within .1 s.

All of this was written after the review, and its limits were set after seeing which pairs passed. Some overlaps named by tape times are not confirmed by sound. Most are on tapes 93584 and 93570, where the sound at the named place does not match, so these stay apart. The rest are under one second, except about two seconds between `9500100N` and `9500100Q` that hold no mark. Single-click cuts under half a second may still hide a few copies, which would lower the number of stretches but not of codas.

## How it was done

[The rule](watkins-table/RULE.md) was written before looking. **Its first finder failed its own controls**: it gave 9,339 candidates where the same gaps in shuffled order gave 11,734, and it found 2 to 16% of planted codas. It was dropped, and a [second rule](watkins-table/RULE2.md) was written before any picture was opened.

- **Short cuts** (under 15 s, 688 moments with three clicks or more): every one was judged by eye, whole.
- **Long cuts** (99 moments, 4.8 hours): a finder chose groups of four or more similar clicks, then the eye judged them. It accepted 397 groups where reshuffled clicks gave 75. The limits (four clicks, likeness .7) were chosen after seeing such counts, not before.
- **Under three clicks** (468 moments): not assessed. 60 were looked at as a check and one held a sure coda. The other 408 are not in the coda count, and nothing is said about them.

Panels had random numbers and were mixed with planted and backward ones. Labels were saved with checksums before the key and the notes were opened. A second reader saw every panel. [Who the readers were, their instructions and settings](watkins-table/READERS.md): both are Claude Opus 5.6, in separate sessions. The earlier reader 2 was the smaller Claude Haiku 5.5.

This was done cut by cut, before cuts that share sound were joined, so the numbers of moments, windows and panels in this section and in the first four rows below include repeats.

## What the controls say

| Check | Result |
| --- | --- |
| Planted codas, short cuts | Reader 1 marked 54 of 60, reader 2 55 of 60 (earlier, Haiku: 26) |
| Planted codas, long cuts | Reader 1 marked 30 of 40, reader 2 32 of 40 (earlier, Haiku: 7). The finder alone finds 15% at 18 dB and 34% at 24 dB |
| Short cuts whose note is silent | A sure coda in 6 of 593. Five of those six notes speak of a fast series of clicks |
| Long cuts, windows shown to the eye | Accepted in 221 of 331 where the note mentions codas, in 1 of 32 where it does not |
| Shape, each coda once | In long cuts `1+1+3` occurs 33 times and its mirror `3+1+1` twice. Chance groups would give equal numbers |
| The same sound judged twice, in two long cuts | 170 sure marks lie where another long cut has the same sound. In 110 cases the eye was shown that place in the other cut too, under another panel number, and marked a coda in 100. In the rest the finder had not chosen the place |
| Published timings by tape ([S28V](../SOURCES.md#s28v-caribbean-repertoires)) | Each coda once: 32 of 94 with measured gaps have a twin on the same tape with every gap within 10 ms, against 11.8 with equal numbers from other years (first version 35 of 102 against 13.4, after the reviews 33 of 95 against 12.9). Tape 84016 is the clearest: 8 of 9 against .2. 90007, 90008, 90009 and 94004 show no excess, so some gaps or groups there may be wrong |

**The clock.** For cuts with a file rate of 81,920, 40,960 or 30,000 Hz the catalogue length is 4/3 too long. Mains hum stands at 60, 120 and 180 Hz on the file's own clock, so the file is right. [#1680](https://github.com/DenisSergeevitch/whales2human/pull/1680) audited the Dominica headers independently.

## Where the public cuts run out

**75 of the 257 codas are on 15 tapes that S28V does not list**: 1961, 1962, 1972, 1975, 1985, one tape of 1987, five of 1993, one each of 1991, 1994 and 1995, and 90065. These would add the most if the owners shared them whole. Nobody was contacted.

| Tape | Why |
| --- | --- |
| 72009, August 1972 | 23 codas in 19 different minutes (first version: 49 in 29) |
| 61027 and 62031, 1961 and 1962 | The oldest codas here: 9 in under a minute |
| 93582 and 93584, April 1993, Dominica | 16 codas in under two minutes |
| 85005 and 85003, August 1985, Mediterranean | 5 codas in 12 public seconds of the first. Notes mention more in the second |
| 75010 and 75011, September 1975 | Notes mention codas on 75010 that no public cut contains |
| 87009, 1987, Canary Islands | Notes mention codas in nine cuts, none confirmed by us. The cuts are too short to judge |
| 90065, October 1990, Dominica | Notes mention codas in all seven moments. We are sure of two |

The other 182 come from tapes whose codas are already in S28V, and so mostly in [S19](../SOURCES.md#s19-idcall-watkins-and-balearic-codas) ([#1662](https://github.com/DenisSergeevitch/whales2human/pull/1662)). **Do not count them as new encounters.** [Tape by tape](watkins-table/published-tapes.txt).

## Limits

- **The two readers are the same AI model.** They agree well: of 339 sure marks on real panels by reader 1, reader 2 was sure of 312 and unsure of 21, and on whether a panel holds a sure coda they agree in 1,005 of 1,051 (kappa .89). That shows the marking can be repeated, not that it is right. Reader 2 was also sure of 49 marks that reader 1 was unsure of (35) or did not make (14). These are not counted.
- The smaller model agreed far less: sure of 28 of the 339 and unsure of 42. It also missed most planted codas, so its silence says little. No person has read the panels blind.
- 191 of the 257 codas are in long cuts, where up to about one accepted group in five could be chance (75 of 397), though the notes and the shapes suggest fewer. Missed codas pull the other way. This is why "at least" and "floor" were taken out.
- Notes mention codas for 82 stretches where we are not sure of any. Some notes describe a whole session, 29 of these have fewer than three clicks we could detect.
- Long-cut windows were centred on the finder's group, so the reader knew where to look. Reader 1 had read that tape 75011 was noted for codas, and changed five early labels from unsure to sure after seeing more panels, before the key was opened.
- Click counts are by eye, right in 61 of the 84 planted codas found. Gaps and rhythm are given only for long cuts, where the finder measured them. Measuring short cuts by program failed on planted codas.

## Terms

The archive allows personal and academic use with credit and forbids reposting. Listed here are our own counts and times by cut number. No sound, no pictures, no notes and no catalogue rows are included.
