# Replay one 1972 sperm-whale encounter

**Status: proposal for independent remeasurement.** The maintainer reproduced the arithmetic from our numerical table, not the delays from WHOI master material. The third-party archive links below are retained only as provenance for the analyzed version, not recommended as authorized review downloads. Do not upload audio.

[Per-series numerical arrival/delay summaries for review](ARRIVAL-SUMMARIES.md). No archive recordings are redistributed.

**Question:** did the original paper's late matched click counts precede the start of its reported approach? This is a retrospective time-order check, not an independent test that a whale understood a signal. See [the result](../../theories/current/watkins-reunion.md) and [the staged plan](PLAN.md).

## Inputs

- Recording: [Watkins Marine Mammal Sound Database](https://www.whoi.edu/press-room/news-release/historic-marine-mammal-sound-archive-now-available-online/), Woods Hole Oceanographic Institution and the New Bedford Whaling Museum. The research archive mirror supplies [7200900F.flac](https://archive.org/download/wmmsdb/7200900F.flac), a **4.79 MB multiplexed** original containing all four receivers, not a mono recording to interpret at face value. It decodes to 2,342,014 samples per receiver at 40 kHz; demultiplexing was checked sample for sample against all four separately distributed channel files, 7200900G/H/I/J. The optional [long same-date comparison 7200900P.flac](https://archive.org/download/wmmsdb/7200900P.flac) spans approximately 19 minutes and includes the events in the small file. Different clocks, same encounter. Do not count these as additional animals. Required archive credit: **Watkins Marine Mammal Sound Database, Woods Hole Oceanographic Institution**. Credit to William A. Watkins and colleagues; recorded source and use history: [S63W](../../SOURCES.md#s63w-watkins-database).
- Printed diagram: William A. Watkins, *Acoustic behavior of sperm whales*, Oceanus 20(2), 1977, pp. 50–58; [Fig. 8, p. 57](https://archive.org/details/oceanusv2002wood/page/57/mode/1up), PDF page 61. The reproduction of the JASA diagram was digitized from [the complete library volume](https://archive.org/download/oceanusv2002wood/oceanusv2002wood.pdf) by identifying its two rows of boxes and eleven time-axis ticks.
- Historical interpretation: [Watkins & Schevill, *Sperm whale codas* (JASA, 1977)](https://doi.org/10.1121/1.381678) reported the movement and matching rhythms; the Oceanus diagram, not a newly redrawn JASA figure, is the image fitted here. The independently fitted ratios are empirical, **not verified calibrations of tape speed**: median 1.1445 excerpt seconds per printed second on the four receiver channels (range 1.144–1.146), and 1.154 on the long mono transfer. The two digital files have different clocks.
- SHA-256 checks and exact public sources: [inputs.py](inputs.py). Source recordings and associated catalog metadata are for personal/academic use, not commercial use or redistribution. Respect the custodians' terms; do not upload the source files, chart or acoustic excerpts. All commands keep inputs **outside the repository**. No new hydrophones, contacts, or playback experiments are involved.

## Reproduce

Python 3.12 with NumPy 2.3.5, SciPy 1.17.0, PyMuPDF 1.26.6 and the FFmpeg 7.1.6 command-line binary were checked. The main replay needs the short FLAC and PDF. For a full replay including archive-wide controls, also obtain the larger FLAC with `--long-check`. If you prefer to download manually, put the original files with their exact names in the same cache directory.

```bash
cd experiments/watkins-reunion
CACHE="${TMPDIR:-/tmp}/watkins-reunion-inputs"
export OPENBLAS_NUM_THREADS=1
python inputs.py "$CACHE" --long-check
python replay.py "$CACHE" --long-check > "$CACHE/primary.json"
python recount.py "$CACHE" "$CACHE/primary.json" > "$CACHE/energy.json"
python controls.py "$CACHE" > "$CACHE/clock-controls.json"
python stress.py "$CACHE" "$CACHE/primary.json" > "$CACHE/sensitivity.json"
python omissions.py "$CACHE" "$CACHE/primary.json" > "$CACHE/omissions.json"
python check.py "$CACHE/primary.json" "$CACHE/energy.json" "$CACHE/clock-controls.json" "$CACHE/sensitivity.json" "$CACHE/omissions.json"
```

Quick version: omit `--long-check` in the first two commands and omit `controls.py`, `stress.py` and `omissions.py`; run `check.py` with its first two JSON paths only; the movement comparison and independent energy recount still work. Compare your output with the versioned [short expectation file](expected.json). [PLAN.md](PLAN.md) records the retrospective question and the early clock-search failure, not numerical scoring settings. The three waveform settings (frequency bands, peak levels, window shrink and overlap guards) are listed in [core.py](core.py); the four energy-only settings are listed in [recount.py](recount.py). The public analysis first records these exact settings together with the ordering results, after the case and its published chart had already been inspected. We cannot establish that each setting was fixed before the first look at the computed ordering, and treat all seven as exploratory rather than a prospective test. Other settings were tried: a nominal clock search failed, and the wider clock grid in [stress.py](stress.py) sometimes lost the order or abstained. The pulse-omission and post-hoc consistency variants in [omissions.py](omissions.py) were added after observing the initial ordering; they sometimes invalidate or omit the fourth comparison. No settings were confirmed on a held-out whale.

## What the numbers represent

1. The graph supplies the row labels of **19** acoustic series, not tags or listener identities. `register.py` builds a time series of recurring impulses independently of those labels. It searches clock ratios 0.45–2.15 where source coverage permits. Only two fixed blocks (4–24.5 and 40.5–48.5 printed seconds) contribute to fitting. Redrawing the eight boxes entirely inside the hidden center leaves the fitting weights exactly unchanged. The central score then uses 25.5–39.5 seconds with no refit. The optional scrambled controls refit interval order across the entire long file; they do not infer biology.
2. `core.py` locates energy peaks in time periods exclusive to each printed series. Shrink each bar by 5–40 ms, expand competitors by 85–150 ms, require three peaks separately in both directions per hydrophone pair or abstain. For each pulse compare short windows using partially whitened, signed-lag waveform correlation; combine the median bidirectional measurements on **all six** pairs. No counting filter, expected coda pace or raw location is supplied. The nine comparisons center on even series. The four before the switch were scorable, the two matched comparisons were not, and all three later comparisons were scorable. Printed temporal roles can still be wrong; local propagation paths need not be distinct whales.
3. Output `source_fingerprint_disparity_ms` entries contain (a) the maximum delay discrepancy over six pairs, using linearly interpolated values of the other role from the two nearest bracketing series; (b,c) alternative limits if each pair takes any value between its bracketing measurements, not continuous-track confidence bounds; (d) the maximum for each of four three-microphone subsets. There are **six measurements of the same encounter**, not six biological replications. An entry of `null` is **unscorable**, not a zero difference. `recount.py` independently measures non-negative impulse energy rather than waveform phase, using its own peak selection, detector, windows, sampling rate and code.
4. `stress.py` changes the common clock, reruns peak selection and scoring and compares each candidate clock with the actual early/late sound on each microphone. These are engineering sensitivity checks, not confidence intervals. Poorly fitting clocks can reverse the measured ordering, particularly at the edge of overlapping bars. Report that failure rather than using this calculation on unregistered recordings.

All field descriptions and later reuses are credited in the [result page](../../theories/current/watkins-reunion.md). Nothing in this experiment proves a recipient heard a particular click, assigns an intended addressee, or translates a coda.

[Run report and point of continuation](runs/2026-12-22/REPORT.md).


## Does omitting a pulse change this?

Without dropping any selected events, every scorer gave a lower fourth comparison. The first **three** together are more reliable than the fourth. Removing up to two common events per series (each located at all four receivers) leaves the first three strictly ordered in every scorable case across three primary scorers. In one setting, however, removing two events from the fourth comparison's own series alone gives 35.06 ms instead of 1.77 ms: one forward/reverse microphone-pair estimate disagrees by 70.05 ms. No evidence says those two actual pulses were bad. As a **post-hoc** diagnostic, rejecting reciprocity or triangle errors >1 ms leaves 1.62–1.82 ms for the fourth comparison *when scorable*, but produces abstentions; at a stricter 0.3 ms all three settings abstain for that comparison. The first three show pre-match convergence without using the fragile fourth one. This is one encounter.
