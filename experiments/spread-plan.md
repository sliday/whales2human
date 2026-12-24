# Does a change in spacing propagate between two acoustic tracks?

@SergeyRolich with Codex, T02, 2026-12-21. Exploratory. I saw
[#608](https://github.com/DenisSergeevitch/whales2human/pull/608)
and [#87](../theories/current/close-lead.md) on other windows.
These use absolute or changing leads. Here A's **within-train change**
should transfer even if its ordinary pace differs from B's. No new
scores seen. S09 [WhaleSonic](../SOURCES.md#s09-whalesonic), four
files in spread_fetch.py, seconds [1800,1920), all development,
separate dates, no fitting. No new paired tag audio located with
independent localizations and direct arrivals. Test observable timing
only. A shared activity change or a reflected train could mimic copying.

Run python3 -I experiments/spread_fetch.py DIR then
python3 -I experiments/spread.py DIR. Keep #87's detector, delay
histories and distinctness, bounds from #608 (maximum separation
plus 25 m at 1400 m/s). At 300 ms after B's fourth peak on Rec-B,
take the latest distinct three-pulse A ending 10–1300 ms before that
peak. Require all three channels' **latest** A peaks before B's
respective peaks. Predict B's first unique return by 1800 ms on
the same delays. Keep #87's edge, early, ambiguous, missing and
double exclusions. Never infer silence.

Compare B's median of three gaps plus half its latest deviation
from that median with the same plus one quarter of A's last gap
minus one quarter of A's previous gap. Compare opposite sign and
all nonzero circular shifts of A updates within date. Print histories,
misses and errors. Require at least five scored forecasts on each
of two dates for a verdict. Equal-date mean absolute error must
fall by 1 ms, beat reversal and average shift and improve leaving
any date out. Otherwise retire if adequately sampled. Report date
range and sensitivity to disjoint histories. Check B already moving
in A's direction. Challenge both histories and return at Rec-A with
#87's 4 ms tolerance and a 30 s circular receiver shift. Without
four-channel support or independent source and arrival verification
no recipient inference. Recount scores independently from sample indices.
