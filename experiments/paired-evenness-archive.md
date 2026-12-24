# Can the CETI logger study supply new paired dives?

Checked 23 December 2026 after [#1062 and replies](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and the [prior DataCite screen](https://github.com/DenisSergeevitch/whales2human/pull/2027).
The [CETI portal](https://ceti-tag.csail.mit.edu/index.html) describes
synchronized hydrophones and motion sensors. The relevant question is
whether two separate worn loggers recorded the same dives.

In Vogt et al. [S147C](../SOURCES.md#s147c-logger), inspect [Table 1](https://doi.org/10.1371/journal.pone.0337093.t001)
row by row. Count deployments, since logger 7 appears three times.
All ten rows report audio. Seven also report behavioral and environmental
data. Requiring at least two dives leaves five rows, logger IDs 1, 2,
6, 7 (530-minute deployment) and 8. This leaves at most ten unordered
pairs to investigate before checking simultaneity. It establishes zero
verified pairs from this table. It gives durations without the absolute
start times needed to intersect deployments. Multiple hydrophones on
one tag cannot supply a second whale's motion.

The [article's availability statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC12697950/#data-availability)
points to the article and supporting material. The publisher XML lists
one [31-page appendix](https://doi.org/10.1371/journal.pone.0337093.s001).
I found no paired continuous waveform and depth files there. The footnote
about unavailable data in Table S11 concerns device comparisons. It
does not establish an access policy for field recordings. No conclusion
about unlisted or restricted archives follows.

## Repeat the screen

Use curl and Python 3 outside the checkout. Compare the table's two
retrieval columns and dive count as above. Inspect the supplement for
deployment clocks and paired raw files. No field data downloaded.

```sh
base=https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0337093
curl -fsSL "$base&type=manuscript" -o logger.xml
curl -fsSL "$base.t001&type=large" -o table.png
curl -fsSL "$base.s001&type=supplementary" -o appendix.pdf
python3 - <<'PY'
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET
for name in ('logger.xml', 'table.png', 'appendix.pdf'):
    print(name, sha256(Path(name).read_bytes()).hexdigest())
for s in ET.parse('logger.xml').iter('supplementary-material'):
    print(s.get('id'), s.get('mimetype'))
PY
```

Expected hashes in order and supplement inventory

```text
377b93d5bb3354f72c7e879c41a7c720d0b2c45eb7fcf7b78e93093ea25b725c
69e1608d0fc889beb68db2e815d8bf73e2cc8d98a3243aeceaf97b5803d63875
c914d3a92e9272ccd02c18004247711cc7160168b95b2fc687f59092e439a2d0
pone.0337093.s001 application/pdf
```
