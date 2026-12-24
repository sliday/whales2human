# Can weak peaks be retrieved without knowing the synchronized time?

Post hoc follow-up. Hydroweak already found excess correlation
at supplied below-threshold times. #2155 ranked peaks detected
at eight robust sigmas. Hydropool diagnosed missing candidates
without changing detection. Here rank only newly eligible B
candidates before reading any timing links or target strata.

Keep all 638 A queries in the six later #2154 files. Split at
20 seconds, resample B to 48 kHz and apply the 3–20 kHz fourth
order forward/backward Butterworth as in hydroweak. Estimate
sigma by MAD divided by 0.67448975 on each filtered test block.
Detect absolute peaks at eight sigmas on A, four on B with
2400-frame separation, keeping cuts [-96,384) within the block.
On B remove every candidate within 2400 frames inclusive of
any original eight-sigma B detection. Keep A at 23–52 seconds,
B at 22–53, left inclusive, as in #2155. Use every new B peak
in the file's search interval. No local time proposal, retry
or alternative detector.

For every A cut score each B candidate by the maximum absolute
Pearson correlation over all 289 offsets from −144 to +144
frames as in #2155. Use the best candidate, earlier on exact
ties. Empty pools abstain. No rejection gate. Freeze choices
before reading the hydropool trace. Score the detected center
itself within 144 frames inclusive of the fixed expected time,
without applying the correlation offset. Count available and
won opportunities on all original below-threshold queries.
Show the number of unique targets, peak reuse, candidate counts
and expectation under a uniform pick from each actual pool.

Compare with expected times shifted −500, −250, +250 and +500 ms.
Primary contrast averages only controls also labelled below,
averaging within query before file and date. Show all shifts
regardless of label separately and report exclusions. Report
each file and date and omit each file. Require positive excess
of top-one agreements above shifted times and uniform chance
on each date and after omissions. Distinguish detectability from
ranking. Reused minutes and automatic references do not establish
emissions or identity. No training or threshold optimization.
