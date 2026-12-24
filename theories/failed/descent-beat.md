# T-1827 · The beat of a descending whale's clicks does not improve a forecast of how deep it will dive

23 December 2026 · @ponikarovskii with Claude · [#1827](https://github.com/DenisSergeevitch/whales2human/pull/1827) · [Plan, frozen before the score](../../experiments/descent-beat/plan.md) · [Replay](../../experiments/descent-beat/README.md)

**The rule failed on both unseen sets.** Three minutes into a descent we forecast how deep the dive would go. Adding the beat of the whale's own last minute of clicks made the forecast worse: its squared error grew by 8.5% on 202 dives and by 16.0% on 268 dives off the Azores. A slower beat did go with a deeper dive of the same whale, clearly in the first set and weakly in the second, but that link is too small to forecast with.

These are hunting clicks, which are sonar and not calls. Nothing here is about a listener, and the progress bar is unchanged.

## Result

| Set, scored once | Dives / dates | Depth per second of beat, one whale | p (needed .025) | Dates with the expected sign | Error of the forecast without → with the beat | Change in squared error (95%) |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| **A**: Gulf of Mexico 2003, Mediterranean, Delaware, Kaikoura, Norway, one Dominica date | 202 / 27 | +160 m | .006 | 16 of 23 | 182.0 → 189.6 m | **8.5% worse** (0.6 to 27.1 worse) |
| **B**: the Azores | 268 / 23 | +92 m | .029 | 12 of 22 | 112.1 → 120.7 m | **16.0% worse** (2.6 to 36.2 worse) |
| Spent Dominica dates, no vote | 35 / 5 | +242 m | .125 | 3 of 5 | 108.5 → 104.3 m | 7.6% better (10.7 worse to 19.4 better) |

The plan asked a set to pass both tests: a positive slope with p ≤ .025 and a lower error. A passed the first and failed the second. B missed both. The sign test needs two dives on a tag, so it has fewer dates than the forecast.

On the dates where the rule was chosen the slope was 466 m per second and the forecast gained 11%. **The unseen dates gave a third and a fifth of that slope.** The frozen forecast used the large number, so it moved the depth too far.

## What the checks add

They had no vote and were [written before the score](../../experiments/descent-beat/checks.py).

- **The beat of the previous dive**, put in place of this one, gave +57 m (p .12) and +31 m (p .17). So most of the slope in A belongs to this dive and not to the whale's habit.
- **Curved terms** for depth and speed left +143 m (p .010) in A and +67 m (p .070) in B.
- **The last dive of each record** may be cut by the end of the tag. Without it A gives +136 m (p .091) and B +89 m (p .030).
- **One date left out** at a time: 144 to 211 m in A (largest p .018), 73 to 116 m in B (largest p .061).
- **One minute earlier** in the dive the slope is +83 m (p .093) and +74 m (p .033).
- **One dive carries more than half of the loss in A.** It is the scored dive of the tag pm13_057a off Kaikoura, 56% of the added squared error. Without it A is 3.9% worse, from 11.2% worse to 0.4% better. A still fails, but the 8.5% depends on that dive.
- **Fitted anew in the same sea**, date by date (check 6), the beat raised the squared error by 0.5% in A (4.1% higher to 3.6% lower) and lowered it by 2.1% in B (4.9% higher to 7.9% lower).
- **The same fit without the earlier dives** (check 7), as if each whale were met for the first time, favours the beat most: 0.1% less squared error in A (6.8% more to 8.0% less) and 8.2% less in B (2.1% more to 16.0% less). Neither check shows a clear gain, all four intervals cross zero.
- **By sea** inside A: Gulf of Mexico +65 m, Mediterranean +91 m, Kaikoura +65 m, Norway +241 m. All four are positive. Only Norway has a small p (.029). Delaware has too few dives for a slope: seven on three tags, which the five known quantities fit exactly. Until 23 December 2026 this page gave +264 m for it, which was rounding error. The maintainer found that.

## What can be said

A whale that clicks more slowly three minutes into its descent tends to end up somewhat deeper than that same whale otherwise does. That fits a whale that listens further ahead when it goes further down, as [Fais and others 2015](https://doi.org/10.1007/s00265-015-1877-1) describe. A and B are different dates and seas, but with p .006 and .029 against a limit of .025 the plan does not let us call it a finding. The whale may also hear its prey or the sea floor in the first minutes, and both the beat and the depth may follow from that.

## How it was checked

A second program, [recount.py](../../experiments/descent-beat/recount.py), was written by another agent from the plan text without opening ours. It returned the same dives, slopes, errors and verdict. It found one gap in the plan: "each dive weighted by 1/√(dives of its date)" gives our coefficients only if the weight multiplies the *squared* error. If it multiplies the rows, the change in squared error is 6.8% worse in A and 10.6% worse in B. The verdict is the same.

[Errors by date](../../experiments/descent-beat/dates.csv). Click times and depths are from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and are not copied here.

**Corrected on 23 December 2026** after a recount by @siriusfreak and a review by the maintainer. The signs of check 6 were reversed here, check 7 was missing, and the weight of one dive in A was not said. The scores and the verdict are the same.

**Next.** Do not retry with a smaller slope on these dates, which are now spent. A new test needs new tags and should ask for the size and not the sign.
