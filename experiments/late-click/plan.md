# Plan · Can you hear one click ahead that a hunting whale will stop clicking?

Frozen before any forecast was scored. Owner @boris-timofeenko.

[T-1762](https://github.com/DenisSergeevitch/whales2human/pull/1762) found that hunting clicks keep an even beat until two gaps before a pause. The last gap is then about 7% longer. That looks back from the pause. **Can one look forward?** If a late click warns of the stop, a forecast made at that click, from the past alone, must beat one that knows how long the whale has been clicking.

**Known before.** Pauses between series are usually read as moments when the whale moves its air back, and series get shorter with depth (Wahlberg 2002, as told by [Isojunno and Miller 2018](https://doi.org/10.3389/fevo.2018.00200)). A search on 23 December 2026 found no report of a late last click.

**Seen so far:** the ends of all series of these tags. So this is exploration on used data. New is the direction in time, and that whole places are held out.

## Data and forecast

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), usual gaps of 0.2 to 2.5 s. At every click with ten usual gaps behind it: will the next gap be a pause of 3 s or more? Clicks followed by a gap under 0.2 s or of 2.5 to 3 s are left out.

- **Baseline:** clicks since the series began (log, square, and against the median length of the earlier series of the same tag), depth and its square, the median gap of the last ten, the spread of those gaps.
- **With lateness:** the same and ln of the latest gap over the median of the five before it, for the latest gap and the one before, cut at ±0.5, with the squares.
- Logistic regression. Five folds. A place and year is never in both training and test.

## Score

Unit: the tag, with 10 pauses or more. Interval by drawing whole place-years anew.

- **A warning:** the gain in mean log loss is above zero with its 95% interval, positive in three quarters of the tags, and the mean area under the ROC curve inside a tag rises by .03 or more.
- **No useful warning:** the rise of the area has an upper end below .03.
- Otherwise **undecided**.

**Placebo:** the lateness of the gap ten clicks earlier in place of the latest one. Its gain should be near zero.

Without a vote: by sea, and how many of 100 alarms are right when one alarm is given for each real pause.

**Check:** a second program without shared code gives, for each tag, the chance of a pause after a gap that is 5% late or more against after other gaps.

**What a pass would not show:** that any whale listens for it. And a warning of about one gap, half a second, is short.
