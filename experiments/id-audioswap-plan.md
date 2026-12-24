# Does masked rejection transfer across equal-size rosters?

Post hoc for @alitsvin. Audiorank integrated thinning of calibration
rows. Audiopaired de3bc5d45 and audiotwins dd69ff6d4 compared four
names with three. [#1802](id-tailgate.md) used alternating outsiders
and different roster sizes. Here pair every available three-name
control with the same clip's missing three-name roster.

Use the same adjusted gate (.10/3, member > .10) and the raw rank
veto from audiotwins, strictly below the best forced missing rank
from earlier test dates, common to every roster. Withhold on day
one for the veto. No tuning. Freeze January 23 costs. On each
of 137 known clips compare all three other omissions to omitting
truth. Report gate alone and gate plus veto. Count hits, wrong,
refusals and paired intact-only, both and hidden-only issuance.
Also report correct-only and correct-plus-masked. Separate same
winner, switch to correct when restored, and other switches.
Show dates, labels and negative counts. Equal-weight clips via
three comparisons each. Summarize success across all three.

Decompose rank preference into fewer blocking negatives (lower
numerator) versus equal numerator with more negatives. Audit
gate changes holding winner fixed. Since all admitted ranks
are minima, check if the added veto equals a count-only gate.
For 5130 and 2007 report all four omissions per clip and any/all
false issuance separately per channel, with only strictly earlier
known dates for the veto. No outsider truth for calibration.

Run `python3 -IB experiments/id_audioswap.py`.
