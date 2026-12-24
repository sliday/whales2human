# Third plan · Is the whale already moving when the click comes late?

Frozen before any movement near a pause was measured. Owner @boris-timofeenko.

A late last click has two plain readings. **Air:** pressure in the nose is falling, and the next click takes longer. Then the body need not do anything yet. **A decision:** the whale has begun something else, a turn or a stroke, and the click waits for it. Then the body should move more *before* the last click than at other times.

**Data:** 21 tags off Dominica, 2014 to 2016, that are both in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (clicks) and in [S06](../../SOURCES.md#s06-depth-and-posture) (movement, 10 samples a second). Seen so far: that the depths of both agree within 2 m, so the clocks are the same to about a second. sw16_115b and sw16_134a do not agree and are left out.

- **Pause:** the last click of a series of 40 usual gaps or more before a gap of 3 s or more, as before.
- **Control:** clicks of the same tag with 40 usual gaps before and 20 after, within 100 m of depth and at the nearest length of series, three for each pause.
- **Movement:** (1) *turning*, the angle through which the body turns in a second, from pitch, roll and heading. (2) *jerk*, the change of acceleration from sample to sample. Both as logarithms of the mean over a window.
- **Score:** window of 2 s that ends with the last click, minus the window from 12 to 6 s before it. Pauses minus controls. Mean for each tag, then over tags. The interval draws whole dates anew, because two tags of one day may be together.

**Rules**, for each of the two:

- **Already moving:** the 97.5% interval lies above zero and the rise is 10% or more.
- **Not moving yet:** the upper end lies below 10%.
- Otherwise undecided.

Without a vote: the 3 s after the last click, to see whether whales move in a pause at all. And late clicks (5 to 40%) that no pause follows, against even ones: does a click wait for a movement in general?

**Check:** a second program without shared code uses the change of the gravity direction alone and signs.

**Known traps, noted before the score.** A whale's own clicks shake its tag. Before the last click both sides hold clicks, so that is fair. After it there are none, so *jerk* in the pause is lower for that reason alone. On three tags of S06 one compass axis has the wrong sign. That distorts turning by a like factor in both windows of the same tag, and the second program does without the compass.
