# T-2639 · Whether a fast call goes with diving in the Pacific stays open (undecided)

24 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#2639](https://github.com/DenisSergeevitch/whales2human/pull/2639) · [Plan and its dated notes](../../experiments/pacific-fast-start/plan.md) · [Replay](../../experiments/README.md#fast-calls-and-diving-in-the-pacific)

**Undecided, leaning to no.** Off Dominica a call that starts fast comes from a whale on its way down. In the Pacific, heard from the seabed, we do not see this: in the minute after the call the caller went down after **1 of 18** fast calls and **5 of 42** slower ones (4 of 42 after a [correction](#one-counted-dive-was-probably-a-rise) that the review found). By the plan that means the clue does not carry over. But our method had a hole: it could take a whale near the surface for a deep one, and a rising one for a sinking one. A second test, made for whales near the surface, saw 1 of about 63 fast callers and 2 of about 76 slower ones go down. Both totals are estimates from a few pictures. This is far too thin to say no, and the plan asks for a no from both.

[W02](../../discoveries/dive.md) says: a caller whose first five clicks take less than half a second goes on a long dive. Such calls are made on the way down ([T-1947](way-down.md)), and the tie held on two more dates ([T-2054](fast-call-deeper.md)). All of that is one population with tags. Here are other whales in another ocean, without tags: [NOAA's recorders](../../SOURCES.md#spipan-pacific-islands-seabed-recordings) on the seabed from Saipan to Hawaii and the equator, 2005 to 2019, 75 deployments and 175,579 hours. Two contributions had counted a few click groups that a detector found at the Hawaii one ([T-2176](../../experiments/openwhale-click-coda-fastscan/README.md), [T-1427](weber-openwhale-audit.md)). Nobody had asked these recorders for a direction.

## Result

One vote of each kind per encounter. "Goes down" means in the minute after the call.

| | After a fast start | After a slower start | Ratio, 95% limits |
| --- | ---: | ---: | ---: |
| **First test**, callers whose echo we can follow | **1 of 18 go down** (6%) | **5 of 42** (12%) | 0.5 (0.1 to 2.7) |
| only calls that look like a sperm whale's | 0 of 13 | 1 of 21 | |
| *corrected after the count: one slower caller was [probably coming up](#one-counted-dive-was-probably-a-rise)* | *1 of 18* | *4 of 42* | *0.6 (0.1 to 3.5)* |
| *only calls that look like a sperm whale's* | *0 of 13* | *0 of 21* | |
| **Second test**, callers the first reader could not follow, only calls that look like a sperm whale's | **1 of about 63 seen going down** (1.6%, total estimated) | **2 of about 76** (2.6%, total estimated) | 0.6 (0.03 to 10) |
| all calls | 2 of 298 | 7 of 257 | 0.2 (0.1 to 1.0) |
| *For comparison: calls made on the way down on the tags off Dominica (T-1947)* | *98% of 281* | *17% of 574* | *5.8* |

- **First test: does not carry over.** The rule was an upper limit under 67% for the fast callers, even with 1.4 times as many dives as we saw. It is 33%.
- **One of its five dives is probably none.** The only clear call among them comes from a whale on its way up. The review found this in the sound, after the count. So the planned 5 of 42 and 1 of 21 stay, and the corrected counts stand below them. The rule gives the same answer for both.
- **Second test: undecided.** The rule was an upper limit of the ratio under 5.8 after a margin of 1.3 for dives that are harder to see after fast calls. The plan's formula gives 4.5, or 5.9 with the margin. But it takes the 63 and 76 as known, and they are estimates. The reader saw only 15 of 555 callers move at all, up or down. We looked at the pictures of all 15 and of 15 others drawn by lot, found 1 clear call among 5 and 3 among 10, and scaled up. The true totals could be 11 to 186 and 27 to 149. With that in them the limits are 0.03 to 10. The review of this page found that we had left it out.
- **Most fast callers in the first test keep their level:** 13 of 18, 4 come up. Of the slower ones 35 of 42 keep it and 2 come up. We had bet on "level" for more than half of the fast ones. The lower limit is 47%, so that bet narrowly fails.

![Top: the echo delay over 75 minutes at Ladd Seamount, with calls marked. Middle: change of the delay after the first call of each kind in every encounter. Bottom: the ratio in both tests beside that on the tags](../../experiments/pacific-fast-start/figure.png)

*Top: practice recording at Ladd Seamount. Each blue mark is an echo, and the delay is longer for a deeper whale. Middle: the planned count. One of the two slower callers at +0.3 is the one that was probably coming up. Every caller with its line: [first test](../../experiments/pacific-fast-start/callers.png), [second test](../../experiments/pacific-fast-start/second-callers.png).*

## How a microphone on the seabed can tell

It hears each click twice, straight and off the sea surface, and the second comes later the deeper the whale is. If the caller goes down, the delay grows from click to click. We follow it from 3 to 60 s after each call and say "goes down" when it grows by 0.3 ms or more each second, which is 0.22 m/s for a whale straight above.

- **It sees real dives.** In ordinary clicking, at delays from 100 to 600 ms, 48 minutes show a steep way down (1 ms/s or more) and 7 a steep way up.
- **The lines are nearly all echoes off the surface.** At 47 recorders the water is shallow enough to check. There 5% of the strong lines (195 of 3,800) come later than such an echo can, though 27% of the delays we search are that late. Two recorders off Saipan give 126 of the 195, and 91 of these sit on a steady beat of 133 or 40 ms: a machine.
- **Noise rarely makes a line.** No echo comes before its click. The same search backwards in time gives 13 lines against 121.
- **The reading is right when there is one.** We hid 5,320 calls with a made-up line in real noise from four places. The reader found 1,017 of them, every one within 0.2 ms/s of the truth ([output](../../experiments/pacific-fast-start/planted.txt)).
- **It misses most.** 84,779 groups of clicks had the rhythm of a call, 34,286 of them with another call within two minutes. 224 passed the checks for a sperm whale and showed some line, and 113 had a minute that could be read.

## The hole, and the second test

A late echo need not mean a deep whale. A click can also go down first, off the seabed, up to the surface and back down. This second bounce misleads both ways. When a whale sinks from near the surface, the second bounce keeps its delay or comes a little sooner, so the whale seems to stay or to rise. When a whale comes up, it can come later and later, so the whale seems to sink. We thought of the first case only after the count, and the review found the second. Nine of the 18 fast callers have an echo later than 300 ms.

So we wrote a [second reader](../../experiments/pacific-fast-start/surface.py) for whales near the surface and published its plan. Then it read 28,512 calls that nobody had looked at. It takes echoes from 8 to 200 ms, removes all that stands still, and follows only what moves. It misses many dives. In the sound of real calls it finds at least nine of ten made-up dives if the echo is 10 dB below the click, a third at 18 dB and a tenth at 22 dB ([output](../../experiments/pacific-fast-start/surface_planted.txt)). Most real echoes are 12 to 24 dB down. That is why only the ratio counts there, and why it saw so little.

**Afterwards we found a way to close most of the hole**, without a vote. The microphone hangs about 10 m above the seabed, so the click also comes back from below, about 13 ms later for a whale straight above and sooner for one that stands lower. That gives the angle, and angle and delay together give the depth ([angle.py](../../experiments/pacific-fast-start/angle.py)). At Pearl and Hermes on 10 May 2019 the seabed answers after 12.3 ms and the surface after 1,080 ms. This fast caller was 820 m deep and stayed level. The second bounce of a whale at the surface would come after 1,430 ms. Three of the nine late fast callers are deep: two by their angle, one because its delay falls so fast that a whale at the surface would have to swim 2.6 m/s. In none of the nine does the second reader see a sinking echo near the surface. An echo within 300 ms is safer, because a second bounce comes that early only from a whale at the surface 3 km away or more (at Cross Seamount 1.4 km). **With only the deep and the early ones the first test gives 1 of 12 against 5 of 34, and its rule still says no.** We chose this way after we knew the count, so it does not change the verdict.

### One counted dive was probably a rise

At Pearl and Hermes on 6 July 2016 (`PHR_B_09_160706_073000`, 218.9 s) we had followed an echo 992 ms after the click that came 0.3 ms later every second. The same clicks have a louder echo after 233 ms, and that one comes 0.3 ms sooner every second. Together they fit one whale, 420 m deep and 2.8 km away, that comes up at 0.6 m/s. Our reader had left out the louder echo, because it takes everything nearly as loud as the click for another click. The second program follows the same rule and made the same mistake.

![Delay of the echoes against time around the call. The echo off the surface near 233 ms comes sooner and sooner, the second bounce near 992 ms later and later](../../experiments/pacific-fast-start/rising-caller.png)

**No other vote turns round.** 23 of the 60 votes have an echo later than 300 ms, nine after fast starts and 14 after slower ones. We searched all of them for an earlier echo, from 30 ms up to the counted delay, and left nothing out ([program](../../experiments/pacific-fast-start/earlier.py), [every call](../../experiments/pacific-fast-start/earlier.csv), [output](../../experiments/pacific-fast-start/earlier.txt)):

- **14 show none.** Around one of them, a fast caller off Saipan, other clicks have an echo near 194 ms. The call's own clicks do not show it, and it rises like the counted one.
- **Two show one.** One is the caller above. The other has a line at 30 ms that stands still, where a layer under the seabed can answer. By neither of its echoes does it go down.
- **In three the counted delay is no echo at all.** It is a multiple of a steady beat of 78 or 131 ms, most likely a machine. They are two fast callers and a slower one, all counted as level.
- **Four stand amid a beat of 50 to 181 ms**, in which an earlier echo could hide.

A faint first echo can still be missed. Of made-up ones the search finds 86% if they are 10 dB weaker than the click, 55% at 14 dB and 17% at 18 dB, and the call's own clicks confirm 67%, 31% and 10%.

Without all calls on or amid a beat the first test gives 1 of 14 against 4 of 37, and its rule still says no ([counts](../../experiments/pacific-fast-start/afterwards.txt)).

## What else could explain it

- **Dives after fast calls may be harder to see.** A whale that points its nose down sends less sound to the surface. But on the tags 98% of the fast callers are on their way down. Even if our reader found such a caller ten times less often than a level one, 83% of the fast callers it reads would go down. We found 1 of 18.
- **We may follow another whale.** The line must begin at an echo of the call's own clicks, but a companion at the same depth passes that. If the caller leaves and the others stay, theirs can be the stronger line. With any sinking line counted that comes close to the best one, the first test gives 7 of 18 against 16 of 42, again no tie.
- **They may be other calls.** Off Dominica most fast calls are one type, five even clicks (5R1). Of the 13 clear fast calls in the first test four are nearly like it, and none of these callers goes down. The other nine have 6 to 9 clicks, most with gaps that grow towards the end. In [the Azores](https://doi.org/10.1121/1.4949478) one of five tagged whales made its regular calls of five clicks mostly on the way down, one when it reached the surface, and three showed no tie.
- **Some level lines may be no surface echo.** Four of the 18 fast callers have an echo at 30 to 42 ms, where a layer under the seabed can answer. Two more sit on a [machine's beat](#one-counted-dive-was-probably-a-rise). With echoes after 60 ms alone it is 1 of 14 against 4 of 33.

## What it means and what it does not

- **The clue is not shown to hold outside Dominica.** The check *transferred* is not passed, and no discovery changes.
- **By the first test a tie as strong as on the tags is unlikely.** The second cannot exclude it. Fast callers may go down up to 2.7 times as often as slower ones by the first test (3.5 with the correction), and up to about 10 times by the second.
- **It takes nothing from the tags.** W02, T-1947 and T-2054 stand for the whales of Dominica.
- **This is not W02's outcome.** W02 asks how long the caller stays away. We follow a caller for a minute, not for twenty.
- We did not sort callers by clan or sex, and nothing here is about a listener.

## Of use to others

![A minute each of a sperm whale, a humpback, a machine and an unknown source, all listed as calls by the detector](../../experiments/pacific-fast-start/false-whales.png)

- **Humpbacks make calls that pass for a sperm whale's.** Their song has trains of 5 to 13 pulses, 70 to 250 ms apart, with sound up to 5 kHz when the singer is close. On a picture of the call alone we took 15 of them for clear calls. The minute around gives them away, because cries and grunts come every few seconds. Of the 54 calls that would have voted at that point, 26 stood amid song, all between 26 December and 17 March ([judged pictures](../../experiments/pacific-fast-start/judged.csv)). Counting tones around a call finds them without an eye. Whoever looks for sperm whale calls where humpbacks winter should do this first.
- **Other false whales.** A machine at Saipan knocks five times every 2.25 s. Moorings knock and strum at Cross Seamount, Wake, Pearl and Hermes and Kauai. Off Tinian there are trains of ten or more pulses that fade above 3 kHz, from a source we do not know. The [five checks](../../experiments/pacific-fast-start/beat.py) are ready for others to use. But they pass a beat shorter than a second, and we met 40, 78 and 133 ms off Saipan. Such a beat makes lines that look like an echo. It gives itself away by a second line at twice the delay and by lines before the click.
- **On a seabed recorder the second pulse of a click may be the seabed.** It comes 6 to 13 ms after the first and looks like the head of a 13 to 17 m male. At Ladd Seamount the spacing drifted from 9.3 to 7.6 ms within a quarter of an hour, which no head can do ([readings](../../experiments/pacific-fast-start/seabed-echo.csv)). Before reading body size at such a recorder, check that the spacing stays put. [T-2222](adeon-wideband-ipi.md) names the same rival.

## How it was checked

- **Two programs.** The second was written from the words of the plan and shares no code with the first. It gives 1 of 17 and 4 of 38. On the 50 calls that vote in both, the answer is the same ([comparison](../../experiments/pacific-fast-start/compare.txt)).
- **Where the bins begin.** The plan did not say, and T-2054 turned on such a choice. With ten starts 0.2 ms apart the fast callers give 1 or 2 of 15 to 20, the slower ones 4 to 6 of 39 to 43, and the verdict is the same every time ([output](../../experiments/pacific-fast-start/grid.txt)).
- **Blind looks.** Before each count the agent judged a picture of every call that votes (first test), or of 30 (second), without seeing its direction, its place or its kind: 34 of 60 and 10 of 30 look like a sperm whale's call. The eye read the same way as the program in 44 of the 46 cases where it could tell.
- **For others to check.** The review of this page counted both tests again from the tables and got the same numbers. Then it read votes in the sound with a reader of its own. Six fast callers of the first test stay level there too, and the clear fast caller of the second goes down there too. Of the six callers that we have going down, five do. Two of these are close to the limit of 0.3 ms/s: it reads 0.1 to 0.2 for the only fast one and 0.2 to 0.3 for one off Saipan. The sixth is the caller that was probably coming up. [votes.csv](../../experiments/pacific-fast-start/votes.csv) lists all 60 votes of the first test and the 30 calls behind the second, with recording, second, delay and SHA-256.
- **Other limits, and each place by itself,** are in [score.txt](../../experiments/pacific-fast-start/score.txt) and [surface_score.txt](../../experiments/pacific-fast-start/surface_score.txt). In none of these counts do fast callers go down significantly more often (lowest p .25). Checks that we thought of after the count are in [afterwards.txt](../../experiments/pacific-fast-start/afterwards.txt).

## What changed on the way

Each change has a dated note in the [plan](../../experiments/pacific-fast-start/plan.md). The first eight were made while the recordings were being read. At those times we knew how many encounters could be scored and not which way any caller had gone.

1. Machines that keep a beat are left out (after 4 of 75 deployments).
2. The reader listens to 20 s of every 5 min first and reads only where there are loud clicks (after 6).
3. Every call that votes is also judged by eye, without its direction, its place or its kind (after 8).
4. A call must be clean and must not be a knock (after 11).
5. Four side counts without a vote (after 13 and 21).
6. A call must be heard above 3 kHz (after 27).
7. Less low sound is allowed, and the verdict stands only if the calls judged clear by eye give the same one (after 45).
8. No call counts while a humpback sings (after 59). This took out 21 of the 45 encounters found by then. Reading was to stop at 04:30 UTC, then at 07:00, and in the end went through the whole list.
9. During the first look we added a finer picture of each call, because clicks could not be counted on the first ones.
10. **After the first count:** the second test, with a plan of its own and calls that nobody had read.
11. While it ran and before its count: fewer pictures to look at, because there were far more encounters than expected, and three corrections of our own notes.
12. **After both counts:** the depth from the angle.
13. **After the review:** the totals of the second test are called estimates everywhere, and its limits now include that they are.
14. **After the review had read votes in the sound:** one counted dive is marked as a probable rise, and every vote with a late echo was searched for an earlier one.

## Next

**Ask for both echoes from the start.** A caller should count only if its echo comes within 300 ms or its angle shows that it is deep. The reader must also keep echoes that are as loud as a click, and drop what has a second line at twice its delay. That needs new encounters: other recorders that hang near the seabed, such as those [off California](../../SOURCES.md#sdclde15-dclde-2015-california-harps), or tags on whales of another ocean. The test fails if callers go down as often after slower starts as after fast ones.
