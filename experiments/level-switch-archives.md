# T-1875 · Search for paired waveforms and pressure

On 23 December 2026 we checked the [deployment requests](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and public records for overlapping tags with continuous raw audio,
synchronized depth and identifiable direct arrivals on multiple dives.
These are coverage checks. Only [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
enters the [forecast](level-switch-plan.md).

* **Kaikōura, 2 March 2013.** [Guerra et al., Table 1](https://doi.org/10.1016/j.dsr.2017.08.012)
  list six complete dives for 061a and four for 061b. The reported
  6.8 and 6.4 hours on animal imply about 363 minutes of nominal
  overlap. That calculation uses attachment times. It does not align
  file starts or locate individual clicks. The [inventory discrepancy](../theories/current/paired-records.md)
  and [unsuccessful shared-train search](../theories/failed/broken-clocks.md)
  leave the correspondence uncertain. We could access click-indexed
  depth without finding the original paired audio and continuous pressure.
* **Dominica, 28–29 October 1991.** Following [@ponikarovskii's lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7972159498),
  we checked each of six entries of the William A. Watkins collection
  at the MBLWHOI Library, [RN 91818](https://archives.mblwhoilibrary.org/repositories/2/archival_objects/51208)
  through [RN 91823](https://archives.mblwhoilibrary.org/repositories/2/archival_objects/51213).
  Each lists tags 005 and 007, sonar tracking and two click channels.
  The OT fields read 1520, 1747, 1950, 2158, 0002 and 0208.
  The first and last entries are 648 minutes apart across midnight.
  This is one candidate encounter. We found no basis for assigning a
  recording channel to each animal, assuming uninterrupted coverage
  between entries or aligning measured depths with arrivals.
* **Gordon Gunter, 2025.** [NOAA Fisheries, 4 August](https://www.fisheries.noaa.gov/science-blog/day-life-scientist-tagging-sperm-whales)
  describes a tag recording sound and pressure with a programmed
  24-hour release. This report of an individual deployment does
  not establish a second overlapping tag or supply paired files.

## Repeat the metadata checks

Run in a fresh temporary directory. The DataCite query yielded zero
dataset records. It is a targeted search and misses unindexed files,
different terminology and some component datasets. The six catalogue
checks should print consecutive box numbers and True in the final column.
Results depend on live metadata. No tapes or original sensor data are
redistributed.

```sh
q='("pm13_061a" OR "pm13_061b" OR "pm13_061" OR (("Kaikoura" OR "Kaikōura" OR "Gordon Gunter" OR "Watkins") AND ("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND ("DTAG" OR "tagged" OR "tag" OR "tags" OR "transponder" OR "biologging"))) AND types.resourceTypeGeneral:Dataset'
curl -fsSG https://api.datacite.org/dois --data-urlencode "query=$q" \
  --data-urlencode 'page[size]=200' -o search.json
python3 -c 'import json; print(json.load(open("search.json"))["meta"]["total"])'
set -eu
for id in 51208 51209 51210 51211 51212 51213; do
  curl -fsSL "https://archives.mblwhoilibrary.org/repositories/2/archival_objects/$id" -o "$id.html"
done
python3 - <<'PY'
import re
from pathlib import Path
for i in range(51208,51214):
    page = Path(f'{i}.html').read_text()
    title = re.search(r'<title>(.*?)</title>', page, re.S)[1]
    print(i, re.search(r'RN (918\d\d)', page)[1], re.search(r'OT (\d{4})',title)[1],
          all(x in title for x in ('Tag 005','Tag 007','2 Hi-Fi channels')))
PY
```
