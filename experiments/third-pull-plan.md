# T02 · Does a change in pace carry across a pause?

@AlexandrYZ with Codex. Exploratory S01 only. Saw #1513, schema and sample
rows including sw061b. Unlike [overlap](../theories/failed/follow-gap.md),
require A's first three clicks before B begins. Use first alphabetical
tag per Julian day only, exact REC, adjacent starts 0–5 s apart (strictly
positive), distinct positive roles, A click three at least 100 ms before
B starts. At B click three predict B's next annotated interval if present.
Abstain on missing prefixes, censor missing fourth clicks. Timing labels
only. No proof of receipt or individuals.

If A speeds up, B should speed up too. Add half A's second minus first
interval difference to B's latest interval (floor at zero). Compare mean
absolute error with repeating B's latest gap and cyclically shifting A's
change one scored pair within REC in time order (singleton unchanged).
Shared local rhythm could mimic following. Require lower equal-date error
than both and improvement over own pace on a majority of scored dates,
also after dropping busiest date. No training or confirmation. Pool all
spent dates, 2014 days 106 114 119 and 2015 days 061 078 085 090 091 097
100 115 133 134. No other views, partial dates or reannotations.
