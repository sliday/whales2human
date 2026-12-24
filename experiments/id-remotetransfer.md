# Older pulse profiles did not transfer to Remote coda recordings

[T-2132](https://github.com/DenisSergeevitch/whales2human/pull/2132) · [Plan 00dd1c614](id-remotetransfer-plan.md) · [Coverage and omissions](id-remotetransfer-results.txt) · [Day totals](id-remotetransfer-days.csv)

**Retire the three-sheet transfer rule.** On twelve matched Remote
recordings, profile matching scored 19.44%, versus 41.67% using only the
profile median. R and F&U each occurred on just one Remote date.
No estimate of generalization to new days for those sheets is possible.

## What was predicted

At recording end select one of A, F&U and R, the three workbook sheets
linked by exact name to the Remote set in [#1056](../theories/current/remote-shortage.md).
A sheet is a group annotation. Its members, their individual positions
and who clicked remain unknown. F&U combines two units. Names associate
recordings, without synchronizing clicks across archives. [#126](../theories/current/coda-sonar.md)
found mismatched clocks and possible shared clicks. The two matched
views below cannot count as independent encounters.

Use the 2015–16 systematic recordings in [S120](../SOURCES.md#s120-dominica-pulse-intervals).
After the repeated-name exclusion motivated by [#772](../theories/current/ipiclock.md),
58/61 files had 32 usable phase marks. A supplied 11 files across
three dates, F&U 21 across five and R 26 across five. Take 32 evenly
distributed ranks over time, sort their pulse intervals and average
the resulting vectors within dates then equally across dates per sheet.
Choose the profile with the lowest average absolute distance, sharing
ties. Apply the same number of observations within each test panel.
Each date gets equal weight within sheet, then each sheet gets one third.

| March 2023 panel | Files retained / eligible | Dates A, F&U, R | Profile | Median |
|---|---:|---|---:|---:|
| Systematic, 32 marks |54/54|9, 2, 1|39.07%|46.98%|
| First clicks, 32 marks |58/66|11, 3, 1|18.99%|24.97%|
| First clicks matching Remote, four marks |12/12|6, 1, 1|33.33%|66.67%|
| Remote, four codas |12/12|6, 1, 1|19.44%|41.67%|

Only 12/33 Remote filenames matched. Use the existing [#1056 estimator](remote_shortage.py)
to derive coda-level envelope autocorrelation lags. This differs from
workbook phase measurements. The F&U result depends on CETI23-232,
where the median selected the correct sheet and the profile missed.
Uniform guessing gives 33.33% in expectation. Omitting March 13 loses
all R support. The profile failed both planned 60% gates and trailed
the median. Protocol, source mix, calendar period and receiver effects
cannot be disentangled.

## Earlier-period control

After scoring, [hold out each older date](id-remotetransfer-control-plan.md)
and rebuild sheet profiles from other dates. Even there accuracy was
31.29% versus 32.38% for medians. Among all six [sheet assignments](id-remotetransfer-control.txt)
the true mapping ranked fourth for both measures and fifth for Remote
profiles. No independent significance test follows. Weak discrimination
within the older period limits attributing the failure to changed
equipment or elapsed years. A stronger measurement check would compare
different estimators on exactly the same marks.

## Replay

Credit Mevorach et al., Project CETI and DSWP [S120](../SOURCES.md#s120-dominica-pulse-intervals)
for the workbook and observations. Credit Gubnitsky et al., Project
CETI, DSWP and Haifa annotators [S62R](../SOURCES.md#s62r-remote-codas)
for Remote audio and annotations. Separate dataset terms unclear.
No original recordings, worksheets or pulse vectors redistributed.
Use ../inputs/IPI_dataset.xlsx and the Remote WAV and XLS pairs in the
[manifest](paired-opening.sha256) for the twelve names in the coverage
table. Both scripts check hashes. Tested with Python 3.11, openpyxl
3.1.5, xlrd 2.0.2, NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1.

~~~sh
python3 -IB experiments/id_remotetransfer.py ../inputs | cmp - experiments/id-remotetransfer-results.txt
git diff --exit-code -- experiments/id-remotetransfer-days.csv
python3 -IB experiments/id_remotetransfer_control.py ../inputs | cmp - experiments/id-remotetransfer-control.txt
~~~

The [separate recount](id-remotetransfer-check.txt) uses the [daily totals](id-remotetransfer-days.csv)
to apply explicit weights per recording within date and sheet. It
shares the original extraction.

~~~sh
python3 -IB experiments/id_remotetransfer_check.py | cmp - experiments/id-remotetransfer-check.txt
~~~
