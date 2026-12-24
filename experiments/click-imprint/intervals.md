# Which list carried an annotated train?

[T-2648](../../discoveries/click-imprint.md) · [Rules](intervals-plan.md) · [Program](intervals.py) · [Output](intervals.txt)

**A second annotation picks the same side as the rhythm rule on every comparable train in one encounter.** In the [two stretches with different possible producers](paths.md), it marks B then A. We can check this agreement without choosing among the 27 fitted clocks of [#1338](../../theories/current/click-maker.md). We still cannot tell if both methods picked the actual emitter.

## Two lists, another record of the same day

The [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists for sw19_241a/b contain 2,050 pairs of marks in 50 stretches with matching gaps. The edge rule names a side on 45. It looks for the list where the rhythm continues just outside the shared stretch. A simpler rule chooses the side with more seconds containing marks in the adjacent half minutes. They disagree ten times.

A working file in the [Burslem, Miller and Isojunno supplement](../../SOURCES.md#s2648r-norwegian-sound-intervals) has intervals marked RC for regular clicks on **both** tags. We compare each tag's mark with the intervals on its own clock. We use the 4230 s offset from depth records to find the original stretches, then no fitted drift or caller names to align the intervals. A reference side requires one tag inside an RC interval and the other outside. No annotation on one side does not establish silence.

| Reference time on each list | Comparable among 45 | Agree with edge | Agree with occupied seconds | Disputes decided | Blocks with a decided dispute |
| --- | ---: | ---: | ---: | ---: | ---: |
| First mark, primary | 44 | 44 | 35 | 9 | 6 |
| First with 3 s clear on each side | 28 | 28 | 25 | 3 | 2 |
| Last | 45 | 45 | 35 | 10 | 7 |
| From first to last throughout | 32 | 32 | 26 | 6 | 4 |

At the first mark of all 50 stretches, A alone was covered on 30, B alone on 18, neither on stretches 4 and 5, and both on zero stretches. The edge rule abstained on 4, 6, 9, 27 and 34. At stretch 5 the rule chose B, nearby activity chose A and the interval check was unresolved until the last-mark comparison, which gave B. Of the **nine** resolved disagreements at the first mark, **eight** have reference A. Always choosing A gives 8/9 there and 27/44 overall. At 3 s clearance the three disputes (22, 45, 47) all favour A. At 10 s none is left.

Move the first marks on both lists by −120, −30, +30 and +120 s. Net wins on disputes (edge matches minus activity matches) were −1, +1, +2 and +4 versus **+9** at the original times. Dropping one disputed block leaves +6 to +9 under either grouping in the plan. Blocks share animals and recording conditions. Drop this deployment and no comparison remains.

## What could produce the agreement?

- Prefer the smaller of the two tags' **longest** outside gaps. That gives 38/44. The shortest gap gives 24/44, the product 32/44 and a three-second count 31/43 with one tie. Replacing local pace by the median from the other 49 stretches still gives **21/22** at the cost of 22 abstentions. Its only miss, 43, lacks 3 s clearance. Our stronger requirement for showing that the local tempo is necessary **failed**.
- A single interval still covers an entire stretch with 3 s to spare on both ends while the opposite side remains uncovered on 16 named stretches across 13 blocks. All agree. At 10 s only two remain. Restricting RC to the original code `soc` gives the same first-mark result.
- The two listings may share decisions. Of the interval boundaries with room for both controls, **2,837/2,886** on A and **2,098/2,394** on B lie within 0.1 s of a listed click. Moving the boundaries 10 s earlier gives 1,337 and 891, later 993 and 699. Counting every boundary within the span adds one matching A start. The same acoustic signal could give this agreement even if different people reviewed it. The table contains no per-click bearing or independent localization.

This is a check of **which list carries the regular-click annotation**. It does not validate the [sensor comparison in Dominica](mixed.md), identify a listener or place a response after a verified arrival. A decisive check would blind an analyst to the lists and test both proposed sides and an outside source using independent bearings.

A [separate clock check](pings.md) uses the ship transmissions in this same working file. Its result changes sharply with the way we select arrivals.

## Replay

Without access to OSF use [the two extracts and clall.txt](review.md) to rebuild all first-mark sides and ship-signal medians.

Use [the input setup](README.md#inputs-and-commands) through the clall.txt download. Save the following file outside the checkout. Only selected primitive vectors are read from the pinned compressed XDR stream. No R objects are loaded and no archive code runs. The program checks both input hashes and the [matching code](../click-maker/click_maker.py).

```sh
curl -fLsS --retry 3 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$D/experiment_clean.RData"
uv run --no-project --python 3.12 --with numpy==2.2.6 python -I experiments/click-imprint/intervals.py "$D/S429C/clall.txt" "$D/experiment_clean.RData"
```

We used HTTP byte ranges when the full download stopped early. Check for 320502077 bytes and the [ledger checksum](../../SOURCES.md#s2648r-norwegian-sound-intervals). Of 2,642 and 2,113 event rows, 1,522 and 1,200 have label RC. Excluding 57 and 3 durations that were not positive leaves 1,465 and 1,197 intervals. A separate implementation read the vectors, reconstructed the 2,050 pairs and checked the interval counts. A further implementation checked the rival rules and boundary distances. These are arithmetic checks. In the output strings, `a` and `b` are single sides, `-` neither or no vote, `=` both and `?` incomplete clearance.
