# T-2019 · S06 terminal pressure-profile truncation

[T-2019](../../theories/current/terminal-censoring.md) · [Plan](plan.md) · [Date-by-cut aggregates](results.tsv)

Jacobs et al.’s S06 v2 pressure files are already examined. This replay asks whether fixed suffix cuts of an otherwise complete profile remove the last confirmed dive boundary. It uses 21 pinned 10 Hz files; the 12.5 Hz 134a file is excluded. All data are exploratory, grouped by date, and support no biological replication.

With the source files in an external `DATA/S06` folder, run from the repository root (Python 3 with NumPy and SciPy):

```sh
python3 -I experiments/terminal-censoring/score.py DATA/S06
python3 -I experiments/terminal-censoring/check.py DATA/S06
```

Expected: all 22 pinned file hashes verify, 21 profiles enter the audit, 0 exclusions, and the scorer and checker agree. Across cuts of 0, 1, 2, 5, 10, 30, 60, 120 and 300 seconds, each margin has 21/21 exact end boundaries and 0 unresolved. These are 189 nested conditions on 21 profiles, not independent observations. Since the smallest untrimmed gap from the last pressure return to file end is 1,209.7 s, even the 300 s cut is 909.7 s after that boundary; this result cannot test a file edge near surfacing. At zero cut the last-sample-as-end difference is median +5,427.9 s (range +1,209.7 to +22,728.7); at 300 s it is median +5,127.9 s (range +909.7 to +22,428.7).

The 10 m shallow threshold has no minimum depth requirement for an excursion. Examples among the reference endpoints are sw15_078c (28.4 m peak) and sw15_100a (19.7 m peak). They are pressure-defined excursions; a pressure return does not establish that a whale surfaced.

W02's suspected-release guards, applied 30 s before each flag, fall inside the final reference dive on 9 profiles. [The individual overlap table](release-overlaps.tsv) records their boundaries. Excluding those 9 leaves 12 profiles and 0/108 unresolved conditions, with 12/12 exact ends at every margin ([release-excluded.tsv](release-excluded.tsv)). This sensitivity was added after review and cannot restore proximity to the file edge.

The input files remain external. The manifest and checksums are in [`translator/sensors.sha256`](../translator/sensors.sha256). S06 v2 terms and credits are recorded in [SOURCES.md](../../SOURCES.md#s06-depth-and-posture). Only date-level derived aggregates are published.
