# NEW · Does a listener answer with the long and short gaps exchanged?

Owner: @siriusfreak. Status: **plan frozen before any complement score was computed**.

## Strange but precise premise

A replying whale might use a contrast code rather than imitation: where the previous coda used its longest gap, the answer uses its shortest; where it used its shortest, the answer uses its longest. The multiset and total duration of the caller's gaps are preserved, but their rank order is inverted. Call this the **complement rhythm**.

This is not T02's filling of one train's pauses by another train, not T-1775's reversal of the time order, and not matching click counts or coda types. The strongest alternatives are B's own previous rhythm, an unchanged copy of A, a time-reversed A, and equally transformed decoys from the same recording and role.

## Prior exposure

The selection and metric deliberately reuse T-1775's public plan and 201 scored S01 exchanges. Those outcomes are already known: B's own history was strongest, forward A second, and reversed A worst. No complement error has been computed. S01, S19A and their repeated use in many timing studies have been inspected. Any result here is **exploratory reanalysis**, not biological replication. No thresholds will be tuned after scoring.

## Frozen transformation

For a native coda with gaps $g_1,\ldots,g_n$, sort pairs `(gap, original index)` ascending. Replace the value at rank $k$ by the value at rank $n+1-k$ from the same sorted list. Stable original indices resolve ties. The resulting sequence has exactly the same sorted gaps and total duration as A.

Resample both the original and complemented cumulative click-time curves at one, two and three quarters of their respective durations, using linear interpolation. A four-click representation is $p=(p_1,p_2,p_3)$, with $p_0=0$ and $p_4=1$. This is the same shape representation as T-1775. Mean squared shape error is the mean of three squared coordinate differences.

## Prediction time, eligibility and unit

The prediction is issued at A's last annotated click, using only A and earlier codas. S01 supplies role 2 as A and the next role 1 as B, matching T-1775. Roles are recording-local annotations, not independently verified identities.

1. Use the same seven S01 dates and input SHA-256 as T-1775.
2. A and B each have 4–12 clicks, span 0.1–8 s and all native gaps 0.004–2 s.
3. B starts strictly after A ends, with delay 0.25–5 s. No other annotated coda starts in `[A.end, B.start)`.
4. Each B can be scored once. B has a previous valid role-1 coda ending before A starts and at most 30 s earlier.
5. At least two decoys from A's recording and role end before A starts, differ by at most one click, and have span within a factor of two of A. Use the ten most recent.
6. The RMS distance between A's forward and complement shapes must be at least 0.02. Otherwise the exchange cannot distinguish the hypotheses and abstains.
7. Split by recording date. Average exchanges within date, then dates equally. One exchange is the scored unit; dates are the uncertainty unit.

Run `--gate` first to report eligibility without calculating B's errors. Then run the full scorer once. Include the coverage table and every exclusion count.

## Score and frozen decision

For each exchange calculate:

- $E_C$: B versus complement(A);
- $E_F$: B versus forward(A);
- $E_R$: B versus reverse(A);
- $E_H$: B versus B's previous rhythm;
- $E_D$: mean B versus complement(decoy) over the same frozen decoy set.

The primary contrast is the equal-date mean of $E_F-E_C$, $E_H-E_C$ and $E_D-E_C$. Call it `combined`.

A candidate confirmation requires **all**:

1. `combined >= 0.003`;
2. each of the three component gains is positive;
3. $E_C<E_R$;
4. every leave-one-S01-date-out `combined > 0.003`;
5. a two-sided exact sign-flip test over the seven date-level combined values has $p\le0.05$.

If the primary contrast is non-positive, or complement loses to forward and history, retire this prediction. Otherwise any unmet robustness condition is inconclusive. Report per-date scores, all leave-one-out results and influential exchanges. No change of gap threshold, transform, dates or decoy count is allowed after outcomes appear.

## Transfer limit

Apply exactly the frozen rule to S19A's independent 2016-04-12 recording as a separate panel, without fitting anything on it. Require at least 20 exchanges on at least two dates for even a provisional transfer statement; otherwise label it underpowered. S19A annotations do not constitute new biological encounters relative to S01.

## Verification and interpretation

Use only Python's standard library and local raw CSVs outside Git. Publish row locators, input SHA-256s, eligibility counts, per-date results and a synthetic self-test where a planted complement wins. A second implementation must independently rebuild eligibility, transformations and scores.

Even a positive pattern could reflect shared production constraints, annotation boundaries or caller/listener persistence. It would not establish hearing, intention or a communication code. A negative result rejects this precise rank-inversion rule, not every possible rhythmic contrast.
