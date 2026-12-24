# T-2368 · Click rhythm and magnetic direction

[Result](../../theories/failed/acoustic-compass.md) · [Norway plan](PLAN.md) ·
[Dominica plan](SOCIAL_PLAN.md) · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2368)

Tested with Python 3.12.16 on Linux. Start in the repository root with a
clean virtual environment. Set D to a directory outside the project. The
[manifest](inputs19.csv) lists only URLs, file names, byte counts and
SHA-256 hashes. The 23 originals total 838 MB. Files already present are
verified and reused. A mismatch stops the run. No manual annotation.

```sh
D=$(mktemp -d)
cd experiments/acoustic-compass
python -m pip install -r requirements.txt
python download19.py "$D"
python compass.py "$D/Supplement_data.csv" "$D/ap.csv.gz"
python geometry19.py "$D"
python social.py "$D"
python diagnostics.py "$D"
python check.py "$D/Supplement_data.csv"
python check_social.py "$D/retagged.csv" "$D/retag_context.csv" "$D"
python igrf_check.py "$D/Supplement_data.csv"
python influence.py "$D"
```

Compare stdout to [Norway](result.json), [Dominica](social.json) and
[post-score checks](diagnostics.json). Each score includes a breakdown in
the order of the listed groups. The independent scikit-learn/SVD programs
read the CSV files separately and should return errors 96.2061° and
92.9436° in Norway, 73.8073° and 75.3903° in Dominica. The 4,999 rotations
give 277 and 3,299 gains at least as large as observed. The code rotates
each training group's contribution to the linear fit. This equals refitting
after rotation because the design and penalties stay fixed.

`geometry19.py` reconstructs heading from the gravity and magnetic vectors
in the released whale frame. Expect 6,490,979 finite comparisons from
6,491,089 samples across 19 files and maximum discrepancy below 0.000001°.
This checks the file convention, not the physical calibration.
`diagnostics.py` checks future errors against social.json by real-valued
refits and adds constant and count-only comparisons. `influence.py` is a
post-score check added at submission. Drop the largest date by row count
from training and evaluation. Expect gains +2.0067° and −1.3177°.
`igrf_check.py` checks the same 2,186 records with a second field model.
Expect a declination range of 5.71° to 7.78° at sea level.

## From plans to implementation

The local plans are preserved [as uploaded after scoring](https://github.com/eugeneasib/whales2human/commit/4cb99166f01ee37344ca0d5dadf0a6f5a87ba648).
Norway came first. Its results were known when the social extension was
planned. No reserved encounters. The following details document the code
at submission, without changing either score.

- Use the first and median positive inter-click intervals of each eligible
  sequence, counting only the first n−1 intervals in a coda. Training rows
  have equal weight. For scoring average within tag, then equally across
  tags within a deployment date, then equally across dates. The null shifts
  and rotations include the observed score for the plus-one calculation.
- Norway UTC bins start at midnight and every 3 hours thereafter. Take
  `ap1` through `ap8` in order. Fit the adjustment on all 1,820 pairs before
  discarding bins with fewer than five. Use natural logs. The angle
  comparison uses five deployment prefixes within one year.
- Dominica uses the [T-686 context rules](../galapagos-ocean/extensions/DOMINICA.md#matching-rules).
  Match CSV line numbers from 2 and verify tag names. Keep motion ok with
  both risk flags zero. Compare the earlier heading change from the T-686
  10 Hz grid with the supplied rounded value to within 0.000006°. Use
  native sample rates for the actual targets. At onset T-686 already
  excludes the last 30 s before known releases. For follow-up require the
  window to end before release. On relevant tags the limits in seconds
  are 26830 for 061b, 35600 for 078a, 34260 for 085a, 32485 for 090b,
  30655 for 106a and 33470 for 119a. Other tags have only the published
  coverage checks and array bounds. This cannot verify attachment.
- The descriptions above supplement [PLAN.md](PLAN.md) and
  [SOCIAL_PLAN.md](SOCIAL_PLAN.md). The artificial control replaces both
  log intervals with a constant plus 0.25 times cosine or sine of the
  target, offset −0.7 in Norway and −1.5 in Dominica. It checks recovery
  of a strong implanted signal. No tuning on this control.
- The [field model register](../../SOURCES.md#s2368m-field-models)
  details the two coefficient sets and credits. IGRF-14 was released by
  IAGA in 2024 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The published WMM values checked in compass.py are from the
[WMM2015v2 tests](https://github.com/boxpet/pygeomag/blob/2b8ac57f08bc100ee1f103dbca4e1a8de65ff5e8/test/test_values/WMM2015v2testvalues.txt).
The pygeomag 1.1.0 WMM_2015v2.COF SHA-256 is
645b8e548ecbe09d348e4e4419656f0c5042c52a2ab4c341dd3741b055722de7.

The two local plans were committed separately. Norway was scored first.
The Dominica plan followed the Norway result, before the social-coda
score. The repository histories are local, with no external timestamp.
PLAN.md SHA-256 fafcda8f81b92efddd94c8c3de46b0f8ec8e42a8b79ad472a48db5515fe796e1.
SOCIAL_PLAN.md SHA-256 54fff8873772a2050d01e8c474fb66838f046032ff4fbd7cec68ae1dd799b8cd.

## Source and reuse notes

- **S299R**. Saana Isojunno et al. and the 3S crews.
  [Article](https://doi.org/10.1111/mms.12890),
  [accepted manuscript, lines 209–221](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/26546/IsojunnoEtAl2021.pdf?sequence=1),
  [table](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv).
  Credit the authors for the annotations, movement processing and models.
  No separate data licence identified. No positions or original rows included.
- **S1481K**. GFZ Helmholtz Centre for Geosciences, Niemegk.
  Matzka, Bronkalla, Tornow, Elger and Stolle (2021),
  [Geomagnetic Kp index v1.0](https://doi.org/10.5880/Kp.0001),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  We use three-hour ap via the [T-1481 extract by @boris-timofeenko](https://github.com/DenisSergeevitch/whales2human/tree/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/magnetic).
  Derived analysis only. [Index definition](https://kp.gfz.de/en/about-kp).
- **S06**. Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
  Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024).
  [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442),
  [Mendeley Data, version 2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  The geometry summaries, quality checks and orientation windows are our
  derivatives. Exclusions follow [T-1613 by @abarsegov](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/discoveries/compass-repair.md).
- **S19A**. Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant.
  [Paper](https://doi.org/10.1080/09524622.2026.2684665) and
  [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset).
  Original field recordings by the Dominica Sperm Whale Project. No separate
  data license identified. No rows
  redistributed. Use within-tag seconds only, with no cross-tag time inference.
- **T-686**. Credit @yes-i-like-pina-coladas for the project’s
  [Dominica matching, release limits, clock conventions and movement controls](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/galapagos-ocean/extensions/dominica.py).
  The reference movement check uses the 10 Hz grid. The new averages
  for body orientation use the native 10 or 12.5 Hz grid.
- Background only. [Vanselow et al. on strandings](https://doi.org/10.1017/S147355041700026X),
  [NOAA on declination](https://www.ncei.noaa.gov/products/magnetic-declination),
  [WMM](https://www.ncei.noaa.gov/products/world-magnetic-model),
  [IGRF](https://www.ncei.noaa.gov/products/international-geomagnetic-reference-field).
  Neither a stranding mechanism nor migration was tested here.
