# Availability for T-2582

A candidate needs a common clock, distinguishable whales, a rapid
train attributable to one and ordinary click marks for the other.
For a biological interpretation we also need the arrival at the second.
No previously unused release meeting these conditions was verified.
This is a search report, not evidence that such a recording does not exist.

## Catalogue and project checks

Before the first score we checked LOG, SOURCES, open PRs and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Refreshed on 24 December 2026 after the initial plan. [S2582D](../../SOURCES.md#s2582d-buzz-availability-screen)
records the catalogue version. On 23 December query DataCite
[dataset titles](https://api.datacite.org/dois) with resource-type-id
`dataset`, fields[dois] `doi,titles`, page[size] 700 and query

- `titles.title:"sperm whale"`
- `titles.title:("sperm whales" OR "physeter macrocephalus" OR "sperm-whales")`

The first returned 356 items and the second 60 despite a total of 94.
Repeated the second after scoring on 24 December with page[size] 50
and page[number] 1, 2 and 3, obtaining 50, 50 and 4. Across all
responses 457 distinct DOI strings, including versions and irrelevant
items. Search titles for foraging, acoustic, buzz, tag, pair, simultaneous,
synchrony and prey. Title search can miss deposits or non-indexed data.
No claim of having downloaded every dataset.

- Silva et al. [Azores estimates](https://doi.org/10.1594/PANGAEA.968456)
  report rates, insufficient to locate individual starts.
  See [S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories).
- The [Nemuro update](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8024633556)
  reports depth and temperature only in the open files. The [CETI lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011691753)
  describes simultaneous tagging but provides no verified paired time series here.
  These are leads from the thread, no files from either were scored.
  No requests were sent.

## Two instruments do not identify two whales

Following [the Mediterranean lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011212523)
after scoring, checked Greta Jankauskaite and colleagues'
[S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments) deployment
table directly. Download only [Supplementary_table.xlsx](https://zenodo.org/records/17282717/files/Supplementary_table.xlsx)
from the authors. SHA-256 `4ea25f6e930e836df9a99f1c5fbc647b2523025f385418b98851b85b0000b094`.
In Sheet1 select visualSightings of Physeter macrocephalus and compare
deployment and recovery UTC across B devices, samplingRate, groupSize
and signalType. B_D03 and B_D04 have different windows. B_D09/10
and B_D11/12 on May 12 share intervals within each pair, with group
size five. June 13 B_D15/16 share an interval with group size one.
The three pairs use 48 and 192 kHz. Neither clock calibration nor
individual click ownership is a column. Prior studies of these receivers
share the same dates. No waveform scores or negative detections inferred.
