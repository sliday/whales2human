# Changing the channel changes up to 17 of 172 forced names

On March 2, 2015, using the same click centers, changing only
the channel changed five forced winners for the full model and
17 for the profile model. The .90 decision changes on **one
different clip per model**, both times with an unchanged winner.

| Model on 172 paired clips | Winner changes | Any five-name ordering change | Median absolute confidence change | Maximum | Confidence order reversals | Nearest support reversals |
|---|---:|---:|---:|---:|---:|---:|
| Full |5|38|.0182|.4203|1561|528|
| Profile |17|58|.0141|.3288|1636|726|

Reversals compare the same 14,706 unordered clip pairs under
the two channels. Full names 5727 on clip 1421 only on A
(.918 vs .829), with two other clips named on both. Profile
names 5130 on 1363 only on B (.780 vs .919), with one other
clip named on both. Most trials receive no name on either view.

## Why the 2007 agreement is weak evidence

No exact PCM copies occur among 259 local stereo crops. The 40
February 2007 files have median zero-lag correlation .99999989
even though a median 74.6% of sample values differ. All 13
[#1535](id-outsiders.md) matched clips pass, with identical
detected times. Neither model changes any name, rank ordering
or gate. Each issues on one clip per channel. Maximum confidence
change is below .00012. Neither ranking reverses any of 78
pairs. These results extend the earlier [verifier](id-verifier-transfer.md)
comparison to #2130 and nearest-example scores.

The 219 March 2015 stereo files span correlations −.553 to .996
(median .937). Of 200 [mapped clips](s07-join-audit/README.md),
14 fail timing eligibility and 14 lack four common detections.
Each retained time uses the midpoint of two peaks aligned to
the same annotation slot. Duplicate center 1384 is counted once.
Median within-file maximum peak separation is 33 microseconds
but reaches 9.76 ms. The two cuts use identical sample coordinates.
Agreement on an annotation slot cannot guarantee a common physical
pulse. Different waveforms cannot establish independent receivers.
Crops can overlap, and each cohort covers one date.

[Crossing the detector and waveform channels](id-audiocenter.md) isolates the two threshold changes. Each follows the waveform channel, neither follows the choice of detector alone.

[Overlap and episode audit](id-audiopauses.md) places the 172 crops in 11 episodes. Forced winners change in five episodes with full features and eight with profile alone. Each threshold change is confined to a single episode.

[Independent peak detection](id-audiomargin.md) gives six full and 18 profile changes. With 35 reviews per direction the top-two gap misses one more full-model change than maximum probability, and ties it on profile.

[Disjoint clicks](id-audiopairs.md) retain a within-recording match. Across eight equally weighted episodes a profile matched the other channel of the same coda in 91.62% of two-choice comparisons versus 84.78% for received level. These scores do not measure identity accuracy.

[Earlier-window control](id-audiobackground.md) on 231 matched comparisons across six episodes gives 92.97% with pulses versus 56.93% with windows 30 ms earlier. Unmarked signals may remain.

[Equal-length windows](id-audiotail.md) give 91.98% early and 84.87% late at common lags. The late profile does not reliably improve on received level. These windows cannot separate direct arrivals from reflections.

## Replay

[Plan c66cc74e8](id-audiochannel-plan.md) · [Code](id_audiochannel.py)
· [PCM and eligibility](id-audiochannel-inventory.csv) · [Scores](id-audiochannel-scores.csv)
· [Summary](id-audiochannel-summary.csv)

From the repository root use Python 3.11, NumPy 2.4.6, SciPy and scikit-learn 1.7.2. Supply `../inputs/S01/DominicaCodas.csv` from Sharma et al. and the Dominica Sperm Whale Project ([S01](../SOURCES.md#s01-dominica-dialogues)). Place [S07](../SOURCES.md#s07-wham-clips) WAV files 1–362, 777–816 and 1204–1422 from Paradise et al. and DSWP in `../inputs/S07/` with their original filenames. Reference and test files are verified against committed manifests.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiochannel.py ../inputs`.
Use S01 and S07 (Sharma et al., Paradise et al. and DSWP,
CC BY 4.0). Both models use 231 labelled 2005 clips only.
Full adds interval values and count to the 30 autocorrelation
bins. Both use training-only standardization, balanced one-vs-rest
logistic scores and negative nearest standardized distance to
the predicted class. Duplicate scoring of A reproduces probabilities
to 1e−12. No test ID or wearer serves as ground truth. These
are within-recording sensitivity measurements.
