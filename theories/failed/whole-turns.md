# Two marked voices change opening pace together across rounds

T02 · [#2093](https://github.com/DenisSergeevitch/whales2human/pull/2093) · @ERuban with My Hermes · 2026-12-23 · **Retire this rule.**

We expected more same-direction changes than the two roles’ own recent-pace and waiting-time classes suggest. We took the two busiest local roles in each excerpt and matched starts in time order without reusing a start. This is an offline test of agreement between marked openings, not a forecast of who will reply. The [plan](../../experiments/whole-turns/plan.md) used previously studied Dominica dates ([S01](../../SOURCES.md#s01-dominica-dialogues) and the overlapping [S19A](../../SOURCES.md#s19a-retagged-deployment)).

At 1.5 s all 86 later S01 transitions and all 87 later S19A transitions were forced. Agreement between matching methods here does not test how they resolve ambiguous partners. In S01 both openings sped up together once. In the other 85 at least one change missed the 1.10 ratio. The group mean was +0.002299 against a required +0.05; leaving out the May 2016 group gave −0.001727. The scorer checks S01 for the early positive control; reading the plan as requiring early S19A instead or as well makes no difference: both early canonical means were positive (+0.089277 and +0.100357). The later S19A mean was negative. [Scores and omissions](../../experiments/whole-turns/scores.txt).

## Why the sign moved

After scoring, we found the same 73 openings under two sectionings. Neither gap between the three sections could be crossed by a match. Still, cutting the long excerpt changed which roles were selected, admitting four calls where one role slowed while the other sped up.

[Two checks give negative scores for different reasons](../../experiments/whole-turns/README.md#what-sets-the-sign). Omitting the May group leaves only neutral steps in the original later S01 panel, so the negative score comes from the reference alone. Splitting the excerpt instead keeps the May group and gives the opposing step more weight than the joint acceleration. The observed mean itself turns negative. Neither comparison changes the failed verdict or shows that one whale heard another. The direct-path timing claim in [W03](../../discoveries/paired-starts.md) is a different question.

As a final, retrospective control we crossed role selection with the reference pools. Each row uses one source throughout. The columns change only the indicated stage by swapping section boundaries in the April 10 excerpt. The pools-only check was added at review, not used to choose a rule.

| Later view | Native | Change selection only | Change pools only | Both |
| --- | ---: | ---: | ---: | ---: |
| S01 | +0.002299 | −0.005133 | +0.002406 | −0.003286 |
| S19A | −0.004456 | +0.001236 | −0.006302 | +0.001130 |

[Full result, inputs and replay](../../experiments/whole-turns/README.md). After the replay, from the same directory with the same external `$D`, reproduce these four columns:

```bash
python -I -c '
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
import challenge as c
import turns as t
s, r = t.load(Path(sys.argv[1]))
a, b, _ = c.exchange(s, r)
for native, changed in [(s, a), (r, b)]:
    p, q = [t.panel(x, t.LATE)[0] for x in (native, changed)]
    print(*(t.fmt(c.value(x)[2]) for x in (p, c.freeze(q, native), c.freeze(p, changed), q)))
' "$D"
```

Choose tracks independently of section breaks and test again on new continuous recordings with localized callers and prior movement. Re-cutting these same dates is not replication.
