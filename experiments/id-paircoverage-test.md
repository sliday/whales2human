# The only repeat panel fails the shape comparison

[Inventory](id-paircoverage.md) · [Second plan 64adc6e02](id-paircoverage-test-plan.md) · [Code](id_paircoverage_test.py) · [Days and assigned names](id-paircoverage-test-days.csv) · [Balanced scores and omissions](id-paircoverage-test-balanced.csv)

With the four J 1+1+3 templates frozen through 2010, **shape gives
32.73% balanced accuracy versus 50% for duration**. Both beat the
nominal four-name chance level in the full panel, but duration gets
every hit from 5987. With each late day removed shape ranges from
24.23% to 41.23% and duration remains at 50%. The planned shape
lead fails. Weight days equally within each name and names equally.

| Repeat ID | Date | Shape | Duration |
|---|---|---:|---:|
| 5981 | 2015-04-10 | 4/25 | 0/25 |
| 5981 | 2016-05-13 | 7/14 | 0/14 |
| 5987 | 2014-04-24 | 6/19 | 19/19 |
| 5987 | 2016-05-12 | 3/9 | 9/9 |

The additional 5979 calls on 2015-04-10 score 0/37 by both methods.
This is the only multi-name day. On the primary 67 calls the #2333
shape gate keeps two wrong names, duration withholds all. Both gates
give zero hits. The 19 calls from 2014 overlap [#1275](../theories/current/caller-by-type.md),
which used a different roster and log features.

## Absent names

No late J name is naturally absent. Removing each repeat name from
its own gallery yields 25/67 wrong gated shape offers (7 for 5981,
18 for 5987) and 6/67 by duration. For hidden 5979 the corresponding
counts are 0/37 and 1/37. These artificial deletions alter separation.

Of 583 naturally absent 1+1+3 queries elsewhere, 80 have empty
rosters and 279 only one candidate. Among the 224 with competition,
F has zero gated errors on nine calls. U has 11/215 for shape and
24/215 for duration, all on the same recorded ID. None can estimate
an unseen J error rate. The two primary IDs never share a test day,
so recording conditions and identity remain confounded. This is a
catalogue comparison on reused [S01](../SOURCES.md#s01-dominica-dialogues)
data from Gero and colleagues.

Run `python3 -IB experiments/id_paircoverage_test.py ../inputs`.
