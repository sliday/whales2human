# DCPP-C phase audit · T-2037

[Result](../../theories/failed/dcpp-phase.md) · [Initial plan](plan.md) · [Challenge after scoring](challenge.md) · [Source terms](../../SOURCES.md#s2037d-dcpp-c-phase-audit) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2037)

Run from the repository root with Python 3.12, NumPy (tested with 2.3.5) and curl. Each script reads only pinned public TSVs, at most 300,000 bytes each. They verify SHA-256 before parsing. No external analysis code or audio is downloaded. The independent check needs only the Python standard library and curl.

```sh
cd experiments/dcpp-phase
python3 -I audit.py > /tmp/dcpp-main.txt && diff -u results.txt /tmp/dcpp-main.txt
python3 challenge.py > /tmp/dcpp-delay.txt && diff -u challenge.txt /tmp/dcpp-delay.txt
python3 -I check.py > /tmp/dcpp-check.txt && diff -u check.txt /tmp/dcpp-check.txt
```

All three commands should produce empty diffs. The challenge imports the local audit module. For an offline run add `--offline DIRECTORY` before redirection to each command. Supply the original files below in that directory, preserving line endings. All come from @meowfield's #1425 at 81557bd2533e356b49079a8c81505ce2ffdad3e1.

* [dclde15-pace-coupling-bins.tsv](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-bins.tsv) · SHA-256 `ec0fae306b6f9495ebe8fc01ba3ce52c06000293e922219ad71b63e8c856c04d`
* [dclde15-pace-coupling-rows.tsv](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-rows.tsv) · SHA-256 `e96d8e0cd4a75f5273e34875b2ab2c9d7bb2f9d4a9611abedb74fa431640bde4`
* [dclde15-pace-coupling-posthoc-l32-rows.tsv](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-posthoc-l32-rows.tsv) · SHA-256 `8d05e47dea18e1bac18fbc09e54a43a5f6885ecdfa2a7022281bf702af585371`

## Shared recordings

S2037D reuses the [parent manifest](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-manifest.tsv) and [file digests](https://github.com/meowfield/whales2human/blob/81557bd2533e356b49079a8c81505ce2ffdad3e1/experiments/dclde15-pace-coupling-files.tsv). Times are UTC in December 2012. Each row represents one 2,250-second mono HARP file in deployment DCPP-C 01_1. File digests in the parent were not recomputed here. The corrected segments below are the ones contributing decisions in the supplied sensitivity table. They are alternate views of the same files.

| Date | File start | Primary span in seconds | Line 32 span | Primary / alternative decisions | Prior use |
| --- | --- | --- | --- | ---: | --- |
| 11 | 16:18:45 | 0–2250 | 0–1264 | 37 / 35 | #1425 and potential overlap with #1062 burst screen |
| 12 | 00:26:15 | 0–2250 | 605–2250 | 134 / 130 | #1425 |
| 14 | 07:46:15 | 0–2250 | 0–2250 | 13 / 13 | #1425 |

Only one reading at a time enters a score. Each date is held out once, training on the others. Single-date omissions refit on the remaining dates unless explicitly labeled fixed. The December 9 burst reference never enters a fit. The 2016 and 2018 [California rate study](../../theories/failed/california-rate-coupling.md) used different campaigns. No new or reserved sample.

## Verification

[audit.py](audit.py) rebuilds the decisions from bins, checks the rounded row table, computes the mask by interval intersection in tenths of a second and uses standardized ridge regression. [check.py](check.py) reads only the rounded decision rows. It identifies affected bins by residues 0 and 7 modulo 15 for the nominal phase, rotates all 15 placements by whole bins, joins consecutive rows to recover delayed predictors and solves the centered equations by elimination with population variance on the diagonal. The whole-bin rotations traverse the same placements in a different order because 10 and 75 have greatest common divisor 5.

Expect 184 rows, 113 outside, phase rank 11, and a delayed sign reversal after omitting bin 134 on December 12. Tiny last-digit differences can arise from rounding and linear algebra libraries. All calculations were implemented by the same agent. The second program checks arithmetic, with no independent validation of click labels.

The final decomposition in challenge.py was added after the single-decision scan. It compares withholding the identified score with withholding that observation from the fits too. No gate changed. Timing, contamination and attribution limits apply to all rows.
