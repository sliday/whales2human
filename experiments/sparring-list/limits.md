# Are there enough occasions for the two rules to help?

Use the exact [list comparison](forecast.md) on the tick spans. These are upper bounds using hindsight. No alternative forecast can win this way. Estimate no population effect.

## A. Can another grid help?

The two latest clicks of X fell at x and x′ with x′ later. Its partner Y last clicked at y before x. Write mX and mY for the two median gaps. To switch **away** from X one needs

    0 < mY − mX − (x′−x) − (x−y) < 50 ms.

Merely predicting two close times does not suffice. The difference in recent pace must exceed a whole X gap.

Consider **any** issue time from 1,500 through E−500 ms. Between consecutive distinct pooled marks r and s, the outcome and forecasts stay constant where eligible. Intersect [r,s) with [1,500,E−500], with [s−500,s), and with the times at most 600 ms after both latest marks. Use all other A rules as written. Count the eligible intervals and the ones with a switch. Each has a distinct next target. Separately count intervals with a repeat, with a repeat and mY−mX > x′−x, and where dropping the upper limit of 50 would allow a switch. Exclude projected ties throughout.

Now let the quarter-second grid start at 1,500+f ms for any f in [0,250). An interval may contain several grid positions for the same target. Count all of them as in A. Evaluate at 0, at all eligible interval endpoints modulo 250 ms and at one midpoint between every successive pair of those cuts, ending at 250. Keep inclusive ends as written. These suffice because a grid point can only enter or leave an interval at its endpoint. Give the range of switch counts and maximum gain among phases with five or more switches. Also test whether any common phase meets both targets in both scenes, using the combined set of cuts.

## B. Can a different increase help?

Let n be all scored near and far cases. N of them are near and L of the near cases are long. Only near cases change. The target total saving is .005n. For the earlier probability p and answer y (0 or 1), adding a fixed a in [0,1] capped at 1 saves

    w(2(y−p)−w),   w = min(a,1−p).

First maximize the sum over near cases using the actual p values. Try 0, 1, every cap 1−p and, between consecutive cuts, the mean of y−p among uncapped cases clipped to that interval. With no uncapped case the sum is constant. Otherwise this is the maximum of a concave quadratic between cuts. Break ties by smaller a. Report the best mean saving, dividing by n.

Even with arbitrary baseline probabilities in [0,u], a long case saves at most 2a−a² and a short case costs at least the smaller of a² and 1−u². The first cost is best without capping and the second with capping. The total saving cannot exceed

    L(2a−a²) − (N−L) min(a², 1−u²).

Its maximum over a is the larger of L²/N and L−(N−L)(1−u²), taking zero if N=0. For the original increase .10 and for the best possible increase, report these bounds divided by n when n>0. Use u=.90, .95, .99 and 1. Also use the largest (1+Y)/(2+Y) across near predictions, where Y counts earlier resolved long outcomes in that recipient and scene. This covers the same add-one rule with **any** weights between 0 and 1 on those earlier outcomes, including separate choices of history or recent activity on every prediction. Use u=0 if there are no near cases.

Report if any bound falls strictly short of .005. A bound reaching the target cannot demonstrate a working forecast. These bounds change neither eligibility nor what counts as long. They allow no different increases for individual cases.
