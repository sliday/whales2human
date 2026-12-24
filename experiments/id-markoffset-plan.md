# Does moving every query cut half a millisecond change catalogue decisions?

Exploratory on familiar [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
single omissions. #1399 compared pulse and earlier cuts, #1544 shifted
cepstral windows for two adults, #2179 deleted query marks after
grouping, and #2193 replaced one pulse. A local mark-jitter check
concerned duplicate detection. Here displace every query autocorrelation
cut in the same direction with unchanged gallery, timing and training.

## Fixed sample and perturbations

[Coverage](id-markoffset-support.txt) before scoring verifies 1,275
anchors in 231 S07 clips at all five placements. Keep #2144 block_base
six held dates, 15 single omissions, 190 missing trials and 393
dependent enrolled trials with future training dates permitted.
Verify unshifted #1754 features within 1e-12 and exact decisions.
Freeze all nine timing entries and training features. Fit once per
fold. Recompute only query profile and peak as #1399 from 441-sample
windows [anchor−88+s, anchor+353+s) at 44.1 kHz. Primary s = −22
and +22 separately, diagnostic −44 and +44. Preserve strict unique
winner and .80 threshold. Never choose a favorable shift.

Report changed decisions including changes of assigned name, original
hits lost and new hits, false issues among missing trials, wrong names
among enrolled, abstentions, per date and after dropping each date.
Show the union over both primary shifts once per trial. Count distinct
affected clips to expose repeated masks. Repeat the evaluation with
the 164 missing and 337 enrolled trials remaining after excluding
query clips whose cuts could intersect any other clip's cuts on the
#2144 clocks at any pair of placements (distance <529 samples) or
repeat exact full cuts across clips. Training stays fixed. Include
a control that moving the anchor and compensating the window origin
returns exactly the same samples. No claim about the prevalence of
timing errors, individual identity or independent observations.

Call the rule stable at half a millisecond only if each primary
direction changes <=5% of all decisions, loses <=5% of original hits
and increases neither absent nor enrolled errors by over two percentage
points, overall and after query exclusions and every date omission
with defined denominators. Show failures and small denominators.
