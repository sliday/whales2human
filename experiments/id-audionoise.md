# The ten 5703 agreements cannot distinguish timing from annotation on those dates

All ten survive an annotation compatibility check. Their January
references for 5-NOISE comprise one 5703 and ten 5561 clips.
A frequency rule therefore keeps zero of the ten. Within each
later date and category **every permutation retains all ten**.
January 26 contributes one 5-NOISE clip and February 18 nine,
all labelled 5703. Neither date contrasts labels in that category.

Even changing the January example can preserve the ten hits.
Among eleven possible assignments of one 5-NOISE reference to
5703 and ten to 5561, seven keep all ten with the original
count-only vote. Four keep all ten with only category-matched
references. Both ranges span zero to ten. [Reference swaps](id-audionoise-swaps.csv)
include the actual assignment, with no hidden name restored.

## Fixed acoustic offers

Entries count retained hits / errors on intact offers and errors
with the true name masked. Controls have different workloads.
Compatibility requires the proposed name to have the supplied
category and count. Frequency requires a unique lead in matching
reference counts. Shape requires the lowest median distance to
normalized gaps. A contest requires a reference for the acoustic
winner and at least one rival in the same category and count.

| Pool | Offered | Compatible | Frequent | Shape | Expected under timing shuffle |
|---|---:|---:|---:|---:|---:|
| Complete count gallery |49 / 10 / 59|49 / 1 / 36|13 / 0 / 1|18 / 1 / 17|17.47 / 1 / 15.90|
| Same gallery, contest required |44 / 1 / 35|44 / 1 / 35|8 / 0 / 0|18 / 0 / 4|17.47 / 0 / 3.57|
| Same contests, matched references only |44 / 1 / 35|44 / 1 / 35|8 / 0 / 0|32 / 0 / 29|27.32 / 0 / 29.83|
| All matched contests without NOISE |47 / 1 / 35|47 / 1 / 35|15 / 1 / 0|35 / 0 / 29|30.32 / 0 / 29.83|

Of 72 correct, 11 incorrect and 66 masked [#1802](id-tailgate.md)
offers, 59, two and 35 have real same-category contests across
all click counts. Among eight masked 5-NOISE offers none does.
Six survive the original vote. Of 17 masked agreements overall,
13 lack a matching contest. Four of five 2007 errors per channel
have complete count support and one has a contest. Neither vote
retains any. Both channels reuse the same queries. No 5130 offers.

Removing NOISE from both sides leaves 59 / 10 / 58 acoustic
offers and **zero** complete count galleries among them. The last
row above allows reduced galleries and additional click counts.
It cannot validate the original rule. None of the matched contests
restores masked references.

## What varies under shuffling?

The original count vote varies on two dates for hits (February 2
and 3), zero for wrong intact offers and two for masked errors.
With matched references, four dates contribute variation in hits,
all 1+1+3. February 3 alone contributes 11 versus 7.41 expected
of the total 4.68-hit excess. Masked errors vary on five dates.
The annotation is retrospective. Dependence within recordings,
one reference date, reused clips and the small number of competing
dates limit inference. The ten selected agreements supply no
within-day evidence of additional discrimination.

[Plan 2a240a400](id-audionoise-plan.md) · [Code](id_audionoise.py)
· [Offers](id-audionoise-offers.csv) · [Summary](id-audionoise-summary.csv)
· [Permutation cells](id-audionoise-permutations.csv)

Run `python3 -IB experiments/id_audionoise.py ../inputs`
with S01 and local #2141 edges. Uses [sequence ranks](id-sequence.csv)
and [clip links](s07-join-audit/clip-rows.csv) from S01/S07,
Sharma et al., Paradise et al. and DSWP (CC BY 4.0).
The shuffle assigns all query shapes within date, channel, count
and annotation, including refused calls. For each outcome the
assignment matrix contains zero rows outside eligible slots.
Its total divided by cell size gives the exact expectation. The
sum of squared doubly centered entries divided by cell size minus
one gives variance (zero for a singleton). Positive variance marks
an informative date for that outcome. Counts share queries across
outcomes. No acoustic scoring or manual label was refitted.
