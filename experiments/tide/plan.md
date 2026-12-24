# Plan: does the tide carry the whales at the entrance to the Gulf of Maine?

Committed on 2026-12-23 while the files of the model were being downloaded, before any current in them was looked at and before the phase of the pattern below was. Owner @abarsegov, with a Claude Code agent.

**Why it matters here.** Whales heard together drift alike in some places. If the water moves them all, no whale need know of another. We ruled out a tide as the main cause at Blake Escarpment, where tides are weak ([#1977](https://github.com/DenisSergeevitch/whales2human/pull/1977)). The Northeast Channel has some of the strongest tides of this coast.

**What we have seen (exploratory).** The change of bearing of 5,762 whales at the Northeast Channel swings with the period of the main lunar tide, 12.42 hours. It explains 2.5% (2022), 3.9% (2023) and 1.9% (2024 to 2025) of its spread. After random shifts in time it is 0.3 to 0.4%, 95% below 0.6 to 0.9%. We know that the swing is there, not when it turns, nor its shape.

**Question.** Is it the water? A whale that swims as it likes in moving water is carried along. Then its extra speed is that of the current: the same hour, the same shape. Whales could also answer the tide in another way, for example follow prey that comes with it. Then the hour is free.

**Current.** NOAA's Gulf of Maine Operational Forecast System (GoMOFS), nowcast at a station of the model 5 km from the recorder, 231 m deep, every six minutes, 1 January to 31 March 2025. Mean of the current from 100 to 200 m below the surface. A tide keeps its phase for years, so harmonic constants of M2, N2, S2, K1 and O1 from these 90 days give the tide of 2022 to 2025.

**Method.** The recorder's north is unknown, so each of the three deployments has its own unknown turn and its own scale. Everything else is fixed.

1. *Free shape.* Drift of a whale (change of bearing over its error, at most 3, as in all our tests) against cos and sin of the bearing times cos and sin of the M2 phase, plus a constant, cos and sin of the bearing (a steady current) and cos and sin of the phase alone (a recorder that turns with the tide). This gives the ellipse of the whales' extra motion. Free of the recorder's north are the **time** when it runs strongest along its long axis (known up to half a period, 6.21 hours), and its **shape** with the sense of rotation.
2. *Shape of the model.* The same with the M2 current of the model, two numbers for each deployment: turn and scale. The current is then moved in time by 0 to 6.2 hours in steps of 0.1. How much it explains at each step, summed over the three deployments, shows the best time.

**Rules.** The interval comes from 2,000 draws of whole weeks.

- **Main, carried by the water:** held if the best time differs from the model by less than 45 minutes and the 95% interval includes 0. A free hour would pass in 24% of cases.
- **Second, other tides:** with the turn and scale of M2 kept, adding N2, S2, K1 and O1 of the model must explain more, not less. After random shifts in time of these four alone, at most 5% may do as well.
- **Against:** if the 95% interval of the time leaves out the model by more than 45 minutes, the whales are not just carried.
- If the interval is wider than 3 hours, no verdict.

**Read without a vote.** Each deployment alone. The shape and the sense of rotation. How strong the whales' extra motion is, against what the full current would give for whales that swim 1.2 m/s in random directions at distances that fit their drifts. The same fit inside the Gulf. How much of the likeness of two whales heard together goes away when the tide is taken out.

**Prediction.** Carried by the water, both rules held.

**Limits known now.** A model is not a measurement, and the station is 5 km away. Since the recorder's north is unknown, "with the tide" and "against the tide" look the same here.

## Added before any current and any phase was looked at

- **Left and right.** The arrays do not tell clockwise from anticlockwise: the vertical of each is known up to its sign, and the fitted shape may be a mirror image. The three recorders stood the same way on the sea floor, so their fits give the sense of each relative to the others: 2023 and 2024 to 2025 alike, 2022 mirrored. One choice between two stays open, the same for all three deployments. Both are tried and the better one is kept. So the sense of rotation in step 1 is not a test, and the best time is searched over twice as many shapes.
- **Program first.** Before the score, the program is run on shuffled drifts with the model current planted in them, on time and two hours late, as strong as the swing we have seen. That shows whether an interval below 3 hours can be expected.
- **Second rule, exactly.** Turn and scale come from M2 alone at the model's own time. The gain is the fall in the squared error when the other four tides are added with them. For the comparison these four are moved together by a random 0 to 300 days, 2,000 times, each deployment by its own amount.

## Outcome

Plan 7bb136be3, addition 11cb4c3d6, program and planted data a41d9f3d8, all before the score. Scored once on 23 December 2026 ([output](score.txt)).

- **Main, not met by three minutes.** Whales run 0.8 hours before the model (0.1 to 1.4). Needed: less than 45 minutes and an interval that includes 0. The rule against is not met either, since the interval comes within 0.1 hours of the model. So the plan gives neither.
- **Second, held.** The four other tides explain 64 more units of squared error. After random shifts in time they make it worse by 30, and none of 2,000 does as well.
- Each deployment alone: 0.6, 1.1 and 0.4 hours early. [What the plan reads without a vote](reads.txt).
- Added after the score: [the hour of the tide at every depth](depths.txt), a [second model](second-model.txt) and the score against its [middle water](score-necofs.txt) and [water near the floor](score-necofs-bottom.txt), [pairs days apart by phase](phases.txt), [each recorder](inside.txt).
