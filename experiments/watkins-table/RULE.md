# Rule, written before any cut was looked at or listened to (22 December 2026)

Already known when writing: a lane of ours found eight codas in cuts of one 1975 tape; a letter draft says tape 75011 is noted as having codas; the click settings of that lane's script. Not read: either lane's report. The catalogue notes of the 1,422 rows are not opened until the picture labels are saved and hashed. File headers, catalogue rates, cut lengths and cue strings were read.

**Clock.** The file header's rate. Where header × catalogue length disagrees by 4/3 (header 81,920, 40,960 or 30,000 Hz), mains hum stands at 60, 120 and 180 Hz on the header's clock and not at 80, so the header is right and the catalogue length is 4/3 too long. Four channels of one cut must share a rate; an odd one takes the rate of its siblings.

**Cuts.** Every catalogue row that lists *Physeter*. A header "4" cut holds four channels interleaved: it is the same sound as its four single-channel cuts and is used only if they are missing.

**Clicks.** Two bands: 1.2–4.5 kHz, and 3 kHz to 15 kHz or 0.45 of the rate (only for rates of 30 kHz or more). Envelope: 2 ms mean of the squared band-passed sound, square root, in 1 ms bins. A click is a peak at least 4 times (12 dB) the running median of 0.4 s and the largest within 40 ms on both sides.

**Coda candidate.** On all clicks, then on clicks within 15 dB and within 10 dB of the loudest click in the surrounding 5 s: a run of 3 to 12 clicks with every inner gap at most 0.5 s, silent on both sides for at least 1.5 times its largest inner gap, and a span of 0.12 to 2.5 s. *Closed*: both silences lie inside the cut. *Edge*: one or both are cut short by the end of the cut. Overlapping candidates of one cut are one: prefer closed, then more clicks. A run of near-equal gaps longer than 0.35 s is *slow regular* and can be a piece of a usual click train: never better than low confidence.

**One coda, many cuts.** Candidates of one tape are the same coda if the click count is equal and all gaps agree within 5 ms, or if their times overlap on the tape's cue.

**Rhythm class.** Clicks in header time. R = largest gap at most 1.5 times the smallest. Otherwise split the run at gaps above 1.4 times the smallest gap and write the group sizes, as in 1+1+3 or 4+1.

**Controls.** (1) The finder on every cut played backwards. (2) Real Dominica gap patterns (S01) planted with made-up clicks into cuts with no candidate, at 12, 18 and 24 dB above the running median. (3) The inner gaps of each cut with 8 or more clicks shuffled 200 times: how many closed candidates chance order gives. (4) Forms with the short gaps last (1+1+3 and kin) against their mirror images, forward and backward.

**Pictures.** One per moment (one channel), under random numbers without tape, year or place, mixed with backward cuts, planted cuts and cuts with no candidate. For each: coda (3 or more clicks alike in look and loudness, closer than usual clicks, a group on its own), no, or unsure, and the click count. Labels are saved and hashed before the key or the notes are opened. A second reader who knows nothing of the finder labels a random part.

**Confidence.** High: closed, picture says coda, counts within one. Medium: picture says coda but the finder's run is edge or counts differ by more. Low: unsure, slow regular, or seen by eye only. A finder hit the picture rejects is not counted.

**Notes.** Opened last. A note "says coda" if it holds the word coda or codas not negated; anything else is "silent", never "no".

**What the table can show.** Codas in short cuts somebody chose to keep. Not how often whales made them, and not a trend over decades.
