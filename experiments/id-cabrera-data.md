# Loading the Cabrera click selections

Use Jankauskaite et al., [Zenodo 20702261](https://doi.org/10.5281/zenodo.20702261)
(CC BY 4.0). Save the unchanged annotation table as
`../inputs/cabrera-table.txt`. Place the **clip** archive
`3_CESCAB-clips-flac.zip` beside it or put original selection FLACs
at `../inputs/Cabrera/{id}.flac` using unpadded integer IDs.
The [loader](id_cabrera_data.py) uses local files only.
The [per-clip table](id-cabrera-clips.csv) pins the uncompressed
ZIP member bytes (the FLAC file itself) by SHA-256. It gives the
inclusive byte ranges of the deflated entries in the original ZIP.

For a smaller download, the optional [fetch script](id_cabrera_fetch.py)
uses curl with HTTP ranges to read just the Raven table and 24 members.
Run in an empty input folder. It checks the table hash before selection
and each clip hash before saving. Existing inputs are checked in place.

```sh
python3 -IB experiments/id_cabrera_fetch.py ../inputs
```


```sh
python3 -IB experiments/id_cabrera_data.py ../inputs
python3 -IB experiments/id_cabrera_data.py ../inputs --check
```

The first command prints CSV from the SHA-256 checked table alone.
The second requires SoundFile and validates each selected FLAC against
the archive member size, CRC32 and SHA-256, mono 240 kHz format and annotated
duration within 1 ms. Extracted files take precedence. Use
`--zip /path/to/3_CESCAB-clips-flac.zip` to force archive validation.

```python
import runpy
from pathlib import Path

loader = runpy.run_path("experiments/id_cabrera_data.py")
root = Path("../inputs")
rows = loader["select"](root)
for row in rows:
    x, fs = loader["read"](root, row)
```

Each row gives integer selection ID, ISO day, species (PM for
*Physeter macrocephalus*, D for unidentified Delphinidae), Boolean
primary flag, original recording filename and duration in seconds.
The returned one-dimensional float64 array covers the complete
selection. The table's begin time runs across concatenated recordings.
Do not apply it again to these clips.

Of 96 same-file click selections, require A1, ≥5 seconds, an unflagged
filename and no other annotation spanning that file, including whistles
and multi-file selections. This leaves 63 files. Keep dates with both
labels, yielding 24 files on six August 2024 dates. Within each date
choose the pair minimizing absolute recording-start separation, then
absolute duration difference, then PM and D IDs. The primary pairs
are 75/73, 142/150, 255/253, 1029/1035, 1119/1108 and 1296/1291 on
August 4, 5, 8, 24, 25 and 27 respectively. The glider sampled 30 s
every 7.5 minutes. The closest qualifying recordings are 67.5–330
minutes apart. The labels describe annotated intervals and cannot
verify individual clicks or exclude unmarked signals.
