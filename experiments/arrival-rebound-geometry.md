# Geometry implementation before scoring

Use one-second relative recorder tracks. For each unique fourth
history match, fit all four last-arrival times independently of any
other train. Use a straight-path model at assumed 1450 m/s with
sources 20, 100 or 250 m below reference, horizontal components
within ±4 km. Minimize squared delay residuals from the array
centroid and eight starts around it. Report the best fit and retain
hypotheses within 5 ms on each delay. These are possible locations,
not confidence limits. Test the same fit with the fourth delay
shifted 50 ms earlier. For pairs require all retained solutions
between sources >100 m apart as an extra diagnostic. Neither this
grid nor the thresholds certify direct paths or true depth.

The fourth channel is held out of BCD history construction. For
the auxiliary verification count every regular B history away from
the last 2.5 s with an unambiguous future return and a fourth
history match. Compare unique peaks around the propagated fourth
arrival and the −50 ms decoy on exactly those opportunities. Also
shift the fourth-channel history search by rotating that channel
by 30 s to test whether the matches themselves could be accidental.
All fourth-sensor and geometry checks are retrospective.
