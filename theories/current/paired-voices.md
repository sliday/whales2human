# T01 · Did a second whale answer during a joint descent?

**We found 17 matching openings on two tags. Only one departure had a clear difference in role labels.**
Both tables credited the same wearer again 4.75 seconds later.
We could not verify a reply.

We started with pressure records, including departures without a marked call.
[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/14) identified a shared opening in this sample.
We knew about the five paired departures before the [plan](../../experiments/voices-plan.md).
We asked how many fast marks represented two views of one event and whether the next start reversed roles.

## Count the departures

We used [87 exits](../../experiments/departure-events.csv) from the top 10 m on 12 [S06 tags](../../SOURCES.md#s06-depth-and-posture).
Of these, 39 lacked an aligned partner. One lacked a complete pressure window on the other tag.
Ten of the remaining 47 exits formed five pairs within 60 seconds.
We obtained the same pairs within 120 seconds. We called the other 37 exits isolated.
An isolated exit means the other tag lacked a qualifying departure in that window.

We compared one minute from the later exit on a shared clock.
For an isolated exit we started at that exit.
We required pressure coverage from 60 seconds before to 70 seconds after.
We measured fast openings at click five, under 500 ms after click one.

| Date | Tags | Exit samples | Fast marks per tag | Matching openings | Wearer credits |
| --- | --- | --- | ---: | ---: | --- |
| 2014-04-29 | sw119a and b | 44024, 25414 | 8 | 8 | Both |
| 2015-03-31 | sw090a and b | 57648, 43114 | 0 | 0 | None to assess |
| 2015-03-31 | sw090a and b | 213115, 198608 | 6 | 5 | Only b |
| 2015-03-31 | sw090a and b | 297791, 283293 | 0 | 0 | None to assess |
| 2015-03-31 | sw090a and b | 335959, 321462 | 4 | 4 | Neither |

We found matches on three of five paired departures and zero of 37 isolated departures.
One isolated exit on `sw078a` had two fast marks without companion matches.
Using only windows between [clock anchors](dive-visibility.md#did-another-tag-pick-up-a-missing-call)
leaves two of four paired and zero of four isolated, all on 31 March.
The April comparison required extrapolation beyond the anchors.
Without 31 March we have one paired departure. These counts cannot establish a general coordination signal.

## One emission or two?

We required a unique match within half a second after alignment.
Each of the four opening gaps had to differ by less than 2 ms.
Shifting the second clock by one through ten seconds in either direction gave zero matches.
Moving both window boundaries two seconds earlier gave 16 matches.
Moving them two seconds later gave 18. The same three paired departures had matches.

[S01](../../SOURCES.md#s01-dominica-dialogues) and [S22](../../SOURCES.md#s22-retagged-dominica-codas)
each gave 17 matches among 18 fast openings on each recorder.
All 17 in S01 also agreed on click count and all gaps. In S22, 16 did.
S22 rows 2260 and 2555 have nine and ten clicks. The unmatched S01 rows
2188 and 2476 differ by 3.25 ms in the first gap.

The matches support two views of one opening. We lack independent locations,
echo separation and direct paths to either ear. Disputed double credits
cannot establish two callers. See the [pulse check](https://github.com/DenisSergeevitch/whales2human/pull/71)
and [other paired annotations](https://github.com/DenisSergeevitch/whales2human/pull/98).

## The one possible exchange

We required wearer credit on one tag and explicit nonwearer credit on the other.
We used the first such match per event. Five matches on one date met this condition.
The other 12 had either double or absent wearer credits.

| Observation | sw090a | sw090b |
| --- | ---: | ---: |
| First S01 row | 2184 | 2472 |
| Prior descent speed | 0.974 m/s | 0.860 m/s |
| Next S01 row | 2185 | 2473 |
| Delay from fifth click | 4.74920 s | 4.74923 s |
| S22 rows | 2150, 2151 | 2438, 2439 |

Both whales were moving down before click one. The next starts within eight seconds
agreed on all nine clicks. We found no competing start during either opening.
Both tables credited the wearer of `sw090b` on both calls. The window shifts preserved this result.

We did not observe a change of caller under this rule. Missing marks cannot establish silence.
The [identity test](../failed/caller-identification.md) also rules out using these timing profiles to resolve disputed labels.
For a stronger test, use independent source locations and continuous audio on new dates.
Compare the partner's next action against its own pace and movement before the first arrival.

[Reproduction](../../experiments/README.md#paired-voices) · [Original question](dive-intention.md) · [Sources](../../SOURCES.md)
