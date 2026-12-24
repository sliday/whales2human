# Does the "regularity" unit of the whale sound generator encode rhythm, or only speed?
Written 2026-12-23 before any number was computed. Source: Beguš, Leban & Gero 2026, R. Soc. Open Sci. 13:250829; data and code: github.com/andleb/Approaching-an-unknown-communication-system, commit 1560b630 (BSD-3; archive CC BY 4.0).
Seen before this plan: the paper, the code of ICI.ipynb without its outputs, dataGenClick.py, clickDetector.py. No data file was opened.

Known from the code: `getStdICI` takes np.std over all codas with k clicks at once (no axis). The paper defines regularity as the standard deviation of gaps within a coda.

Data: click positions of 2,500 generated sounds at 22 settings t in (-1, 12.5] for each of 5 units, same noise input for each setting.
Measures, for each unit and click number k = 3 to 10 (k = 2 has one gap, so no regularity):
 A. the notebook's pooled deviation, to reproduce its result; B. mean over codas of the deviation within the coda (n-1); C. mean over codas of B divided by the coda's mean gap (relative irregularity, no unit of speed).
Effect: slope of the measure on t, weighted by the number of codas, over settings with at least 30 codas; k counts if at least 5 settings qualify. Range: 1,000 redraws of the 2,500 noise inputs.
Decision for unit 1 ("encodes regularity"):
 - holds as defined if B falls (range below 0) in at least three quarters of the counted k;
 - holds beyond speed if C also falls in at least three quarters of them;
 - "only speed" if B does and C does not; "not shown" if B does not.
Also reported: the same for units 0, 2, 3, 4.
Limit fixed now: k is itself changed by the setting, so groups with equal k are not the same noise inputs at each setting. No whale behaviour can be concluded from generated sound.
