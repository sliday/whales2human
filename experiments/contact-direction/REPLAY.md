# Reproduce the negative result

23–24 December 2026 UTC · @khakhulin · OpenAI Codex designed and ran both
implementations, prepared the text and verified the outputs. No second
human analyst or independent encounter replication. The study started
from [whales2human at 667c0b7](https://github.com/DenisSergeevitch/whales2human/tree/667c0b7ac7a60e8c0f6ebc694bab8f49964532d6).
The code reads numeric data only. No downloaded software is needed from
the source releases. Read the source terms and obtain authorized copies
independently. No source data or position files are in the package.

## Run

Use Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 for the reference build.
The models fit locally with no network access. The scripts use assertions, so
leave optimizations off. In the repository or unpacked folder, start in
`experiments/contact-direction`. The unit tests use generated fixtures only.

~~~sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -IB test.py
~~~

For a full run set `D` to your external input directory described below.
Set `ADEON` to the directory containing the four derived tables. In a
checkout of the base revision they already exist at `../adeon`. The
reproduction bundle omits those tables. Set `OUT` to a new output folder
outside the source tree. Each score file is created exclusively. The
following is the complete sequence, superseding the short command in PLAN.md.

~~~sh
set -eu
: "${D:?set D to the external input root}"
: "${OUT:?set OUT to a new output directory}"
ADEON=${ADEON:-../adeon}
test ! -e "$OUT"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -IB run.py "$D" "$OUT"
python3 -IB stress.py "$D" "$OUT" "$ADEON"
python3 -IB side_check.py "$D" "$OUT"
python3 -IB audit.py "$D" "$OUT" "$ADEON" > "$OUT/audit.txt"
python3 -IB side_audit.py "$D" "$OUT" "$ADEON" > "$OUT/side-audit.txt"
cat "$OUT/audit.txt" "$OUT/side-audit.txt"
diff -qr results "$OUT"
~~~

Expect 17 tests, 236 source files plus 4 derived tables verified,
8 opportunities and 5 active corrections, gain −40.720824 deg², 351
movement examples, 290 track windows, 76 separating and 16 separating
under the two-metre bound. The [direction audit](results/side-audit.txt)
adds 9/62 wearer and 12/54 other passes. Eight of 256 possible individual
side assignments and zero of eight whole-chunk assignments beat both
rivals. The ten files in [results](results/) are
the reference output. All should match on this build. Other math libraries
can change last digits. The [audit](audit.py) checks decisive mean squared
errors within 1e−8 and rounded individual differences within 1e−6.
It reads the original inputs again and uses time-domain correlation with
cardinal interpolation, an independent basis solve, augmented least squares,
complex-number track angles and sign-admission counts. It checks the
principal scores, dates, opportunities, position bound and induced artifact.
It shares data and some SciPy routines. It does not independently verify
every sensitivity, random simulation or original researchers' annotations,
paths or ADEON derivations. See the [reference audit](results/audit.txt).

## Input layout and attribution

Use the relative names in [pins.sha256](pins.sha256) under `D`. These
manifest entries are local to this study. The original global manifests
and existing readers are unchanged. Review the project's
[source ledger](https://github.com/DenisSergeevitch/whales2human/blob/667c0b7ac7a60e8c0f6ebc694bab8f49964532d6/SOURCES.md)
for overlap and qualifications.

### Dominica

The Dominica Sperm Whale Project collected these recordings.
**S06** · Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen,
[The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442),
2024. [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Put the
11 listed prh10 MAT files under `S06/`. We use 10 Hz depth, pitch, roll,
heading and the evaluation tag's orientation vectors to derive forecasts
and side estimates. We avoided the known faulty compasses identified by
@abarsegov. The early release limits use [W02](https://github.com/DenisSergeevitch/whales2human/blob/667c0b7ac7a60e8c0f6ebc694bab8f49964532d6/discoveries/dive.md).

Dates in training were 16 and 29 April 2014, 19, 26 and 31 March and
7 and 10 April 2015, 12 and 24 April and 12 May 2016. 7 April 2015
contributed no qualifying case. The one test date was 2 March 2015.
Training includes later dates. This is a between-date comparison, with
no claim of a chronological or untouched test. No other view of that
test deployment was used in training.

**S07** · Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores
García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi
Goldwasser, [WhAM](https://arxiv.org/abs/2512.02206), NeurIPS 2025.
[DSWP release a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Place each `N.wav`, N=1204 through 1422 inclusive, in `S07/`.
Use the file view or replace `tree` with `resolve` in that URL and append
`/N.wav`. Verify all 219 hashes, measure stereo prefixes on matched clips
only. Ordering follows @egbred [#914](https://github.com/DenisSergeevitch/whales2human/pull/914).
Orientation calibration follows @svetamorag
[#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474).

**S19A** · Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
[Exploring statistical relations between coda sequences of Dominica sperm
whale pairs](https://doi.org/10.1080/09524622.2026.2684665), 2026.
Put the [original table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
in `S19A/` under its original name. Dataset terms unclear, link only.
Use local labels, starts, intervals and clip alignment, with no caller
identity inference. Rows 2–219 form the stereo subset. Surface annotation
is incomplete. We score observed starts only.

### Bahamas

**S185B** · AUTEC and US Naval Undersea Warfare Center, 25 March 2002
benchmark for the 2005 Monaco workshop. Estimated tracks from Hervé
Glotin, Frédéric Caudal and Pascale Giraudet, [Whale cocktail party](https://glotin.univ-tln.fr/oncet/GLOTIN_etal_Whale_Cocktail_Party_Int_JOURN_CANADIAN_ACOUSTICS_spring2008.pdf),
2008, and the ONCET team in Toulon. As in [#185](https://github.com/DenisSergeevitch/whales2human/pull/185),
use the [B3 directory](https://glotin.univ-tln.fr/PIMC/DEMO/demo_3d/data/).
For k=1 through 5 save `position_baleine_{k}.txt` as `S185B/autec{k}.txt`,
substituting the number for {k} (e.g. `S185B/autec1.txt`). No separate
license identified, link only. Use the horizontal components in a
single-encounter geometry rehearsal. No signal labels or demo code.

### ADEON

**SADEON** · University of New Hampshire, JASCO Applied Sciences and
the ADEON team, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90),
NOAA NCEI, 2017–2020. Consult NCEI use and citation terms. We read only
the four derived tables from @abarsegov's
[#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254),
[#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256)
and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).
Use the basenames in [bearing.sha256](bearing.sha256) in the
[fixed repository directory](https://github.com/DenisSergeevitch/whales2human/tree/667c0b7ac7a60e8c0f6ebc694bab8f49964532d6/experiments/adeon).
Source audio was not read here. These tables already use whole-recording
track linkage, shared selections, and estimates across time. Keep the two
panels separate. Treat the calculations as recorder-bearing diagnostics
on previously studied dates. No new animal observations.

## Decision history

- `52d0bd8f4` local plan, field prediction and hashes before scoring.
- `902d2c074` pre-score clarifications. `802b29474` implementation.
- `c04f1553d` empty training fold handled after the partial run, retaining
  the date exclusions and original nine-win criterion. The three files
  already produced were unchanged. See [the note](IMPLEMENTATION.md).
- `e025a9a32` later stress plan after seeing the negative result.
  `56404c10e` tests that plan. Its simulations do not replace the original.
- `d886deaa0` source audit and results. `283badb8d` invented-input feasibility
  screen. `e7fe66b2f` additional independent count check of position bounds.
- `9ae15145f` local report and replay guide.

The public commits above preserve the original local trees and author
dates with GitHub no-reply attribution. These results were known when
the draft opened. The local plans describe their scope at the time.
There was no public preregistration of the original analysis.

The [supplementary plan](SIDE-CHECK.md) at
[`fab0462dc`](https://github.com/khakhulin/whales2human/commit/fab0462dc7c2cb1836341f764e938dff7e06ab86)
was public before scoring the new controls. `763545ff3` implemented
them. They reuse the same observations. No additional encounter was
reserved or collected.
