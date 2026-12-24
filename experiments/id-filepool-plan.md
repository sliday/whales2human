# Does absolute height still help when unmarked seconds compete?

@alitsvin with Codex. [#2287](https://github.com/alitsvin/whales2human/blob/630ff73829d61945f935e4beb0f6779205da2906/experiments/id-quietbudget-plan.md)
found an advantage for absolute ordering when every eligible second
had 1–12 annotations. [#2266](https://github.com/alitsvin/whales2human/blob/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-plan.md)
tested presence on the full grid. Neither asked whether loud peaks
outside that subset consume the advantage. Same recordings and known
results. Offline review allocation with no caller, recipient, behavior,
training, new holdout or assumption about human inspection time.

## All full seconds, no worksheet access in selection

Use 3702 Remote seconds in 33 files and 3712 S04 seconds in 27 files,
including 2179 / 2549 unmarked and 13 / 16 over twelve. Only partial
tails excluded. #2266 recorded no short lists. Rebuild channel one at
96 / 60 kHz with 20 ms context reflected at file ends, fourth-order
Butterworth bandpass 3–20 kHz forward/backward SOS. Take the 13
strongest local maxima of absolute amplitude within each integer
second, greedily suppressing within 10 ms inclusive and preferring
earlier ties. Require 13 positive heights consistent with #2266.
Keep the first k at the first largest log(h_i/h_{i+1}) for i=1..12.

Use the same budget rule as #2287, one extra slot per full second
in total per file, hence more slots than on the restricted grid.
Do not consult counts or marks for the file quota. Uniform takes
rank k+1 per second. Absolute (primary) pools all remaining ranks
k+1..13 in that file, taking the budget's highest amplitudes. Relative
uses the same pool ordered by h_i/h_k within-second normalization.
Earlier second then smaller rank breaks ties. No clip exclusion,
presence classifier or refusal.

## Outcomes and failure

Match within the same second to the nearest worksheet time within
±2 ms, dividing one credit equally over tied nearest marks.
Use the first worksheet, numeric times rounded to samples after
dropping S04 header and first four columns, deduplicate identical
rows. Report slots used on unmarked, 1..12 and denser seconds,
new hits, unmatched additions, and full coverage and exact sets on
marked seconds only. Track slots allocated and extra quieter and
louder credit on the same #2283 untied internal and #2285 primary
external subsets as #2287. Report by file and day group, omit each
day separately. Remote has filename proxies and S04 only two dates.

Require absolute to beat both other rules on total added matches
and internal quiet credit in both panels, including after dropping
each day leaving >=20 paired seconds. Require no loss of newly
complete seconds in either panel and higher external quiet credit
in each overall. Compare gains versus uniform to the earlier restricted
grid on common cases descriptively, showing changed budgets. An
unmarked peak may be a genuine click. Rows do not establish identity.
