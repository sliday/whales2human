# Secondary quality check with actual vessel classes

Planned after intake (no contrast scored yet). Related to #345's vowel
prevalence and #696's label motion. Use S82R codasp_w_urn.csv and
Results.xlsx allcodas. In the 1,375 already detected focal codas, is the
automated binary vowel classification more likely to disagree with the
manual one when ship noise was marked? This tests reproducibility of
a label conditional on detection. Neither label is ground truth. Cannot
test missing quiet calls. No waveform is available for this comparison.
Use unique coda ID, focal and duration within 1 ms, annotated handv in
{a,i}, URN in {0,1}, and automated autovbycoda in {a,i}. Check for
workbook URN disagreements and exclude any. Count missing or uncertain
automation separately and repeat treating it as discordant. Require same
recording tag, date, handv and click count, both noise classes. Compare
within group disagreement proportion in 1 minus 0. Average equally over
groups per date and then dates. Repeat adding exact REC. Test sensitivity
on the eight S06 tags adding a 20 m bin from depth at onset and using
the same sensor exclusions. Print raw unstratified counts, date results
and leave-date-out spread. A candidate needs at least four days with >=5
codas in each comparable class per day, gains >=5 percentage points even
after any date deletion, and positive difference at REC and depth levels
with the same coverage. Otherwise no robust claim. #345 found strong
depth confounding. Dates can share whales. No date is new.
