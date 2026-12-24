# Does a closing gap between trains predict a rebound?

@SergeyRolich with Codex · [T02](../theories/current/shared-rhythm.md)
after [#87](../theories/current/close-lead.md) and
[#29](../theories/current/array-pace.md). I saw earlier results, the
overview and the detection code, no scores or waveforms for this test.
Use [WhaleSonic S09](../SOURCES.md#s09-whalesonic) seconds [600,720)
of the four files in [arrival_fetch.py](arrival_fetch.py). Selected
for sperm whale reports and four buoys. New excerpts for this analysis,
not guaranteed unused by F01 or other contributors. One group per date.
No fitting. Treat as exploratory. No field contact.

If B catches up to another train it might stretch its next gap to
restore separation. A steady personal rhythm and ordinary recovery
from a short B gap are rivals. Track paths independently of that cue
by #87's 100 kHz detector and three-buoy delay histories on B,C,D,
with travel bounds from maximal buoy distances plus 25 m at 1400 m/s.
Track labels A and B are unrelated to recorder letters. Keep #87's
four-pulse B history and three-pulse A history, uniqueness and
distinctness tests. At B plus 300 ms choose the latest distinct A
ending 10–500 ms earlier on Rec-B. Exclude last 2.5 seconds. Compare
B minus A at the last and penultimate pulses. If both leads are
10–500 ms and the lead shrank ≥20 ms, add 10 ms to B's last three
gap median. Rival adds 10 ms when B's last gap is ≥20 ms shorter
than the one before. Compare also always adding 10 ms.

Follow first B-path return through 1.8 s using #87 first(). Abstain on
missing or ambiguous return or return by decision. Retain long misses.
Report every decision. Score absolute error in ms on the same trials.
Require ≥5 changed trials per date on ≥2 dates else inconclusive.
Average within date then equally over supported dates. Retire for
nonpositive saving or losses on half or more supported dates.
Candidate only with ≥1 ms average saving over all three rivals and
positive saving after any one date omission and in the strict check.

Strict retrospective check: require unique fourth-buoy A and B
history matches within 4 ms (#87 fourth), a unique B return at
its projected delay within 4 ms, and positive final lead across
all four receivers. Compare to moving the fourth receiver's expected
return 50 ms earlier. Also report this witness check over all regular
B histories, even without A, to separate detection failure from
absence of simultaneous paths. Estimate feasible source regions from
the relative receiver geometry, without using the inter-train gap.
Treat ambiguous paths and echoes explicitly. No hearing inference.
Run python3 -I experiments/arrival_rebound.py DATA. Check the key
counts independently and report date sensitivity and individual misses.
