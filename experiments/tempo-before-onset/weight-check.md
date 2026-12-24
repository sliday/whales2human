# Could the quarter step simply be too large?

2026-12-23 · **Post hoc**, after the 1,181 main scores (mean errors
0.13434505 repeat, 0.18196527 fresh) and all planned sensitivities.
The primary verdict is fixed. Even the P-before-O subset, where fresh
beat the midpoint by 0.01088201, lost to repeating P. This is an
in-sample bound on the *same* comparison, with no new forecast or
choice of a weight to take forward.

On the unchanged primary rows let y be B's log opening gap, p its
previous one and d the fresh A log gap minus p. The absolute error
|p + w d − y| is convex. Its right derivative at zero is d if p > y,
−d if p < y and |d| if equal. Average derivatives with the same
within-date then across-date weights as the error. A nonnegative slope
rules out improvement for **any** common positive weight on these
observations. A negative slope would mean some sufficiently small move
helps here. In that case bound the possible gain by evaluating every
kink (y−p)/d in (0,1), d nonzero, plus endpoints 0 and 1. Count ties
in log space, report the slope by date and omit each date once. Verify
the slope by finite differences at half the smallest strictly positive
kink, capped at 0.001 (use 0.001 if none). Report the same diagnostic
on the prespecified P-before-O subset, including its loss contrast with
and without the largest positive date gain against the midpoint.
Do not use either subset or the bound as an independent test.

## Order control for the bound, added after the fresh-cue check

The slope is negative and even the best hindsight improvement for the
fresh cue is 0.00033850. To distinguish this small gain from simply
shrinking toward a nearby opening, compute the same in-sample maximum
gain from P for the older and order-hidden cues, on exactly the same
main and P-before-O rows. Independently verify all three minima using
the weighted median of (y−p)/d with weight |d| divided by that day's
row count, clamped to [0,1]. Zero directions contribute constant loss.
No reclassification of the primary result or claim of generalization.

## Distance control, added after comparing the three bounds

In hindsight the fresh opening allows a slightly larger improvement
than the older one in both sets. The fresh cue might simply disturb
persistence less. As a final diagnostic suggested by Astra, compare
directions at exactly equal step size on the same rows. Move a quarter
of the smaller absolute log displacement from P toward N or toward O.
Include rows where the two moves coincide, counting how many distinguish
them. Report older minus fresh absolute error as before with equal dates,
its omission range and the same check on P-before-O. This isolates
direction only and cannot rescue the failed rule. Stop here on S01.
