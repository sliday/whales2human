# A change of source can be easier to establish than either name

[T-2648](../../discoveries/click-imprint.md) · [Plan with dated additions](paths-plan.md) · [Paths](paths.py) · [Output](paths.txt) · [Plotted speeds](flow.txt)

The Dominica comparison sometimes recognizes **which list contains a mark**. What would two arrival lists tell us even if we could match the clicks perfectly? We tried to break a particularly strong assignment in [#1338](../../theories/current/click-maker.md). Its rhythm rule says **B then A** for stretches 30 and 31 off Norway. We selected these two after seeing the delay change on this record. This is one exploratory case among 50 stretches, with no held-out encounter or rate estimate.

## What the elapsed times force

Between the last paired mark on 30 and the first on 31, A measures **50.504 s** and B **51.087 s**. The two clocks need no common zero once the pairs are fixed. Finding the pairs did use the [4230 s convention](../../theories/current/pressure-time.md). We assume no clock jump, corresponding direct arrivals and a common constant sound speed of at least 1400 m/s. Errors below refer to recorded seconds per mark and rate error per clock.

| Allowance | Least increase of B minus A delay | Minimum speed bound needed for the same wearer | Minimum for one arbitrary source if tags ≤2 m/s | If tags ≤2.5 m/s |
| --- | ---: | ---: | ---: | ---: |
| 5 ms, 100 ppm | 553 ms | 7.326 m/s | 5.623 m/s | 5.123 m/s |
| 10 ms, 200 ppm | 523 ms | 6.908 m/s | 5.208 m/s | 4.708 m/s |

**Only the wearers can emit.** Put the emitting point within 15 m of its own receiver's position at receipt. A then B could increase the delay by at most 30/1400 s, or 21.5 ms rounded up. The [triangle bound](paths-plan.md#freeze-the-observation-then-change-only-the-producer) rules out the same wearer at 5 m/s, leaving B then A. The separation in that bound joins positions at the two different arrival times. The elapsed time on A exceeds 50 s even at the lower limit, far beyond a 15 m path delay, so the emission order is resolved too. At 15 m/s the argument fails. These are two selected events with many intervening marks. There is no evidence of a reply.

**Allow any single emitter.** For true receipt intervals x and y, emission interval u, receiver speed bound v and source speed bound w, the change in path to A gives c|x−u| ≤ vx+wu, likewise for B. Thus (c−v)y/(c+w) ≤ u ≤ (c+v)x/(c−w) at subsonic speeds. Insert the largest allowed x and smallest y. The required w increases with c and with (y−x)/(x+y) here. The table uses c=1400. At a 5 m/s source cap, 2 m/s receivers would require a change of source even with the larger timing errors. At 2.5 m/s the conclusion depends on timing precision. At 3 m/s the lower bounds fall to 4.62 and 4.21 m/s.

## Try to reproduce the arrivals with someone else

Use all **12 + 61** paired marks plus **92 + 60** intervening depth readings from the two lists. For each setting hold both receiver trajectories and both clocks identical across the two histories. A near point has paths of 5 and 5+D metres. Another point with paths of 30 and 30+D can emit 25/c seconds earlier and produce the same two arrivals. D is the absolute difference in path length. The test is whether the points can move between these positions fast enough while both receivers follow every listed depth.

1. **One passing source versus B then A.** With the illustrative clock and no per-mark adjustments at 1500 m/s, peak speeds for A, B and the passing point were 4.895, 4.675 and 4.850 m/s. At 50 m instead of 30 m the construction failed. Across both sound speeds, three distances and both treatments of mark error, adding the intermediate depths retained all nine passes and all three failures. With adjusted marks the largest individual change was 4.39 ms.
2. **Try to reject the clock.** Of the 27 clocks giving #1338 agreement on all 45 named stretches, 3 admitted these two histories at 1400 m/s and 2 at 1500 m/s, without any mark adjustments and at 30 m. The rest ran out of horizontal travel on one tag. These settings share data and cannot be read as probabilities. The example explains only the two selected stretches.
3. **The observed speed estimates challenge that explanation.** The blue speed curves in Kvadsheim et al. [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), Appendix B pp. 182 and 195, are based on flow noise. Even padding the window by a minute on both sides, the 61 and 59 plotted vertices peak at only **1.72 and 2.31 m/s**. A fast translation over the roughly 51 s gap is hard to reconcile with these plots. Vertices have gaps up to 10.08 s. They do not give hard upper bounds. We would not use the fast reconstruction as an account of what happened.
4. **Let two different points emit at low speed.** At a 2 m/s limit on every path and with no translation, we could still replace either near point by an outside source. At 1500 m/s the illustrative clock failed by 0.000442 m/s on B. But **4 of the 27** fitted clocks passed all checks, also passing at 1400 m/s where 9 passed in total. For example with o=−0.26 s and q=−15 ppm at 1500 m/s, A and B peaked at 1.386 and 1.994 m/s. Each near source stayed within 5.01 m of its own tag during its run. Each outside source stayed over 22 m from both. The four margins are small, 0.00079–0.00580 m/s. We have no assurance against depth error. Different speed scenarios have different paths and need not share a clock.

This last ambiguity needs only **one** extra candidate if just one name is disputed. Neither history fits the observed heading or speed series as constraints. These are moving points, with no body, beam, turn or acceleration limits. No reconstruction predicts other arrivals, missing marks or the rhythm beyond the two runs. Echoes, nonmatching clicks, propagation changes or clock jumps could invalidate even the conditional source change. A second agent used the same #1338 reader and chain finder, then recomputed the bounds, matches to rows, fitted clocks and speeds independently, including a 45-digit decimal geometry check. This checks the arithmetic on the same measurements.

## Replay

Use the [S429C setup](README.md#inputs-and-commands) through the clall.txt download only. Credit Tiago A. Marques and the 3S field and annotation teams. The two tags are outside the supplement's study inclusion list. The deployment started on 29 August 2019, the selected window falls on **30 August UTC**. This is the same [sonar experiment](../sonar-audit/README.md) and deployment as [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [S164F](../../SOURCES.md#s164f-double-deployments) and [#1338](../../theories/current/click-maker.md). Use the field log through #505 for the plot window. The programs verify the click file, the matching code and the separate appendix. No manual labels, external scripts or redistribution of records. Compare the two outputs with [paths.txt](paths.txt) and [flow.txt](flow.txt).

```sh
uv run --no-project --python 3.12 --with numpy==2.2.6 python -I experiments/click-imprint/paths.py "$D/S429C/clall.txt"
curl -fsSL --retry 2 'https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf' -o "$D/appendix.pdf"
uv run --no-project --python 3.12 --with pymupdf==1.26.4 python -I experiments/click-imprint/flow.py "$D/appendix.pdf"
```

A decisive measurement would pair a direct-path bearing or independent localization of each emission with the two calibrated tag tracks. In a listener test, require the arrival at the other animal before scoring its movement. Allow neither tag to be the source.
