# Do spectral changes carry across two tags?

T02 · @Shalimov04 with OpenAI Codex · 24 December 2026 · exploratory.

On the Dominica dates in [#168](../theories/current/vowel-match.md)
and [#1017](../theories/current/spectral-imitation.md), B kept its
category in all 18 same-rhythm returns in the latter test. A change
in the **shape** within a category could still precede a similar
change on B's own tag. [#2412](https://github.com/DenisSergeevitch/whales2human/pull/2412)
used one recorder on different, later remote files and its gain
survived time reversal. Here constant receiver differences cancel
from changes. If A carries timely information those changes should
beat older ones and rotations between A cues in the same direction.

## Freeze before scoring

All four dates are used, including the [two with conflicting
credits](../theories/current/paired-turns.md). Saw coverage counts
and the above results. No fit, no confirmatory test or alpha spent.
One primary forecast, both directions. Use the pinned
[S19A](../SOURCES.md#s19a-retagged-deployment) series and
[S182C](../SOURCES.md#s182c-click-spectra) powers by coda number.
Use Coda, same and claimed as in [#244](vowel_move.py) and that
study's published offset in tag seconds, second minus first.
119a/b −1870.161, 078a/c −2466.838, 090a/b −1449.715 and
091a/b −2000.202. Fixed retrospective calibration, including
later marks. Apply [S1821W](../SOURCES.md#s1821w-wear-estimates)
on each tag with 30 s inward margin. Use closed bounds.

1. For any wearer claim (either role flag), require both flags,
   3–41 clicks, positive gaps, full ordered spectra and the entire
   series inside wear for a usable spectrum. Order by start then
   S19A line including header. Use the median across the first
   three clicks of log shape. For each click average powers
   within six octave halves starting at 1500 Hz and ending at
   12000 Hz (lower bound included, upper excluded). Require
   positive means. Take 10 log10 and subtract that click's mean
   over bands. Recenter the six medians the same way.
2. For usable A require exactly one series on B starting within
   0.5 s of its mapped start, same count and each gap within
   2 ms. Require positive gaps, Focal 0 and Whale ≥2 on B.
   Release at the later of the two aligned ends plus 50 ms.
   Require the copy through release and the next 10 s inside B
   wear and release inside A wear. Exclude any B claim intersecting
   [copy start, release]. Require that A does not overlap any
   other A claim through release, using the same closed rule.
3. For each tag take up to three latest claims starting strictly
   before A or its copy, no more than 30 s back, with the same
   REC as that tag's cue or copy. Need at least one each and all
   taken usable. Use only the first qualifying cue per last B
   (in release order, lower cue line first on ties). No second
   chance. This is the attempt list. Score the first subsequent
   B claim only. Require unique onset 0.2–10 s after release,
   same REC as copy and usable. No outcome assigned otherwise.
   Report exclusions and distinct targets. No inference of silence.
4. Let X and Y be the past means on A and B, L the latest B,
   and Q the latest A before the cue. Own = .8 L + .2 Y.
   Context = own + .1 (X − Y). Test context + .1 (cue − Q).
   Compare also repeating L, subtracting that change and using
   .1 (Q − penultimate A) instead, zero if unavailable. Compare
   to every nonzero circular rotation of cue changes over scored
   rows by release within tag direction (singleton unchanged),
   averaging losses. Report per-date counts, distinct directions,
   errors and a miss. Average squared dB errors over bands,
   then attempts within date then dates equally. Give ranges
   deleting each date and each direction where defined. Reused
   turns on a date do not give independent uncertainty.

With at least ten scored attempts retire this forecast on the
available panel if it fails to beat context or own. Below ten
call it inconclusive. A lead requires ≥2% gain over each, beating
all other comparisons, positive gains against context on each
of ≥2 dates with ≥5 scores each, and after each direction omission.
Also require a gain over context on both checks below with ≥5 each.
Otherwise inconclusive. As checks separately keep (a) A, Q and L
sharing a nonempty guy_coda_type and (b) no double wearer credit
on any contributing wearer row per #244 flags across all tags
for the day, including B's target. These retrospective checks
cannot change the predictions. Recompute from source independently.
Even a pass leaves orientation, depth, interference, annotation
boundaries, clock uncertainty and a common situation unresolved.

## Release correction after the first run · 24 December 2026

An audit after 2e770d8bb found that the search for a unique copy
could still admit a **start** after the forecast. On 27 of 32
attempts the window closed up to 145 ms after release. The first
results (21 scored, context 3.427304 versus cue 3.385359) stay as
retrospective measurements. They cannot establish a timely gain.

Freeze this repair before recomputing. Keep the same candidates,
but always wait until (i) A has ended on its mapped clock,
(ii) its mapped start plus 0.5 s has passed and (iii) **every**
B series starting in that closed ±0.5 s window has ended, including
any that cannot be a copy. Release 50 ms after the latest of these.
Only then test the link. This requires the annotation stream to
indicate active series and completion. Rebuild the whole panel,
including both overlap checks, wear, first cue per last B, and the
unchanged forecast horizon measured from the new release. Do not
treat the two runs as independent evidence. Keep all other rules.
If this comparison cannot meet the original criteria, do not try
other release times. Check the repaired decisions from prefixes.
This still uses a retrospective clock, grouped marks and spectra.
