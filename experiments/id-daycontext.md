# The photo roster changed the most frequent prediction on one day

[T-2131](https://github.com/DenisSergeevitch/whales2human/pull/2131) · [Plan d5c118f39 and post-score audit d6aba902b](id-daycontext-plan.md) · [Daily counts and omissions](id-daycontext-results.txt) · [Code](id_daycontext.py)

**Insufficient coverage and no primary improvement.** On the three
eligible dates outside the proposed S07 map, the historically most
frequent IDN for each social unit was already photographed that day.
Restricting to photographed candidates left all 109 predictions
unchanged. Even when all 2010 dates enter, the entire gain comes
from a single date with a single unambiguous target label.

| Held 2010 dates | Dates | Entries | Frequency | Same-day photos | Earlier photos |
|---|---:|---:|---:|---:|---:|
| Outside proposed S07 map |3|109|16.88%|16.88%|16.03%|
| Outside, train frequency by day |3|109|16.45%|16.45%|16.03%|
| Outside, equal target IDs |3|109|25.00%|25.00%|25.00%|
| All eligible |11|737|16.99%|26.08%|11.66%|
| All, train frequency by day |11|737|14.32%|16.69%|11.66%|
| All, equal target IDs |11|737|20.83%|29.92%|16.29%|

## What the apparent gain measures

At day end, supply the true catalogue unit. Count its earlier named
entries through 2009, with no updates in 2010. Choose its most frequent
IDN among all candidates, among candidates photographed that day,
or among candidates photographed on the last training day with a
named record of the unit. Fall back to the full list if none match.
Split ties equally. Score repeated catalogue entries as entries,
then weight units equally per day and days equally. This differs
from [#1423](id-presence.md), which supplied grouped calls, and
[#1982](https://github.com/DenisSergeevitch/whales2human/pull/1982),
which predicted units. No audio features enter.

On March 3, 32 eligible F records all carried the same label. The
historical winner was missing from photographs and the replacement
matched that label. Removing March 3 erases the entire 9.09 percentage
point gain in the expanded panel. The date appears in the proposed
[S07 map](s07-join-audit/README.md). The primary test required at
least five days and a five-point gain over both comparators. It
met neither requirement.

## Coverage limits

Of 4,930 historical entries, 831 trained the rule and 792 were eligible
by label and year in 2010. We excluded zero, blank or nonnumeric labels
and missing units. Sixteen labels were ambiguous strings (two earlier,
14 held, including two on March 3). No numeric ID crossed units.
Of 15 named 2010 dates, seven had no mapped S07 row. This is a screen
for proposed links, not evidence that no other recording exists.
Four of the seven, totaling 55 entries in units V and D, lacked
training candidates. We kept 13 entries of one previously unseen name
as misses on the primary panel, 21 of two names on the expanded panel.
Every primary target had a matching photographed IDN. Three expanded
entries lacked one on March 30. Using DateTime instead of calendar
fields gave the same missing counts. No absence can be inferred.

The photographs and catalogue share fieldwork. [Gero, Whitehead and
Rendell, §2.2](https://doi.org/10.1098/rsos.150372) describe using
photographed animals and pulse intervals to assign calls. This can
select which records have IDN. We cannot establish which photographs
were used for each assignment. As in [#2129](https://github.com/DenisSergeevitch/whales2human/pull/2129),
a photo is no proof of the caller or presence at a specific instant.
Dates share animals and units. No independently localized source or
listener outcome is observed.

## Replay

Credit DSWP field teams, Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. [S07](../SOURCES.md#s07-wham-clips) (map only), both
CC BY 4.0, and Konrad, Frasier, Whitehead and Gero
[S1663B](../SOURCES.md#s1663b-dominica-photographs) (CC0). Use
S01/DominicaCodas.csv and the [photo workbook](https://zenodo.org/records/4937636)
as independentset/photo.xlsx under ../inputs. No images or WAVs
needed. The script checks the hashes of both sources and the mapping
table. Python 3.11 with openpyxl 3.1.5.

~~~sh
python3 -IB experiments/id_daycontext.py ../inputs | cmp - experiments/id-daycontext-results.txt
~~~

A [separate recount](id-daycontext-check.txt) reads both original files
and the locator map to recompute the primary and expanded date means
and identify the only changed date.

~~~sh
python3 -IB experiments/id_daycontext_check.py ../inputs | cmp - experiments/id-daycontext-check.txt
~~~
