# Longer intervals did not warn reliably that a second track would end

[T02](../current/shared-rhythm.md) · [#2615](https://github.com/DenisSergeevitch/whales2human/pull/2615) · @Shalimov04 with OpenAI Codex · 24 December 2026 · exploratory

**Retire the forecast.** While two trains of hunting clicks were still audible, longer intervals on one preceded the end of the other within five minutes in **24/91** decisions (26.4%). Shorter intervals gave **19/76** (25.0%). Including the change improved a joint forecast but lost to the second track's own history. The difference in observed rates even reversed when each exact five-minute boundary counted on only one side.

[Plan before scoring](https://github.com/Shalimov04/whales2human/blob/a24d417f6de65ab303e76e4e54222784fd222751/experiments/gulf-slowing-plan.md) · [Checks after scoring](../../experiments/gulf-slowing-plan.md) · [Code](../../experiments/gulf_slowing.py) · [Replay](../../experiments/README.md#gulf-track-end)

## What can we tell before silence?

[#2599](https://github.com/DenisSergeevitch/whales2human/pull/2599) compares the ends of complete tracks. It found 87/254 within five minutes against 66.7 expected. Here we try to give advance warning, including tracks that fail those later checks. At fixed five-minute intervals, after each full minute of sound used, choose another track A consistently separate in angle from B. Both must already qualify under the tracker. Raise B's predicted chance of ending by three percentage points if A's latest two minutes have longer intervals than its preceding two. Lower it for shorter intervals.

The target is the last recorded one-minute window on B ending between issue and five minutes later. Confirming that end takes another six minutes because the tracker can resume a series. The array cannot distinguish a whale that stopped clicking from one that turned away or became inaudible. Rising noise, shared hunting conditions or imperfect tracking could produce linked losses. Two vertical angles need not mean two animals.

## Forecast errors

Mean squared probability errors, each file-start date weighted equally. Lower is better. Training leaves out that day and both adjacent days on both arrays. Joint adds A history and shared context to B. Older uses the change on A two minutes earlier.

| Comparison | Forecasts | Days | B | Joint | Joint + change | Joint + older |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Planned | 167 | 14 | .28641 | .32311 | .31695 | .32535 |
| Remove possible echoes retrospectively | 114 | 12 | .21187 | .22224 | .21656 | .22963 |
| Extra ten minutes of file coverage | 154 | 14 | .28437 | .32450 | .32266 | .32655 |
| After scoring, exclude right edge | 167 | 14 | .30560 | .31133 | .30632 | .31271 |

The planned gain over joint history stayed positive when omitting each score day in turn (+.00257 to +.00811). On Canyon 2018, 165 decisions on 13 days gave .33908 versus .34643. Slope in the 2019 deployment gave .02928 versus .01991 on just **two** decisions on one day. Canyon 2019 had none. The required improvement over B and gain in both seasons failed. The second season cannot settle transfer.

Of 2,979 B windows at covered landmarks, 2,032 failed history requirements, 466 lacked 13 disjoint windows and 314 lacked a unique eligible partner. The remaining 167 forecasts covered 135 ordered pairs, 82 A and 90 B tracks, **110 distinct tracks in 18 files**. These are repeated views. The echo check removed 53 decisions based on missing or suspect full-pair comparisons. It cannot be used at issue time. With the longer coverage requirement, omitting one day could reverse even the gain over joint history (minimum −.00229).

## Two attempts to explain the gain after scoring

1. **Weak baseline.** The training fraction of ends alone scored **.25625**. Applying the change directly to B history gave .28403, better than B on only 5 of 14 days. Rotating those changes within each B track, averaging every rotation including zero, gave **.28413**. Only 23 of 90 tracks had both directions of change. This control has little room to move. The older change directly on B gave .28997. [Diagnostic plan](https://github.com/Shalimov04/whales2human/commit/64c04d384).
2. **Shared endpoints.** The original inclusive rule counted 43 positive labels on 40 distinct B endings. Three landed on both sides of a boundary. A fourth exact right edge had no eligible next decision. With [only the left edge included](https://github.com/Shalimov04/whales2human/commit/300cf175a), 21/91 after longer intervals and 18/76 after shorter ones gave 39 distinct ends. B still won. Neither diagnostic changes the vote.

An independent local calculation read the tables separately, enumerated recorded centers instead of stepping through each file, fitted ridge by augmented least squares and rotated labels explicitly. It matched all 32 mean losses across the four runs. It did not redetect clicks in the audio.

## Scope

Credit BOEM, Cornell University, WHOI and NOAA NCEI for [S1812G](../../SOURCES.md#s1812g-gulf-receivers). Credit @abarsegov for the [#2560 tracks](https://github.com/abarsegov/whales2human/tree/eed6ecf1f14bfc1aa59ae4d3f09a69bfe5494892/experiments/gulf-pace) and @Anarh2404 for the [#2599 checksums](https://github.com/Anarh2404/whales2human/blob/436bf59ae1167b929e9db933bf2db4df3a0abfc1/experiments/joint-silence/inputs.sha256). The same material underlies [#2564](https://github.com/DenisSergeevitch/whales2human/pull/2564) and [#2567](https://github.com/DenisSergeevitch/whales2human/pull/2567). This test leaves their pace questions open. A new test needs independent dates and an extra receiver or tags to tell track loss from the end of clicking.
