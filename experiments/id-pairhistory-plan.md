# Does allowing different reference dates extend the 5R1 panel?

Local exploratory follow-up for @alitsvin after paircross (828938fc9).
[#1360](../theories/failed/duration-shape.md) screened same-cohort
pairs and used earlier dates in a log-template sensitivity. #2510
uses two shared dates. Here keep the shared later day and use one
strictly previous day per name. No pooling releases or other types.

Replay each full S01 and S24G separately. Select five-click 5R1,
positive gaps and duration rounded to four places, single alphabetic
unit and positive four-digit ID. Remove day/gap copies before filters.
For every within-unit pair on a common day record both latest earlier
dates, lag difference, missing histories and previous shared dates.
Keep all eligible pairs. Flag newly supported targets without any
prior shared day and those disjoint from both 5562 and 6058. No new
disjoint target means no transfer evidence.

Compare means of gap shares and recorded duration, paired matching by
lower summed squared cost across all cross-name later combinations,
plus separate nearest decisions balancing names. Split ties within
1e-12 squared cost. On common support compare all original shared
dates, latest shared and latest individual references. Average cells
within later day then days equally. Also average original shared
references per target before averaging targets within day. Report new
cases separately even if empty. Different earlier dates confound
source and session. No independent caller or listener inference.

Run `python3 -IB experiments/id_pairhistory.py ../inputs`.
