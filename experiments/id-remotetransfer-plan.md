# Does an older systematic IPI profile transfer to Remote coda recordings?

Exploratory stress test. [#120](../theories/failed/pulse-order.md)
tested arrival timing, [#772](../theories/current/ipiclock.md) and
[#773](../theories/current/ipibudget.md) audited repeated recordings
and temporal sampling. [#126](../theories/current/coda-sonar.md)
found unreliable cross-table clocks. [#1056](../theories/current/remote-shortage.md)
estimated coda IPIs and dated 12 of 33 S62R recordings via S120.
Here classify **workbook sheet** among A, R and F&U at recording end,
never an animal. No synchrony, one-to-one call match or listener
inference. Sheet membership, protocol, apparatus and session can
covary. Independent source assignments and transmitter axes are absent.

Use S120 with literal names stripped, grouping by sheet, year,
protocol, date and name. Exclude all names in multiple groups.
Parse finite numeric cells including numeric text. Remove every tied
TOA within group. Retain phase IPI in [1.8,4.5] ms. Use only 2015–16
systematic recordings for enrollment, March 2023 systematic and
first-click files as within-workbook tests. Require 32 retained marks
per file. Select exactly 32 sorted by TOA at zero-based indices
floor((j+.5)*n/32) for j=0..31, then sort the resulting IPIs.
All tests and enrollment use only the three sheets above, selected
from the known S62R coverage. Compute each training sheet reference
as coordinate means within calendar days and then across days.
Never mix dates between enrollment and tests.

Primary external panel uses exact stripped S120 names matching the
33 S62R manifest stems on one unambiguous date and sheet, independent
of first-click count. No offsets or mark joins. Use [#1056's extraction](remote_shortage.py)
and its original trustworthy rows. Average channels and filter
2–24 kHz with order-four forward/backward Butterworth. First-sheet
click times, peak in −2..+4 ms, median-centered Hilbert envelope
−0.5..+8 ms, energy-normalized autocorrelation averaged over usable
clicks, strongest local maximum in 1.8–5 ms with quadratic refinement.
Require at least four annotated clicks and at least 60% of usable
click peaks within .05 ms. Retain coda IPIs in [1.8,4.5] ms. Collapse
identical time vectors within file, retaining earliest row. Require
at least four retained codas. Use exactly four by the same midpoint
rule in onset order, then sort IPIs and repeat each value eight times.
Fallback diagnostic applying four marks per file to the matched
S120 first-click rows at >=4 marks. The two views share encounters.

Pick nearest sheet by mean absolute profile difference, fractional
credit for tied minimum. Compare absolute difference in profile
medians and uniform 1/3. No count feature, all files in each panel
use the same number of marks. Report means across files within each
date and sheet, dates within sheet, then equally across sheets.
Report abstentions, per-sheet recall, date omissions (undefined if
a sheet vanishes). Require at least two retained dates per sheet,
balanced accuracy >=.60 and >=.05 above median both on systematic
March 2023 and S62R, with positive advantages under date deletion.
Otherwise no reliable transfer. Prior coverage suggests a single
Remote date for each of R and F&U, so even high scores may be
unidentifiable across dates. No raw inputs redistributed.
