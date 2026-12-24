# A day of photo-ID retained every false name on the 2005 panel

[T-2129](https://github.com/DenisSergeevitch/whales2human/pull/2129) · [Plan 57fd6050c](id-independentset-plan.md) · [Derived rosters](id-independentset-rosters.csv) · [Counts and day omissions](id-independentset-results.txt)

**Retire the same-day veto for these calls.** In eight later 2005
recording days the photographed animals included every name issued by
the adjusted [#1802](id-tailgate.md) rule, even when the true name was
removed from enrollment. A photo can corroborate presence sometime on
a day. It cannot say which animal clicked. Missing images do not show
absence.

| Test on reused 2005 recordings | Correct retained | Incorrect retained | Masked retained | Outsider retained |
|---|---:|---:|---:|---:|
| Adjusted |72/72|11/11|66/66|0 issued|
| Nearest |109/109|28/28|137/137|16/16|

Enroll 5560, 5561, 5703 and 5727 on 23 January 2005. Evaluate at
day end on 137 later known clips and 16 of 5130. Masking reruns the
decision after deleting the true name and its calibration examples.
Six days had all four names photographed. On February 1 the photos
lacked 5727 and on March 2 they lacked 5703. Both 5560 and 5561 appear
on every day. Retention of correct minus masked calls was zero with
each day omitted. Two of seven nonidentity roster shifts exceeded zero,
one tied. The planned 50% masked-retention ceiling failed.

On 15 February 2007 the same veto removed all five adjusted errors
out of 13 queries on each channel. Both channels cover the same events.
None of the four enrolled labels was photographed, so any proposal
would be rejected. There were no known targets to test the cost.
That observation cannot establish an ability to distinguish callers.

## Attribution and coverage

[Konrad, Frasier, Whitehead and Gero (2018), S1663B](../SOURCES.md#s1663b-dominica-photographs)
released photo identifications by the Dominica Sperm Whale Project
(CC0, [archive](https://zenodo.org/records/4937636)). Like
[#1663](../theories/current/encounter-gap.md), use Year, Month, Day
and positive integer IDN, dropping Class M. Of 25,001 rows, 21,024
survive. DateTime disagrees once but yields identical sets on every
analyzed date. All eight distinct acoustic IDNs appear in the photo
archive. All 23 distinct label-days including enrollment have matching
day-level IDNs. The shared Dominica numbering and dates support this
roster comparison. No exact time join is possible from the historical
catalogue and image linkage at event level remains unverified.

These modalities share field effort. [Gero, Whitehead and Rendell (2016),
Individual, unit and vocal clan level identity cues in sperm whale codas
(S24G), §2.2](https://doi.org/10.1098/rsos.150372) used pulse intervals
from photo-identified animals and restricted assignments to animals
present. [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)
reports overlap with S01. We cannot show that this specific workbook
supplied those decisions. Agreement may reflect label construction.
[#1645](../theories/current/unit-drift.md) uses the same photo archive
for unit associations. This is a new comparison on shared days and
cannot independently validate source assignment or a listener outcome.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use [#1802 derived tables](id-tailgate.md#replay) and the committed
roster summary. Python 3.11 standard library suffices. For regeneration
use openpyxl 3.1.5 and save the S1663B workbook outside the repository
as ../inputs/independentset/photo.xlsx. The raw invocation checks its hash,
rebuilds the roster and prints the row counts before the same results.

~~~sh
python3 -IB experiments/id_independentset.py | cmp - experiments/id-independentset-results.txt
python3 -IB experiments/id_independentset.py ../inputs/independentset/photo.xlsx
git diff --exit-code -- experiments/id-independentset-rosters.csv
~~~

The [separate check](id-independentset-check.txt) rebuilds the adjusted
decisions using integer rank comparisons and reads the photo workbook
directly. Columns after the original issue count give retained counts
under shifts zero through seven.

~~~sh
python3 -IB experiments/id_independentset_check.py ../inputs/independentset/photo.xlsx | cmp - experiments/id-independentset-check.txt
~~~
