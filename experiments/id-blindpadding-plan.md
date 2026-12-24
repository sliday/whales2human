# Can crop geometry predict a catalogue label on a later date?

Local negative control following cropaudit. #133 and #1011 examined
crop boundaries and recording joins. #1399 and #2224 used timing
and acoustic features. Here test the incremental association of
anchor margins after controlling for click count and marked duration,
under the same historical catalogue as the acoustic comparator.
Counts and durations may reflect the coda itself. Margin signal
could reflect alignment, channel or selection. No identity algorithm.

## Frozen panel

Use the 231 mapped 2005 mono clips. Exclude every clip touching
a repeated #2144 anchor window on both training and query sides.
This retains 201, including 74 history-only clips on January 23.
Train on strictly earlier dates, evaluate each later clip once.
There are 117 returning-label queries and ten natural absences,
all 5130 on February 1. No future-informed classes. Repeat with
all components containing multiple clips excluded from both sides,
report changes in support. Verify components never cross days.

## Fixed comparisons

Use the earlier component-weighted label frequencies as a constant.
Fit separate multinomial logit models with unpenalized intercepts,
half squared L2 penalty on all slopes, weighted summed log loss,
one unit of weight per PCM component divided across its clips.
Center and scale columns on weighted earlier data only, dropping
constant columns. Use these exact feature sets:

* WAV length, click count, marked duration (last minus first), lead
  margin, trailing margin, each alone.
* Both margins, count plus duration, count plus duration plus both
  margins. Omit length in the last fit as a linear combination.
* Acoustic reference only, #1399 profile bins and lag from x9–x39,
  without the normalized gaps, and acoustic plus both margins.

Primary contrast is top-one correct among returning clips for adding
both margins to count and duration. Compare also against frequency,
the acoustic reference, equal-component and equal-date means, and
omitting each evaluation date with training unchanged. Call an
association robust only for strictly positive gains overall, under
all omissions and under single-component restriction. Use smallest
catalogue ID for exact ties and report counts. Also report forced
wrong issues for unknown labels, and diagnostic .80 model-score
issues, errors and withholding on both sets. No score calibration
claim, threshold selection or real-world attribution.
