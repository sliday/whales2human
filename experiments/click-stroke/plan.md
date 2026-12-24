# Plan · Do hunting whales click in time with their tail?

Frozen before any click was compared with a stroke. Owner @boris-timofeenko.

Flying bats call in time with their wings, because the muscles that beat the wing also press the air for the call ([Speakman and Racey 1991](https://doi.org/10.1038/350421a0)). A sperm whale clicks once or twice a second for forty minutes while it beats its tail every 5 to 10 s. Its clicks run on air that is moved inside the head. **If tail and nose share anything, breath, muscle, attention or the swing of the head, clicks should come a little faster in one part of the stroke than in another.** A search on 23 December 2026 found no such test for any toothed whale.

**Data:** 21 tags off Dominica with clicks ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) and movement ([S06](../../SOURCES.md#s06-depth-and-posture)), whose clocks agree within about a second. *Seen so far:* these clicks before pauses, movement around pauses, stroke rates. Never the two together inside a stroke.

- **Stroke:** pitch between 0.08 and 0.3 Hz, that is 5 to 18 strokes a minute, and its phase by the Hilbert transform. 0 is nose highest. Used where the swing is above 1.5 degrees and its phase runs forward for 20 s on either side.
- **Clicks:** usual gaps of 0.2 to 2.5 s with ten more on each side, below 100 m.
- **Measure:** ln of a gap over the median of the 21 around it, against the phase at its middle. The gap is modeled as a cosine of the phase, once a stroke and twice a stroke. The size is half the difference between longest and shortest gap, in %.

**Test**, two at p < .025: for once a stroke and for twice. Mean over tags of the wave as a vector, so whales must agree in the moment and not only in the size. Chance: the clicks of each tag are moved against its strokes by 30 to 300 s, 2,000 times. That keeps both rhythms and breaks only their tie.

- **In time with the tail:** passes in one of the two, and the wave is at least 0.5% of the gap.
- **Not in time:** neither passes, and the 97.5% limit for the size lies below 0.5%.
- Else undecided. A tie that is real and smaller than 0.5% is called *a trace*.

A clock that is off by up to a second turns the phase of a tag by up to 70 degrees and would hide a tie. So the size of the wave in each tag alone, without its phase, is tested as well, reported without a vote.

**Sensitivity:** gaps stretched by 0.25, 0.5 and 1% in time with the stroke, planted after a random shift.

**Check:** a second program that finds the turning points of the swing and compares gaps in the four quarters of a stroke.

**Rival:** a stroke swings the head, and the sonar beam with it. If the target or the sea floor comes nearer in one half of the swing, gaps may follow the echo and not the muscle. A tie would be shown, its cause not.

**Noted before the score.** 67,281 gaps fall into strokes. A wave of 0.25% of the gap is found in 53% of draws once a stroke and in 78% twice a stroke, one of 0.5% in all. With nothing planted 2 and 3%.
