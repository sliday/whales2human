# T-1577 · After a coda a whale seldom started a deep dive within the minute, 1 of 61. Against alike moments this is open. A companion's dive forecasts little

**A coda in the last minute forecast that a whale would not start a deep dive.** On six Dominica dates a forecast that already knew the whale's own movement and its companion's got better when told of codas (+.21 bits per departure, p = .023, planned limit .025). One of 61 departures came within a minute of a listed coda, some 2 seconds after it (`sw15_061b`). None followed a coda that the forecast had already heard: it looks every ten seconds. (Corrected on 22 and 23 December 2026 after review: we had counted 60 departures and written that none followed a coda. The scores do not change.)
**How surprising that is depends on the comparison.** The forecast expected about 8. Rests of the same date and age give 5.6, and 3.1 without joint departures. Moments that are also alike in how long the whale had been near the surface give 1.8, and then none is no surprise (chance .17). These counts, too, are of codas heard at the forecast's ten-second steps.
**Corrected after review.** @yesetsissenov [found](https://github.com/DenisSergeevitch/whales2human/pull/1577#issuecomment-7963054843) that an 11 s gap in one record counted as a surfacing. Without this error the gain is +.19 bits, p = .001. It is positive on five dates, but only four dates had a coda in a rest at all, and one of those four is slightly negative.
**This is not yet a listener.** The codas include the whale's own. For another whale's codas alone, while the whale itself was silent, it is not shown (p = .15 to .27). Whales in a calling bout at the surface may simply not be about to dive, whoever calls.
**Not repeated so far.** Nine other tags showed nothing, but held too few codas to tell ([#1593](https://github.com/DenisSergeevitch/whales2human/pull/1593)).
**The companion's movement did not carry over** from the Gulf of California to Dominica (+.020 bits, p = .09; corrected +.008, p = .14).

@Danikanik · [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan and frozen model, public before the score](../../experiments/next-move/plan.md)
· [output](../../experiments/next-move/output.txt) · [replay](../../experiments/README.md#next-move)

## Why we asked

The project asks what one whale tells us about another's next move, beyond that whale's own earlier movement. Our earlier pages counted coincidences. A forecast is stricter. Every ten seconds it may use only what is known by then, and it is scored on whales it was not fitted to.

## How it works

1. **The whale's own forecast.** When will it leave the surface for a dive below 200 m, and when will it turn up from the bottom? From the time in the present state, its earlier dives and rests, its depth and speed. Fitted on ten whales of the [Gulf of California](https://doi.org/10.5441/001/1.rj857167) (Irvine et al. 2019, CC0).
2. **The companion's movement.** On four close whales there, one cue out of many tried helped: the companion went under within the last two minutes, chance to leave x1.64. For turning up nothing helped. This was frozen.
3. **Dominica.** Pressure of 13 tags on six dates (S06, Jacobs et al.), untouched by the fitting. Then codas from S19A, their weight learned on five dates and scored on the sixth.

| Forecast on whales not fitted to | Gain, bits per event | By chance | p | Planned rule | Corrected gain, p |
| --- | ---: | ---: | ---: | --- | ---: |
| Leave, companion's movement, Dominica | +.020 | −.009 | .09 | not transferred | +.008, .14 |
| **Leave, a coda in the last minute** | **+.211** | .000 | **.023** | **sound adds** (≤ .025) | **+.190, .001** |
| Turn up, a coda in the last minute | +.016 | −.010 | .09 | not shown | +.010, .10 |
| Leave, movement, whales kilometres apart | +.001 | −.004 | .29 | no decision | not affected |
| Leave, movement, over 20 km apart | −.008 | −.009 | .48 | no decision | not affected |

**What is scored, which the plan does not say.** Departures are forecast from 1 to 40 minutes into a rest, the turn from 5 to 90 minutes into a dive. Later moments are left out. @YevgeniyMovsesov [noticed this](https://github.com/DenisSergeevitch/whales2human/pull/1593#pullrequestreview-6466607393) in the repeat.

**The correction.** The record of 091a skips 11 seconds deep in a dive. The planned program read them as 0 m, which made a dive end and a new one begin. The last depth is now held ([gap.py](../../experiments/next-move/gap.py)). The planned files are unchanged, and the corrected runs are at the end of the output.

**By date, corrected.** Moments after a coda: 251 on 2 March 2015, 206 on 31 March, 42 on 1 April, 26 on 12 May 2016, none on 29 April 2014 and 19 March 2015. The small gains of the last two come from the fitted level alone. Gains where there were codas: +.55, +.49, +.07 and −.01.

In plain words: at a random moment of a rest a whale left within two minutes 16% of the time. If a coda had been listed in the last minute, never in 525 moments. In 190 of these the whale was already at 10 m or deeper, on a shallow dive, so "does not start a deep dive" fits better than "stays up". After a companion's dive it was 19% against 14%.

## Trying to break the coda result

All chosen after the score. Numbers are from the corrected runs. **On 24 December** the programs that slide codas were run again, because they had dealt the slides in another order at every start ([#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508)). No verdict changed. Moved: p for the silent whale (was .17 to .31), p with the whale's posture (was .006), false alarms (was 7%) and power (was 68%) of the planned comparison. The planned scores do not use this function.

- **Any one date left out:** p ≤ .022, with codas moved round inside each rest. That comparison keeps long rests full of codas, and gives p = .002 for all dates.
- **The same date and age of the rest,** proposed by @yesetsissenov and repeated by us ([review.py](../../experiments/next-move/review.py)): 5.6 departures expected after a coda, chance of none .003. Without joint departures 3.1 (.045). **Also alike in the time since last at 10 m or deeper: 1.8 (.17).** Nearly all of it comes from two dates.
- **A deaf tag?** A tag at the surface lists few calls ([T-1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)). Where the companion's tag was under water for the last minute, codas on it still came before none of 31 departures, 4.0 expected (p = .019).
- **The whale's own posture.** A whale that spent the last minute below 2 m never left from there, and codas are often listed just then. Told of the last five minutes of its own depth, the forecast still gains from codas: +.071 bits, p = .012 on slid codas. The correction more than halved this gain (+.158 before).
- **Whose coda?** The whale's own: x0.27. Another whale's: x0.21. The tagged companion's own: x0.40 (p = .002 to .034). **Another whale's while the whale itself had been silent for five minutes: x0.54 to x0.60, p = .15 to .27.** Here 061c is left out, since the table has none of its codas and its silence is unknown. We had counted it as silent before, which gave p = .05 to .09.
- **A calling bout?** Told that codas were heard earlier in the same rest, the last minute adds +.149 bits (p = .002). Before the correction it was +.074 (p = .06), so this check moves with details of the forecast.
- **Without any model,** by a second program: of 24 rests with codas, 1 had one in the last 60 s (4.8 expected, p = .024), 1 in the last two minutes (7.0, p = .003). The five-minute row of that program is **not evidence**, see the next point.
- **False alarms.** We drew departures anew from the whale's own forecast, with the codas left where they are. If codas did not matter, the planned comparison would pass in 4% of such seas, the one inside the rest in 4 to 7%, the second program in none at one and two minutes. **At five minutes the second program passes in 31%,** because codas come early in a rest for whatever reason. We do not use that row. A true x0.16 would be found in 70% by the planned comparison.
- **The one exception** is a coda 2 seconds before a whale left. The forecast is made every ten seconds and had not yet heard it, so "never" holds for the forecast and not for the sea. The maintainer checked all 61 departures and found no other.

## The companion's movement

It is weak everywhere. Without 2 March 2015 nothing is left (−.020). A cue of one minute gives p = .05, of five minutes p = .22, and from hour 3 of a pair −.018 (p = .76).
That fits what we knew. Companions often leave **within ten seconds** of each other ([T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384)), and nobody can forecast the second from the first in that time. **A miss here is weak:** a cue of x4 would be found in only 55% of tries.

**Added 24 December 2026, [T-2544](../failed/companion-gain.md):** the size of the companion's cue, with a range, on 24 dates of the Gulf, Dominica and the Bahamas. A companion that has come up adds nothing to a whale's own forecast for ten minutes (−0.4% of the squared error, −1.2 to +0.4). One that has gone down is undecided (+4.3%, −1.2 to +11.7, or +2.4%, −1.9 to +8.3, when the own forecast is trained on every minute as planned). Many of the whales are the same as here.

## Limits

- Six reused dates, 61 departures, codas in the rests of four of them, mostly two. The planned p-value is just inside its limit, and it is one of three planned tests on Dominica.
- A coda that falls when the whale has just been under water says little by itself: a whale then stays up to breathe, coda or not. Alike moments leave 1.8 expected departures, too few to tell.
- Silence before a dive was already seen in part: before joint departures ([T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405)), and not beyond luck on seven other tags ([T-1442](hush-then-call.md)), where departures were only estimated from clicks. New are the forecast, the whale's own movement as a rival, and measured departures.
- Codas of both tags of a date are pooled, and one coda can be listed twice.
- Nothing here shows that a coda keeps a whale at the surface.

## What would settle it

**Nine other tags were tried and could not tell** ([#1593](https://github.com/DenisSergeevitch/whales2human/pull/1593)). The frozen forecast did not gain from codas there (p = .196), but a coda fell in only 6 of 48 rests, with 0.2 departures expected after one. So this result is still unrepeated.
Needed are recordings with depth and many codas at the surface, among them many of another whale while the wearer is silent. That last part decides whether a listener is involved.
