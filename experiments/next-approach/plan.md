# Plan: does a whale set off towards another one sooner just after a coda than a little later?

Fixed on 22 December 2026, before anyone in this project had opened any of the logs it asks for. On 23 December, also before that, the check of a yes was changed twice and got its program, and the table of codes, the rule for several logs and the list of [days to leave out](#which-logs) were added. @lemonleks with omp (Claude Opus 5.6). Program: [next_approach.py](next_approach.py). Parent tracks: [T01](../../theories/current/dive-intention.md) and [T-1080](../../theories/current/adult-coda-approach.md).

## Question

No whale in view is approaching or touching another. A coda sounds. Does an **approach** begin more often in the first 10 seconds after it than in the 10 seconds after that? We expect more. An approach is a change of course by which a whale closes in on another, as [Berkenbaum's thesis](https://matheo.uliege.be/handle/2268.2/12623) defines it.

If a coda leads to the next move, the effect should be fresh. If whales are simply in a lively mood, a coda 15 seconds old goes with an approach almost as often as one 5 seconds old.

The idea that codas may be calls for contact is not ours. [Adam and colleagues](https://doi.org/10.48465/fa.2020.1088) suggested it in 2020 from the number of codas per behaviour.

## Which logs

Films with their own sound, on which approaches, touches and codas are noted with start times:

- **Mauritius, 2017 to 2019** ([S147M](../../SOURCES.md#s147m-mauritius)). The thesis covers 224 films on 72 days, 5 h 20 min, with 464 codas. Adam and colleagues took 1,810 behaviours and 1,324 codas from a collection of 25 h 33 min of 2017 and 2018. They do not say how much of it was coded. A [poster of 2018](https://www.longitude181.org/pdf/Poster_preliminary_etho-acoustic_study_DCLDE_2018.pdf) by the same team had coded 6 hours. We asked for a log on 22 December ([#26](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7963319074)).
- **Galápagos, 2023**, drone films of the Dalhousie team, the season listed in [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575). We asked for start times on 22 December.
- **Azores, 2021 and 2022**, drone films over [whales that carried a tag](https://doi.org/10.1002/ece3.72472). The tag would give the codas. We asked for start times on 23 December.

**A log counts only if codas were noted through whole films.** The 2020 paper took its codas "during these behaviours". If nobody listened in between, those stretches belong in `blind.csv`. If they cannot be told apart, that log is not scored. If we get two logs of the same films, the larger one that meets this condition is scored and the other is not.

**Seen beforehand.** The totals above, the number of codas per kind of behaviour, the usual order in the 2020 paper (two whales approach, touch, then swim together or part), the thesis table of coda types against the behaviour at the same moment, and the poster's shares: 12% of codas while the distance between whales was shrinking, 47% during contact, 3% while it grew, 38% without contact. No times, and nothing on what follows a coda.

Earlier work here has also read tables from these seasons. None of them can show what a whale did after a coda, so their days stay:

- Mauritius: start, length and posture of 113 nursing films on 47 days of 2017 to 2019 ([Sarano and colleagues, Table S1](https://doi.org/10.26451/abc.10.02.02.2023), used in [T-544](../../theories/current/nursery-mew.md)). No codas and no approaches.
- Mauritius, 1 April 2019: three single clicks in one film ([T-249](../../theories/failed/juvenile-voice.md)). No codas and no approaches.
- Galápagos, 2023: the [public codas](../../SOURCES.md#s03-galapagos-codas) of that season, with dates but no time of day. No approaches.
- Azores, 2021: clicks and depths of tagged whales ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). No codas and no approaches are marked.

**Left out.** Days of which earlier work here has read a scene with codas or an approach:

- Mauritius, 26 March 2019 ([T-1133](../../theories/failed/long-partner.md), the order of codas in one recording), 27 March 2019 ([T-1080](../../theories/current/adult-coda-approach.md), a diary entry on an approach with codas) and 5 April 2019 ([T-544](../../theories/current/nursery-mew.md), a diary entry on nursing with codas, in which a third whale arrives).
- The three open scenes of [S117A](../../SOURCES.md#s117a-azores-audit), read in [T-113](../../theories/failed/gudbk.md): Azores, 12 August 2020 and 28 July 2022, and Balearic Islands, 19 August 2022.

For logs of other places or seasons, such a list is written before any times are read. **The holder takes these days out of all files before running the program.** In the table of counts the days are only numbered, so nobody can remove them later.

## What is counted

Time runs in whole seconds from the start of the film, rounded down.

**Which of their codes count** is fixed here from the published lists, so that nobody chooses after seeing a log. Both lists are open: [thesis](https://matheo.uliege.be/bitstream/2268.2/12623/4/L.%20Berkenbaum%20-%20Me%cc%81moire%20Ulg%202020-2021.pdf#page=27), PDF pages 27 to 31, and [2020 paper](https://www.unoceandevie.com/wp-content/uploads/2025/04/6-Studyofbehavioursandemittedcodasduringsperm.pdf#page=2), page 2.

| Here | Thesis, Tables 4 and 5 | 2020 paper |
| --- | --- | --- |
| Approach | *Approche* | Approach |
| Touch | the 13 codes of the class *Contact* | Haptic |
| Coda | *Coda* | coda |
| Unclear stretch | sounds noted as *non identifiable* or *cacophonie* | the same, if noted |
| Not used | *Nage accompagnée*, *Exploration*, *Rotation*, *Sexe sorti*, other sounds | Moving away, Active swimming, Rest, Others |

A combined code such as *Approche.Vrille* counts for each of its parts. For any other log, such a table is written from its code list before any times are read.

- **Move.** An approach or a touch, from its start up to, but not including, its stop, and at least one second. Without a stop it lasts one second. A move that begins while another is under way is not a new one, but time counts as under way until the last of them stops. If both kinds begin in the same second, that is an approach, and it lasts until the later stop.
- **Start.** What is a new approach is decided from the noted times. The count is then made twice. In the main count, every start is placed 3 seconds earlier, because a log may note it late, but not before the last move stopped. Those seconds then count as under way. In the second count, starts stay as noted. Touches always stay as noted.
- **Used second.** No move is under way, unless an approach starts right then. The last move stopped at least 3 seconds earlier, counted back from this second. The second is at least 20 s into the film. Sound and picture were clear in it and in the 20 seconds before. Both end seconds of an unclear stretch belong to it.
- **Fresh coda.** A coda started 1 to 10 seconds earlier, and none 11 to 20 seconds earlier, whoever made it.
- **Older coda.** The other way round. Seconds with both or with neither are not compared.
- **Classes.** Seconds are compared only within the same class of time since the last move stopped: none yet in this film, 3 to 15 s, 16 to 45 s, more than 45 s. All films are taken together.
- **Result.** In each class, T1 and T0 are the seconds with a fresh and an older coda, and a and b are the starts in them. The result is Σ a·T0/(T1+T0) divided by Σ b·T1/(T1+T0), with 0.25 added to each sum.
- **Range.** As many filming days as there are, with or without starts, are drawn with replacement, 2,000 times. The middle 95% of the results is the range. The day is the unit, because films of one day show the same whales.
- **Enough to compare.** In each class, share out all starts a+b in proportion to T1 and T0, and add up over the classes. Both sums must reach 15, and at least 8 days must hold a start in the compared seconds. This is checked for each of the two counts.

A film listed twice, an unknown film, or a time outside its film stops the program. All years are scored together, because nothing is tuned on them. Each year is also run alone, on its own rows, for information only.

## Verdict

- **Yes:** in the main count there is enough to compare, and the whole range is above 1.3. A yes counts only after the check below.
- **No:** otherwise, if in both counts there is enough to compare and the whole range is below 1.5. A response within 3 seconds shows mainly in the second count, so it is hardly ever called no by mistake.
- **Cannot tell:** anything else.

**Check of a yes.** Someone who does not hear the sound looks at 30 approaches, drawn at random from the compared ones, and notes the second in which the change of course began. Only then are the codas laid beside it. An approach is doubtful if it counted as following a fresh coda, but none of its fresh codas came at least 2 seconds before that one. It is also doubtful if it counted with a fresh coda and cannot be seen to begin, for example because the whale comes into view already on its way. If more than 3 of the 30 are doubtful, the yes becomes "cannot tell". Three in 30 would lift a result of 1 only to about 1.2. That holds if there are about as many seconds after a fresh coda as after an older one, as in all our made-up logs (0.8 to 1.0 times as many). We publish how far the 30 noted starts were off, for fresh and older codas apart.

[check_yes.py](check_yes.py) does this where the films are. It draws the 30 and shows film and place, but neither the noted start nor the kind of coda. The verdict comes after the last answer. If the yes came from several logs together, the 30 are shared out among them at random.

## What the rule says on made-up logs

500 made-up logs per case ([output](simulation.txt)). Each cell covers logs in which approaches begin in 5% or in 10% of 10-second windows. All logs of a size hold about as many codas as the real one. These are the situations we thought of, not all that can happen.

| | Thesis log | 2020 log, if all film was coded | 2020 log, if about 8 h were coded |
| --- | ---: | ---: | ---: |
| **Codas have no effect, and the rule says yes** | | | |
| Nothing links codas and moves | 0% | 0% | 0% |
| Lively half minutes: codas and moves 3 or 5 times commoner | 0% | 0–2% | 1–3% |
| Lively half minutes: codas 10 times, moves 3 times commoner | 0% | 1–3% | 0–2% |
| The same in quarter minutes | 0–1% | 3% | 2–6% |
| Codas 4 times commoner during touch, or codas and moves 3 times commoner for 15 s after a move | 0% | 0–1% | 0% |
| Codas 4 times commoner on approach, noted up to 4 s late, whales try again | 0% | 0% | 0–1% |
| The same, in lively half minutes with codas and moves 3 times commoner | 0% | 1–2% | 2–3% |
| Codas 4 times commoner on approach, noted up to 10 s late | 0–7% | 15–20% | 7–18% |
| Something else draws a coda and, 6 to 9 s later, an approach | 7–9% | 48–93% | 3–11% |
| **A coda raises the rate of new approaches for 10 s, and the rule says yes** | | | |
| Doubles it | 1–13% | 17–27% | 9–12% |
| Doubles it, and codas are commoner on approach or in lively spells | 0–24% | 39–61% | 21–37% |
| Triples it | 16–41% | 75–92% | 38–52% |
| Triples it, but only for 3 s | 0% | 0% | 0–1% |

**Two cases fake a yes.** An outside prompt cannot be told apart from an effect on these films. It is the first limit below. Late notes are what the check of a yes is for ([program](late_check.py), [output](late_check.txt)). In the worst case we tried, one approach in six begins in the same second as a coda and is noted 4 seconds late. Up to 98% of such logs give a yes although no coda does anything. After the check at most 3% do. That holds for a viewer who is right, up to a second off, or always a second late. The case with notes up to 10 s late drops to 0%.

**The check has a price and three weak spots.** If starts are noted 0 to 4 s late, real effects lose at most 4 points with a viewer who is right, and at most 6 with one who is up to a second off. If every start is noted 4 s late, they lose up to 36.

- A viewer who always sees a turn begin 2 seconds late lets all of those false yeses through.
- Beginnings that cannot be seen cost real yeses. With starts noted 0 to 4 s late, a tripling keeps 52 to 65% of its yeses if one beginning in ten cannot be seen, and 18 to 27% if one in five cannot.
- The check trusts the viewer. The stretch of film shown begins after the last noted move, so that the first approach in it is the one meant. Its length says a little about the kind of coda: in made-up logs with a strong effect, a guess from it was right in 58%, averaged over both kinds, against 50% by chance. The draw is fixed, so that nobody can draw again until a yes passes. Whoever wants to cheat could work out the noted starts from it.

**Small logs stay open.** The thesis log alone will most likely end in "cannot tell". The 2020 log can settle a tripling if all its film was coded.

**Five times the film** (100 logs per case, [output](simulation-5x.txt)) finds a plain doubling in 69 to 81% if all film of the 2020 paper was coded, but only in 33 to 47% if about 8 hours of it were. It also makes wrong yeses more likely. In the ordinary cases they rise from at most 6% to at most 11%, highest in lively quarter minutes. The two cases above then fake a yes in 48 to 100% if all film was coded, before the check.

A real doubling shows up as a result of about 1.5 to 1.6 in the main count, because placing starts earlier blurs the line between fresh and older codas.

**A no is seldom wrong in these logs.** A real effect is called "no" in at most 1% of them. The third limit below is a way to get a wrong one. If nothing links codas and moves, the rule says no in 0 to 50% of logs, more often in larger ones, and otherwise "cannot tell".

Real logs will do worse, because the made-up ones assume that every coda was heard. The thesis could not tell the sounds apart during 30% of the time in which whales interacted. Those stretches belong in `blind.csv`.

## What was changed before any of these logs was seen

The first version, at [commit a57ed10](https://github.com/DenisSergeevitch/whales2human/blob/a57ed102b9a615d080b42ef9fe624d55f03e076d/experiments/next-touch/plan.md), asked whether a **touch** begins sooner after a coda. Made-up logs showed that it could not answer the question ([program and output](https://github.com/DenisSergeevitch/whales2human/tree/fa766d6587cc7725a40a42c7353665965895e398/experiments/next-touch)):

- Whales may call more while they close in. The touch then follows a coda although no coda does anything. With calls four times commoner on approach, the first version said yes in 100% of such logs.
- If a coda really doubles new approaches, the touch comes too late for the 10 seconds. The first version then said no in 55 to 99% of logs.

So the event is now the start of the approach. Shorter trial runs on made-up logs, not kept here, settled the rest: starts are placed 3 seconds earlier, and fresh codas are compared with older ones. The first version compared the log with copies of itself in which codas were moved in time. That hid real effects whenever calls and moves were livelier just after a touch. [T-1674](../../tools/null-bench.md) by @yesetsissenov describes other traps of comparisons with moved calls.

Another model (GPT-6.2 in omp) then tried to break the new rule. A log without any older coda had come out as "no", and so had responses within 3 seconds. That led to the second count and to the present form of "enough to compare". It also showed that late notes and an outside prompt can fake a yes. That led to the check of a yes and to the first limit below.

The check of a yes first asked for starts noted over 4 seconds late. @abarsegov [showed](https://github.com/abarsegov/whales2human/blob/2598826dca99c4fddfd2b67c77d5e8ace6873152/experiments/approach-audit.md) that a delay of exactly 4 seconds passes it, and is enough to turn a coda in the same second into a fresh one. In his replay no coda did anything, one approach in six began together with a coda, and all were noted 4 seconds late. The rule then said yes in 199 of 200 logs. Asking for 4 seconds or more stops that too, but throws out most real yeses: with a tripling and notes up to 4 s late, 5% are left of 99%. So the check then asked whether the coda came before the second of the turn. He had suggested counting that.

That wording, merged in [#1711](https://github.com/DenisSergeevitch/whales2human/pull/1711), had a gap too. We tried the program for the check with viewers who are a second off. One who always sees a turn begin a second late let all of those false yeses through, up to 98%. Nobody can see a turn before it begins, so late is the likely side. That is why a coda in the second before the turn no longer counts as before it. In trial runs, not kept here, we also took the doubtful approaches out and asked if the yes still holds, instead of allowing three. That was better when many beginnings cannot be seen, worse for a doubling, and it let up to 6% of the false yeses through. So the three stay.

## Independent recount

Another model (GPT-6.2 in omp) wrote [recount.py](recount.py) from this plan up to the verdict, without opening the program. Both counted three made-up logs. The answer is yes in one and no in another. The third has decimals, missing stops, overlapping and touching moves, unclear stretches, very short films and moves that end with the film. All counts and verdicts agree, and both results agree to four decimals.

It also rebuilt the check of a yes from the text above alone ([program and logs](https://github.com/lemonleks/whales2human/tree/8dc77315ad0c750c55c29d48aa151b33d48d164b)). In three made-up logs, all 90 approaches got the same kind of coda and the same seconds, and the verdicts agree. One yes stands, two fall. Then it tried three times to break the program. Most of what it found is fixed, such as results laid to the wrong log, and times with a decimal comma. The rest stands above, among the weak spots.

## What a holder would send back

Holders can run the program themselves, once the [days to leave out](#which-logs) are gone from their files. It prints counts per day, two results with their ranges, and the verdict. With `--counts` it also writes one small table: the seconds and starts of every filming day and class, for both counts. The days in it are numbered, so it gives no dates, no times and no film names. That table is all we need, also for putting logs together (`--together`). The self-test checks that this gives the same answer as putting the films themselves together.

After a yes, one step has to happen where the films are: the check of 30 approaches, with [check_yes.py](check_yes.py). Its result table has one row per approach: the kind of coda, how late the start was noted, and how long before the turn the first fresh coda came. A mark ties it to the counts of the same log. It holds no film names, dates or times.

## Several logs

Each log is scored once on its own. When another one arrives, it is scored alone and then once together with all earlier ones, whatever they said. Films and days of different logs are kept apart by their names. The joint run is then the answer, and the single runs stand beside it. A yes from it needs the same check.

This makes small logs useful. Three made-up logs of thesis size arrive one after another ([program](pooled.py), [output](pooled.txt)). The first alone finds a tripling in 38%, all three together in 83%. In the ordinary cases, a yes at any of the three steps is wrong in at most 5%. The maintainer's own simulator gave up to 6% in 1,000 runs per case ([review](https://github.com/DenisSergeevitch/whales2human/pull/1855#pullrequestreview-6472864932)).

## Limits and stop rule

- **Something that draws both a coda and an approach fakes a yes**, for example a whale coming into view. The coda then still forecasts the approach, but it changes nothing.
- The films do not show who called. The approaching whale may have called itself.
- A no does not rule out approaches that the log records only as touches.
- Divers were in the water, and cameras follow the action.
- Without start times of approaches there is no test. A log with touches alone gives "cannot tell".
- After a no or a "cannot tell", no other rule is tried on the same films.
