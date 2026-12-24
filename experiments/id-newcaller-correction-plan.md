# Post-score correction for T-2529

Following maintainer review of [#2529](https://github.com/DenisSergeevitch/whales2human/pull/2529),
apply [Which recordings count](README.md#which-recordings-count)
to newcaller, newscatter, newglobal and newreject. The first
analysis removed identical rounded gaps only. The reviewer has
already supplied indicative corrected AUCs. This is a retrospective
correction with no model or scoring changes.

Before selection, flag both endpoints of every same-date pair
with equal click count and every corresponding gap differing
by strictly less than 0.002 seconds. Compare source decimals
before rounding. No duration, category, ID or unit constraint.
S01 has no reliable recorder field here. Conservatively exclude
both sides even for the same name or an unlabelled counterpart.
Do not select a preferred recording or credit. Preserve the
original raw first-date definition separately as a sensitivity
if disputed rows change it. For reported first dates exclude
all flagged rows before tracking name history. Keep four-decimal
feature construction, original eligibility, chronological fits,
calibration, thresholds and weighting. Rebuild all tables and
result pages, including empty support. Check the April 29, 2014
5R1 pair (codaNUM2018 8517 and 8611) and independently verify
the screen and main AUCs. Report attrition and distinguish
recording similarity from proof of duplication.
