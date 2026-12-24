# T-748 · Does a half-interval reading account for disputed pulse changes?

22 December 2026 · @SeiOkami · exploratory measurement audit. In
[Pulse views](../discoveries/pulse-views.md), matched calls on sw119a/b
seemed steady on one tag and changed on the other. The earlier call on
sw119b measured close to half the other tag's interval at every click.
[#748](../theories/current/audio-ipi.md) found half-type errors against
audio on sw061b. [#497](switch-flag-plan.md) compared a two-tag switch
flag against local role labels. [#768](pulse-portability-plan.md) tested
receiver bias and transfer. Here an octave model chosen on one set of
clicks must predict the discrepancy on the others and outperform an
ordinary additive receiver offset. A caller change alone would not
explain why the same call has a reproducible factor-of-two discrepancy
across matched views. Either change of caller or continuity can coexist
with a view-specific measurement error. No caller, listener or action
is identified. We decide retrospectively at the second coda's end
on both recording clocks, with no observation horizon beyond that end.

## Input and time matches

Use Assayag et al.'s [S19A](../SOURCES.md#s19a-retagged-deployment)
public retagged Dominica Sperm Whale Project table, revision aab40e2,
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
No redistribution. Inputs are Tag, Date, REC, TsTo, nClicks, ICI1–40
and IPI1–40 only. Use header-inclusive row numbers. The date key is
the last four characters of Date (year) and Tag characters 3–5 as
day of year (#768, including Hebrew month strings). Compare each
same-date tag pair in alphabetical order. Potential paired dates and
tag suffixes are 16 April 2014 (106a/b), 24 April 2014 (114a/b), 29 April
2014 (119a/b), 19 March 2015 (078a/b/c), 31 March 2015 (090a/b),
1 April 2015 (091a/b), 10 April 2015 (100a/b) and 12 May 2016 (133a/b).
All are reused. S01 views of these recordings belong to the same
encounters. We have read published summaries and input metadata.
The entire 29 April date is reported separately as the known example.

Copy the [#768](pulse_portability.py) matching rule: compute clock
ticks for starts and individual gaps by multiplying decimal seconds by
1,000,000,000 and rounding to the nearest integer, ties to even. Rebuild
click times as the start plus cumulative gaps. Match 4–41 clicks with
equal counts, all required gaps positive on both sides and every gap
differing by at most 2 ms. Keep reciprocally unique matches in each tag
pair. A retained match needs another such match within 60 s on each
clock, with their between-tag onset offsets at most 100 ms apart. Drop
all retained links using a row also retained against a different tag.
Repeat the match at 1 ms as a sensitivity, and reverse the gap vector
on the second tag as a match decoy (the same offset check).

The unit is two consecutive links in the same order. Require adjacent
rows in each full Tag timeline sorted by start, then row number, with
no endpoint tied by any row in either timeline. Require the same
nonblank REC for both rows on each tag, a positive end-to-next-start
gap on both, starts no more than 15 s apart on each and inter-start
intervals within 20 ms of one another. The latter thresholds are from
[Pulse views](../discoveries/pulse-views.md). No bridging unlinked or
unmeasurable rows. An interval between marks does not establish silence.
Relative clock consistency is only a match check. It does not supply
source positions, direct paths, clock calibration or sound arrival at a
whale. Echoes and coincident rhythm matches remain possible.

## Select using odd clicks and score even clicks

Read exact decimal millisecond IPIs at indices 1 to min(nClicks, 40);
blank, nonfinite, nonpositive and 65535 are missing. On each coda use
only corresponding positions valid in both views. Require at least two
odd and two even positions per coda. Use ordinary medians, averaging
the middle two. On odd positions take each of the four view/coda
medians. A disputed transition has absolute median change at least
0.20 ms on exactly one view ([Pulse views](../discoveries/pulse-views.md)).
The stable control has neither view meeting that threshold. Both-view
changes are enumerated separately. For each coda take the median of
same-position ratios of the lower-view to higher-view readings,
choosing the lower view by its odd median; an equal median gives no
candidate. A half candidate needs a ratio in inclusive [0.44, 0.56]
([#748](../theories/current/audio-ipi.md)) on exactly one coda and, on the
other coda, a ratio in inclusive [0.90, 1.10] for those same receiver
sides. The near-unity band is fixed here. Check candidate prevalence
in disputes and stable controls. For the primary score the lower view
must be the one with the disputed change.

In the candidate coda, predict the held-even higher-view measurements
three ways from the lower-view measurements: leave them alone, double
them, or add the median of the same-position higher-minus-lower
differences from its odd clicks. No fitting from even clicks. Compute
mean absolute error over even positions in that coda for each model.
Also tabulate whether the disputed 0.20 ms transition remains when
applying each correction to that candidate coda alone and using even
medians for both codas. Provide exact ties, exclusions and locators of
all disputed transitions, including those failing the half candidate rule.
The offset rival can fit a large constant difference; if it performs
as well as doubling, the interval values cannot distinguish the two.

Average errors across transitions within date and over dates equally.
Report all dates, pooled counts and each leave-one-date-out comparison.
A narrow positive result requires ≥6 primary candidates across ≥2 dates
excluding 29 April, with doubling at least 0.01 ms better than both
rivals in date-balanced MAE and strictly better than both on each
leave-one-date-out comparison. The 0.01 ms floor is fixed here at
roughly one tick of the 120/125 kHz time grid checked in #768.
At adequate support a missed margin fails; below support, report
insufficient coverage. No inferential p-value treating clicks or
overlapping transitions as independent. Repeat with greedy disjoint
transitions, ordered by date, first tag, second tag, first onset on
the first tag, then first row number; consume all four rows only after
selecting a scorable candidate. No generalization from these spent
recordings. A separate recount must confirm support and the three errors
without importing the scorer.

Planned replay from the repo root, Python 3.11+ standard library:

```sh
python3 -I experiments/pulse_octave.py "$S19A_CSV"
```
