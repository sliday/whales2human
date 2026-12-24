# The six full-history rosters survive all tied training marks

All 2,048 historical lag combinations preserve the same six
ordered answers and seven refusals. **Only 23 of the 60 target
marks on accepted pairs match their assigned name**. Two individual
series are complete and no pair has both. All three false issues
when one historical name is hidden survive every combination.

[Plan](id-audioguardpairties-plan.md) · [Pair outcomes](id-audioguardpairties-pairs.csv) · [Jointly attainable totals](id-audioguardpairties-attainable.csv) · [Date bounds](id-audioguardpairties-summary.csv)

| History | Correct sets of 13 | Wrong sets | Matches | Both complete | Wrong after removal of one name, of 20 |
|---|---|---:|---|---|---|
| Full |6|0|23|0|3|
| Excluding cross-label cuts |6|0|23|0|2 or 3|
| Unmixed |5 or 7|0|16 or 35|0 or 1|2|

Full history always rejects all three February 1 substitutions
for absent 5130. It accepts 197/208 on February 2 and five of
seven on February 3. February 7 always produces two roster ties.
Removing cross-label endpoints can suppress one false assignment
after hiding 5561 on February 2. No alternative creates a new
wrong issue.

## Two February 7 decisions move together

Under unmixed history the five February 3 decisions stay fixed.
Both February 7 groups competing for 5560 or 5561 peak at 149.
The two earlier medians can simultaneously equal 150 and 148.
This forces both to abstain. Every other attainable combination
retains both original 5560 / 5727 offers. The two outcomes lose
or retain 19 matches together. Six accepted pairs are impossible
under this screen. These are post-score checks over all reachable
histories. The original seven unambiguous outputs fail the planned
stability criterion for unmixed history.

## Exact support and replay

[Code](id_audioguardpairties.py) · [Inventory](id-audioguardpairties-inventory.csv) · [Component medians](id-audioguardpairties-components.csv) · [Template and range combinations](id-audioguardpairties-states.csv)

Of 115 eligible named clips, 101 precede the last evaluation date.
Thirty-three have alternative marks and 11 change x39. The 2,048
lag combinations collapse to 64 distinct full-gallery histories
across dates. Unmixed retains 47 clips with eight variable lags
and 192 histories from 256 combinations. Direct clip-level enumeration
reproduces the complete histories derived from component medians.
A clip contributes a single lag consistently across later dates.
The alternatives have no assigned probabilities. Independent choices
of tied sets across clips bound sensitivity conditional on fixed
screening, clock, query partitions and target annotations. They
cannot resolve the recording source or validate biological identity.
An independent date with known roster omissions remains necessary.

Use local [markambiguity b5058e110](https://github.com/alitsvin/whales2human/blob/b5058e110ffde82155a208275bdce4dc98db8bb9/experiments/id-markambiguity-sets.csv) (save in `../inputs/`) and the included tables from audioguardrejectpair
c4e481c8b, audioguardpartition b80deac60, audioguardassign 92351bd77,
audioguarddual fc5950989, audioguardduplicate f278ebda7 and
audiopeakcut e169736df. Credit to the Dominica Sperm Whale Project
via Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and Sharma
et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardpairties.py ../inputs
```
