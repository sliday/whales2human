# Which acoustic assignments are even possible under rotation?

@ZabelinK with OpenAI Codex · [Frozen primary test](stereo-bands-plan.md) · retrospective extension

Before this extension, the independent stereo calculation reported 29 certified J737 full-coda pairs and 22 certified openings. The independent timing calculation found 24 needed to clear the unrestricted comparison, versus 22 needed for J548, which had only 18 original events. This leaves the original opening criterion unmet. The original annotation clocks and candidate pairs stay fixed. Preserve those results for both screens and every frequency budget.

## Tightening the ceiling

A rotated cue can land in a target's one-second window even when neither has a usable first click. An assignment rule that insists on this measurement cannot count that hit. Bound the number of hits by sweeping the same shifts with successively smaller lists of possible partners.

1. For the opening comparison require a measured first click and at least three remaining measured clicks on each side. Freeze all masks at the original clocks. No classification changes with hypothetical overlap or a change to the recording.
2. Also require possible separation in the same orientation of the full medians, the remainders and the first clicks. Require that each first click can be strictly closer to its own remainder than to the other remainder. Check joint feasibility of first and remainder within the integer endpoint intervals, with the full median allowed to vary independently. Use doubled lag ticks, enforcing even values for single clicks and odd-sized medians. A gap over 4 µs requires at least 31 doubled ticks. This is a relaxation. Not every allowed combination of delays corresponds to a real filter. Preserve any uncertain case. Compare against a separately implemented enumeration, or a more conservative superset, to guard against wrongful deletions.
3. For each upper distribution use the **same observed lower count** K. Include threshold, tail, expectation and deletion of each REC with frozen rosters. Primary follow-up uses J737, the 3 ms screen and [1/2,2] gains. Show J548 and the alternative screens and budgets as sensitivities. The comparison conditions on a fixed click table and fixed acoustic availability. Changing the sound mixture, moving animal or tag, or recomputing eligibility after each rotation could change the result.

## Further checks after the first replay

Three primary full-coda separations could individually be erased with identical six-band gains on both channels and both rows of each pair. Can one vector among the same 729 choices erase all three? Count maximum simultaneous losses, requiring the original witness quality checks. Also check accepted Hann-window sample overlap on the actual aligned PCM, and whether the judgments change under exact decimal centering or omitting the incomplete coda from the observed pairs. The prior 3 ms and 10 ms masks remain primary and sensitivity respectively.

A positive extension can clarify the measurement burden under conditional rotation. It cannot retroactively pass the original opening criterion or validate a whale's reaction.
