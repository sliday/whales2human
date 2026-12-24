# Replay the Gulf receiver audit

[Result](../../theories/failed/gulf-receiver.md) · [Frozen method](plan.md) ·
[Sources, release and terms](../../SOURCES.md#s1812g-gulf-receivers)

Run from the repository root in a POSIX shell. Use a new directory outside
the checkout (about 2 GB). Requires curl, Python 3.11+, FLAC tools and
Poppler pdftotext. Tested on Python 3.14.6 with NumPy 2.5.5, SciPy 1.18.1
and SoundFile 0.14.0. No third-party program from the data sources is run.

```sh
D=$(mktemp -d)
B=https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam
S=$B/shru_2018/boem_ngomexpam_shru_2018_canyon
R=$B/rockhopper/dep01_s6
P=https://raw.githubusercontent.com/ponikarovskii/whales2human/14a75d40973ad43a96814f4998e194ea820411a2/experiments
curl -fLSs "$S/audio/SHRU_2018_0709_083719.flac" -o "$D/shru.flac"
curl -fLSs "$R/audio/80670GOMEX01_197K_S06_RH401_20180709_105500Z.flac" -o "$D/rh.flac"
curl -fLSs "$S/metadata/NGoMexPAM_SHRU_2018_Canyon.json" -o "$D/s.json"
curl -fLSs "$R/metadata/NGoMexPAM_Rockhopper_DEP01_S6.json" -o "$D/r.json"
curl -fLSs "$S/ancillary/GOM_PAM_2018_MP_SHRU_Rev_Final_Report_13Dec2019.pdf" -o "$D/s.pdf"
curl -fLSs "$R/docs/GOM%20PAM%202018%20MP_Rockhopper%2012%20Month%20Report%2013Dec2019.pdf" -o "$D/r.pdf"
curl -fLSs "$P/gulf-codas.csv" -o "$D/g.csv"
curl -fLSs "$P/gulf-codas-second.csv" -o "$D/votes.csv"
python3 -I experiments/gulf-receiver/audit.py "$D"
python3 -I experiments/gulf-receiver/check.py "$D"
```

Run in order. The first script verifies both audio, JSON and table hashes.
The second verifies the PDFs, reads the report rows, decodes with flac,
rebuilds the marks from the vote cards and searches arbitrary offsets by
set membership. For a manual check see Lin Tables 1 and 3 and Klinck et al.
Tables 1 and 2. The next starts in the NOAA listings are SHRU 12:26:23
and RH401 11:55:01. The filename steps are fixed inputs to the replay.

Expect 16 rows, 12 selected, 1,232 S6 bins and 105, 326, 731, 1,039 Canyon
bins above threshold. S6 and the tone control recover 7 fours and 5 fives.
Canyon and all 199 displaced versions recover zero. The weaker copy control
gives (7,5), (6,4), (5,1), (0,0). The independent check gives 9.995 km
from the reports, all 53 S6 clicks and at most two clicks per Canyon template.
