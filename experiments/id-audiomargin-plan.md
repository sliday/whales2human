# Does one view's top-two probability gap predict a changed winner?

Exploratory for @alitsvin after audiocenter 46bd0c7b6. That cross
used common detected slots, unavailable from one channel. [#1446](id-margin.md)
compared lag-peak margins with label precision. Here evaluate model
probability differences against disagreement without test identity.

Keep the prior full and profile models on all 231 labelled 2005
clips. Use the same 200 mapped 2015 and 13 linked 2007 files.
Compute each view with its own #1399 centers only, at least four
distinct matches, live nonconstant waveform, valid 4–10 click
timing, same S01 annotation. Apply the 30 dB live rule only for
paired eligibility. The other channel never chooses input slots.
Score both directions on the same eligible clips. Show separately
the original 172 supported 2015 clips using independent inputs.
Do not pool dates. An event is a change of forced winner.

Flag low top-two probability gap versus low maximum. AUC credits
lower scores on changed clips, half ties. At one fixed quota of
ceil(20% of eligible clips) per date flag lowest scores, share
boundary ties and count captured changes and false flags. Use
S19A's existing sw061b 30-second clusters for 2015. Repeat after
each cluster omission recomputing quota, and average AUC within
informative clusters equally. Report empty contrasts. Require
positive AUC and quota gains in both directions and models
including every supported omission before preferring gap. No
threshold tuning, accuracy or real-time claims.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiomargin.py ../inputs`.
