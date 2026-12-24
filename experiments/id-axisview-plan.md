# Does an opening delay change track a later pulse-profile change?

Exploratory reuse of sw061b, 2 March 2015, S07/S19A plus S06. The
[pooling test](https://github.com/DenisSergeevitch/whales2human/pull/1968)
selected a previous opening regardless of role. Here ask if changes in
stereo lag across consecutive same-role openings track changes between
their endings after controlling level, elapsed time and receiver motion.
[Pitch](spectrum-posture.md) tested spectral categories. Neither
receiver posture nor arrival lag measures beam angle relative to the
receiver. No independent source position, caller identity or listener
outcome. Receiver drift, echoes and changes of caller can mimic this.

Use exactly the main [extraction](https://github.com/alitsvin/whales2human/blob/b59ed440a7b73608a779c15543299d7551a1416e/experiments/id_bearingpool.py)
on the 218 #914 crops. Require complete >=4 clicks. First two and
last two clicks each have no competing mark within 12 ms, local
2–45 kHz fourth-order zero-phase Butterworth filter from 6 ms before
to 12 ms after each annotation, absolute sum peak within ±2 ms,
no absolute raw value >=.999 from −2 to +8 ms around peak, #914 M1
120-sample correlation >=.7 off edge. Mean first-two lag and log peak
(larger channel absolute at peak). Ending profile is the mean of two
centered unit-norm vectors of 30 successive maxima over 12 lags each
from sample 240 to 599 in channel-one autocorrelation of these 10 ms
cuts. Use #914 activity clusters (gap >30 s). Keep W and O roles
separate. Require end before 26800 s (#recipient_turn guard) and finite
S06 head and pitch in radians at floor(10 times onset). Use angle
between forward axes from spherical head and pitch. Pair adjacent
eligible codas ordered by onset then row within REC and role, requiring
20 ms to 10 s between previous end and current start and same cluster.

Offline diagnostic only, no held-out date. For each pair use absolute
lag change in microseconds and squared Euclidean ending-profile distance.
Residualize both with ordinary least squares on cluster-by-role
intercepts, log onset separation, absolute log level difference and
forward-axis angle change. Report pooled residual correlation, partial
angle correlation controlling lag instead, each role alone, omission of
each cluster, reverse channels and widened filter context (8 and 14 ms)
given #2000 and #2026. Rotate lag changes by a common fractional shift
k/100 for k=1..99, rounded down in each cluster-role group ordered by
later onset then line, refit controls and report 95th percentile using
nearest rank. Shared pairs and short series make this descriptive.
Require >=30 pairs and >=3 clusters, r>.2 above rotation reference and
positive under every omission and both sensitivities. No tuning.
