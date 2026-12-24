# T-678 · A ten-point increase missed on both sparring lists

**Retire this forecast rule on these lists.** Increasing the forecast probability of a long gap raised the average error in both scenes. Even with a true rise from .05 to .15 in an illustration below, the rule loses on average in both scenes. Both the behavioral question and the [next-track question](../current/sparring-clock.md#what-the-lists-add) stay open.

@GusevV1987 with a Codex agent · 24 December 2026 · exploratory follow-up to [T-678 by @weals-theater](../current/sparring-clock.md) · [plan](../../experiments/sparring-list/plan.md) · [counts and replay](../../experiments/sparring-list/README.md)

## What changed with the researchers’ times?

[Lara Berkenbaum and colleagues](../../SOURCES.md#s130-mauritius-sparring) studied Ali and Daren off Mauritius on 4 May 2023. We used the same clicks and graph windows as T-678. At the centres of the plotted marks, the increase already missed by raising error about .018 and .006. In scene 8 it gave 28 close cases, none certain under the graph's rounding allowance. The researchers’ lists give 24. This resolves the question about reading the graph on **one encounter**. Omitting that day leaves no test.

At each eligible click on a track, predict whether its next gap will exceed 1½ times the median of its last four. Start with the fraction of that track’s earlier long gaps in the scene, adding one long and one short. Among partner clicks already recorded, find the closest to the track’s **previous** click. Within 40 ms, add .10 to the forecast, up to 1. At 80 ms or more leave it alone. Score those two groups after the [history and recency checks](../../experiments/sparring-list/forecast.md). Use each track in turn. Lower squared error is better.

| Scene | Long after close | Long after far | Own history | With partner | Shifts beaten |
|---|---:|---:|---:|---:|---:|
| 3 | 5/101 | 0/13 | .050969 | .070252 | 16/99 |
| 8 | 2/24 | 0/25 | .047245 | .049999 | 98/99 |

Each scene had to **cut error by .005** and beat at least 95 shifts of the partner's timing. In scene 8 Daren’s score improved slightly but Ali’s got worse. Removing one mark can turn that small pooled loss into a gain, still below .005.

For context, among **all other resolved histories**, including the middle distances and those without a recent partner click, 4/78 and 0/92 gaps were long. In scene 3 the two tracks differ. Ali had 0/50 after close pairs against 3/39 otherwise. Daren had 5/51 against 1/39. These histories overlap.

**Why beating 98 shifts can mislead.** Sticking with own history would have beaten at least those same 98 shifted forecasts. Only 62 shifts lose if we restrict them to histories originally close or far. This favors the shifts by dropping 67 short gaps where the real timing made no adjustment and a shift could only lose or tie. Counting [missing marks by a deadline](../../experiments/sparring-list/last.md) leaves both actual errors unchanged but cuts shifts beaten to 6 and 87.

## What failed?

Even choosing one common increase after seeing the gaps saves at most zero and .000235. The numbers of close cases, far cases and long gaps after close pairs set [ceilings](../../experiments/sparring-list/limits.md) of .002171 and .003401 even if each starting probability can be chosen freely up to .95. These limits keep the same labels and apply the same increase before capping.

In scene 3 the close rate of 5/101 is slightly below 4/78 on all other histories. Starting at a lower probability could not by itself save the ten-point rule there. Missing the target says little about a reaction. The reference starts at ½ and learns from earlier close cases too. In [an illustration with a true rise from .05 to .15](../../experiments/sparring-list/README.md#what-ten-points-would-mean), adding .10 still increases expected error in both scenes.

These are arrivals at one recorder. Tracking used rhythm as well as array and video evidence. A missed or misassigned click where two trains overlap can create a long gap. Only 27 of 101 and 7 of 24 close cases had all required marks linked to the optical table using [@Shalimov04's check](https://github.com/DenisSergeevitch/whales2human/pull/2545). None establishes what the other whale heard. A new test needs other encounters, assignments independent of rhythm and a comparison that separates earlier close cases from the rest.
