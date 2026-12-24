# Does relative timing among three autocorrelation peaks add information?

Exploratory after [#1446](id-margin.md) used the separation of competing
peak heights and [#2115](https://github.com/DenisSergeevitch/whales2human/pull/2115)
used one peak per click. Here retain three lags *within* each click.
Echoes, finite windows and pulse polarity can all create maxima. Their
ratios cannot identify anatomical structures.

Use every matched click of the [#1754](id-pooledlag.md) S01/S07 clips
labelled 5560 or 5561 on January 23 (training), February 3 and 17
(test) 2005. At crop end use [#1399](id_pulse.py) anchors, at 44.1 kHz.
Subtract the mean in 441 samples from 88 before each anchor, take
absolute autocorrelation divided by zero-lag energy at lags 89 to 220
inclusive, zeros if silent. Select the earliest maximum three times,
discarding lags within 11 samples inclusive of each choice. Sort the
three selected delays a < b < c. For each clip take coordinate-wise
medians over clicks of log(b/a) and log(c/b). No threshold on height.
Compare the same measurements starting 1411 samples before each anchor
and absolute lag controls using medians of log(a), log(b), log(c).

Base pair cost from [#1802](id-tailgate.md) is log(1 + absolute x39
difference) plus 1 minus centered cosine separately for x9..38 and
c0..29 (flat maps to zero). Add mean absolute difference of ratio
coordinates divided by their respective training population standard
deviations (zero contribution if constant). Repeat with early or
absolute features in place of ratios. Also report ratio distance
alone. Choose smaller median reference cost per name, half on ties.

Weight names equally within dates then dates equally. Show both
dates and restrict training and test together to clean=1, type
1+1+3 and both. Require at least five percentage points over base
overall, a gain each day, positive gains for clean and type separately,
and better than either augmented control overall. No tuning. Shared
recordings and retrospective labels cannot verify callers or listeners.
