# Can a verifier learned on other animals recognize one day of references?

After #1729 lost 25 hits without clip 161, ask if a distance model can
transfer without **any** training clips for the candidate animals.
[Prior #1660](https://github.com/DenisSergeevitch/whales2human/pull/1660)
tested the same 2005 S01/S07 encounters with bin-wise differences.
A receiver or repertoire signature could explain those scores. Here
pool distances over bins, omit rhythm, and test independent acceptance
of each candidate even when its rival is not offered.

Use the 231 #1399 aligned mono clips from Jan 23, 26, Feb 1, 2, 3,
7, 17, 18 and Mar 2. At clip end use [#1399](id-pulse.md) anchors,
peak lag in samples, 30-bin autocorrelation and aligned
[#1544](id-cepstrum.md) cepstrum. For each unordered pair of IDs
and each pair of dates shared by both, enroll all their clips on
the earlier date and test all on the later. Exclude both IDs and
both dates from fitting. Require at least one same and one different
cross-date training pair, otherwise report no support. Repeat with
only training dates before the test date. Specifically report Jan 23
to Feb 18 for 5703/5727, without using Jan 26 examples from either ID.

For each cross-date pair use log(1 + absolute peak lag difference),
one minus cosine between mean-centered autocorrelation profiles and
the corresponding distance between centered cepstra. A zero norm
gives cosine zero. Fit [#1538](id-verifier.md) weighted logistic
regression with intercept, unit L2 penalty, total weight equal to
training clip count, half per binary class, then equal per unordered
ID pair then per observation. Standardize by weighted population mean
and SD, map constants to zero. Use lbfgs with 2000 iterations and
tolerance 1e-9. Compare the same fit on #1538's 40 absolute
differences (9 padded normalized gaps, 30 AC bins and peak), log lag
alone and the two profile distances without lag. Also compare direct
absolute distance from median reference peak within 4.41 samples.

Average probability over gallery clips per ID. Accept independently
at >=.80. Report true and false acceptance, both, neither, only true,
only wrong, and forced choice (half ties). Average queries within
true ID, then equally by ID, date pair and ID pair, in that order.
Require >=25% true acceptance, <=10% false, and at least five points
more true-only matches than #1538 on both main and chronological
splits. Report omissions of each ID pair. Repeat limiting gallery
and test to 1+1+3 without changing training, then remove both sides
of #1544 exact overlaps among all 231 from all pools. No tuning.
These are reused, partially acoustic catalogue labels. No recipient,
behavioral forecast or validation of a known animal in the wild.
