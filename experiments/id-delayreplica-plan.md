# Does a second delay distinguish two nearby peaks at similar level?

This is a post hoc conditional audit. [#2189](https://github.com/DenisSergeevitch/whales2human/pull/2189)
moved both cuts by 10 ms in the [#2187](https://github.com/DenisSergeevitch/whales2human/pull/2187)
panel. The separate pilot replay favored level. [#2191](https://github.com/DenisSergeevitch/whales2human/pull/2191)
matched *within* delay group for tail similarity. [Delay fusion](id-delayfusion.md)
evaluated receiver evidence against automatic seeds. Here pair *opposite*
channel 1/2 groups at the original peaks within the same late half.
No recordings or labels are new.

## Freeze support first

Use id-channelcheck-marks.csv and id-delayreplicate-marks.csv separately.
Within each BLE file match late group 0 to late group 1, each peak once.
Require 480–16000 samples inclusive at 16 kHz and at most 3 dB absolute
channel 3 log RMS difference converted by 20/ln(10). Maximize cardinality
then minimize summed absolute sample distance, SciPy linear assignment
on sample-sorted rows and columns plus dummy columns. No lag34, rho or
credits in selection. Save match keys and file counts before scoring.
For each panel require at least ten pairs across at least three dates
with at least two pairs each. Stop at coverage on unsupported panels.
Keep supported panels separate and include singleton dates.

## Fixed scores if supported

Compare the two possible assignments to the early group medians on 3/4
delay by summed absolute distance. Compare with the identical rule on
log RMS3. Count ties within 1e-12 as half. Show wins, losses and ties
and the original individual nearest-median credits on matched marks.
Average pairs within date then dates equally. Show omission of each
date and both July 2020 dates. An exact within-pair exchange reference
flips each pair credit to its complement independently, preserving ties.
Report the upper tail including equality for delay and its advantage over
level with paired flips. This reference ignores shared trains and selection.
Require both scores above chance for delay (pair and individual) and
delay ahead of level for both scores through all omissions for a stable
direction. No tuning. A pass would describe conditional group recovery
with known event times and group composition. Neither biological identity
nor a causal effect independent of level can be established.
