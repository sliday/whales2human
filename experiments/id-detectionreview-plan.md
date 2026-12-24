# Which one of seven automatic picks should a reviewer inspect?

@alitsvin with Codex. Reuse [#2247](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-plan.md)
and known coverage. #2248 traced worksheet links. #2249 used flanking
energy, #2252 ranked surviving peaks with spectral fractions, #1480
checked recurring short delays and #1907 compared echo scenes.
Here test whether similar transient waveforms recur outside the
search and indicate non-target picks. Real clicks can recur and
a non-target can be a real click. No acoustic truth or identification.

## Support and selection

All 391 Remote and 146 S04 windows have at least 3.1 s on one side
of the full search including context. Respectively 251 and 65 have
both matched and unmatched picks. Use the same seven detected times
per window. Review one pick per window by each rule, without changing
the assignment or using the outcomes in selection. No training.
Use native channel one, absolute fourth-order 3–20 kHz Butterworth
SOS forward/backward amplitude for finding peaks. Reproduce #2247
search on the 50 ms outward-rounded grid expanded by 25 ms plus
20 ms filtering context each side. Local maxima by descending height,
earlier ties, require >10 ms separation. Use the signed filtered
signal for shape.

Select the side with more samples outside the full search (earlier
side on tie). Use exactly the first or last 2,100 ms of the file on
that side, leaving at least 1 s gap. Split into two disjoint 1,050 ms
excerpts. Independently filter each, exclude 25 ms on each end
and use the seven strongest peaks with the same suppression. Never
consult out-of-interval annotations. Reuse of edge excerpts across
windows is intentional. Use a demeaned unit-norm signed waveform
[-1,1) ms at each peak. For each search pick find the largest absolute
dot product in each excerpt and use the lesser of the two maxima,
requiring recurrence in both. Empty sets and zero norm give similarity
zero. No alignment search. Review the most recurrent pick versus
the weakest by filtered height. Resolve ties by earlier time.

## Endpoint and failure

Count a reviewed pick as a hit when farther than 2 ms from every
target mark. Report both counts, paired wins and losses and uniform
random expectation (unmatched count / 7 per window), all windows
and mixed windows separately. Report coverage by file and original
date group, with omissions of each. Repeat descriptively on incomplete
issued proposals. Require more hits than both comparisons in each
panel and after every file or date omission leaving >=20 mixed
windows. Flag weaker support, especially S04's two dates. Remote
groups include filename proxies. Repeated analyses, overlapping
searches and shared edge audio limit inference. Any benefit would
concern review triage only.
