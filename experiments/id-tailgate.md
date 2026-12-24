# Can known outsiders teach a classifier when to withhold a name?

**Four of six two-name catalogues passed. The other two assigned names to 16/16 and 15/16 clips from the same unseen animal.** The choice of reference animals can make a rejection rule look dependable. No discovery changes.

## Frozen comparison

[Plan](id-tailgate-plan.md) at cc28a7e31, exploratory after [#1754](https://github.com/DenisSergeevitch/whales2human/pull/1754). We reuse its S01/S07 recordings and catalogue assignments (Sharma et al., Paradise et al. and DSWP, CC BY 4.0). A label can itself reflect acoustic evidence. No independent localization, recipient inference or behavioral prediction. Channel, encounter and caller can covary.

Split the 78 clips from 23 January 2005 by animal. Enroll two names and reserve the other two as examples of outsiders. At clip end, compare to each reference using log(1 + absolute lag difference in samples) plus two centered cosine distances on autocorrelation and cepstrum profiles. Take the unique lowest median across names or abstain on ties. Rank that cost against the calibration clips' best costs. Issue a name if (1 + count at or below query cost) / (1 + calibration size) ≤ .10. This rank measures rarity among those outsiders. It gives no probability of a correct assignment.

The same 153 later 2005 clips recur in each row. Known counts include only the two enrolled labels. Returns count names issued to returning calibration animals. All assignments on returns, 5130 and 2007 are errors. The last column gives errors per channel on 15 February 2007. Both channels cover the same 13 clips (12 PCM components), 11 from 5981 and one each from 5978 and 5987. With just one unseen 2005 animal and one later recording date, clip-level confidence intervals would overstate the evidence.

| Enrolled | Calibration size | Known | Correct | Wrong | Returns | 5130 | 2007 each |
|---|---:|---:|---:|---:|---:|---:|---:|
|5560/5561|37|95|67|20|2/42|16/16|4/13|
|5560/5703|35|90|24|0|0/47|0/16|0/13|
|5560/5727|40|76|37|0|2/61|0/16|0/13|
|5561/5703|38|61|17|0|3/76|0/16|0/13|
|5561/5727|43|47|21|0|4/90|0/16|0/13|
|5703/5727|41|42|42|0|19/95|15/16|12/13|

Every row had to recover ≥25% of known clips, with ≥90% precision conditional on issuing a name for a known clip, and ≤1 error each on 5130 and either later channel. The last row shows why even perfect known performance cannot establish reliable rejection.

[Equal-pair means and all controls](id-tailgate-results.txt). Correct recovery averaged 53.1% versus 43.4% using lag alone, with conditional precision 96.2% versus 96.3%. Mean false assignment was 6.1% on returns, 32.3% on 5130 and 20.5% per later channel. At .05 the last two rates were 11.5% and 16.7%, at .20 they were 32.3% and 21.8%. Removing the first calibration ID in sorted order gave 63.5% and 44.9%, removing the last gave 32.3% and 23.1%. Excluding both sides of exact overlaps retained 126/231 clips including only three from 5130 and gave 27.8% and 19.2%.

## Follow-ups chosen after seeing failures

1. [Member check](id-tailgate-member-plan.md) · [counts by date and animal](id-tailgate-member.txt). Insert the query into the winning group and recompute each member's median distance to the others. Require more than 10% including the query to have at least its cost. Adding this check blocked all 5130 errors. The last pair still issued 7/13 names per later channel and the first achieved only 64/77 known precision.
2. [Four names](id-tailgate-gallery-plan.md) · [counts](id-tailgate-gallery.txt). With all names enrolled, use the other names as negatives for the winner. Masking removes the true animal entirely and reruns the decision, simulating a missing identity. No runner-up retry. The adjusted rule divides .10 by the number of available names. Of 66 masked errors, 65 involved removing 5560 or 5561.

| Rule | Correct / wrong / withheld on 137 known | Masked errors | 5130 | 2007 each |
|---|---|---:|---:|---:|
|Member only|105 / 22 / 10|68/137|0/16|8/13|
|Member and per-name negatives|91 / 13 / 33|68/137|0/16|7/13|
|Adjusted negatives with member check|72 / 11 / 54|66/137|0/16|5/13|

3. [Threshold enumeration](id-tailgate-bound-plan.md) · [counts](id-tailgate-bound.txt). Even choosing a common cutoff on these answers, with either rank definition, recovered at most **24/137 (17.5%)** with two wrong known names, zero masked errors, zero on 5130 and one per later channel. Constraints were ≥90% conditional precision and ≤13 masked errors plus the same unseen limits. This misses the 25% recovery goal. Both 72 correct trials and 66 masked errors already beat every available negative for their respective winner. Rank resolution varies by name and roster. This optimistic bound applies only to these scores and fixed member check. It cannot validate a tuned cutoff.

Next test on independently localized animals across dates and receivers, reserving whole identities for final evaluation.

## Replay

From the repository root with Python 3.11, score the two derived CSVs using the standard library. Compare stdout to the linked text files in order.

~~~sh
python3 -IB experiments/id_tailgate.py
python3 -IB experiments/id_tailgate_member.py
python3 -IB experiments/id_tailgate_gallery.py
python3 -IB experiments/id_tailgate_bound.py
~~~

To regenerate the CSVs and [independently recount](id-tailgate-check.txt) the primary table from profiles, use NumPy 2.3.5 and the [pinned #1754 inputs and raw replay](https://github.com/alitsvin/whales2human/blob/eafa8874853b861a84cb8a390d2d0665f250f78d/experiments/id-pooledlag.md#replay).

~~~sh
git clone --branch id-pooledlag https://github.com/alitsvin/whales2human.git ../research-id-pooledlag
git -C ../research-id-pooledlag checkout eafa8874853b861a84cb8a390d2d0665f250f78d
export OPENBLAS_NUM_THREADS=1
for script in id_tailgate id_tailgate_member id_tailgate_check
do
  python3 -IB experiments/$script.py ../research-id-pooledlag/experiments
done
~~~

The separate standard-library implementation checks scoring on shared features. It cannot verify the catalogue labels or create independent encounters.
