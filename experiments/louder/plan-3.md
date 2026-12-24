# Third plan · Louder in company, off Hawaii

Frozen before any level of this table was compared with company. Owner @boris-timofeenko.

The pilot gave +1.3 dB in company on four tagged whales off Dominica, a second look on other files +0.6 dB, together +1.2 dB (−0.8 to +3.2), undecided. Here are other whales in another ocean: the [table of codas off Hawaii](../hawaii-codas-card.md) by @yesetsissenov ([#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539)), 2,802 codas of 2017 with time, direction and level on a towed array. Calls from one direction within a minute come most likely from one whale at one distance, so a change of level is a change of the whale and not of the way.

**Seen so far:** the data card, the columns, and how many codas fall into each class below. No level.

## Rows and classes

- `likely` of 0.5 or more, without the flags `endfire` and `double`, as the card advises (its rule for `endfire` is applied to all encounters). 766 rows.
- **Track:** codas of one encounter whose delay differs by less than 0.5 ms from the one before in the track, less than 60 s after it. Tracks of 3 codas or more with at least one coda alone.
- **Another whale:** a coda whose delay differs by more than 1 ms.
- **Just after another:** another's coda ended less than 5 s before this one began (47 on 19 July, 5 elsewhere). **Just before another:** another's coda began less than 5 s after this one ended, and none before it (17). **Alone:** neither. Codas that overlap another are left out, because the sounds add.
- **Level:** `level_db` plus `noise_db`.

## Why the mirror is needed

The detector works worse when many whales click. In busy moments it may list only loud codas. That would make company look loud whatever the whales do. But busy moments surround a coda on both sides. **A whale can raise its voice after another's call and not before it.** So the class *just before another* carries the fault of the recording and not the reaction.

## Score

Level of a coda minus the mean level of the codas alone in its track within 60 s. Mean over codas. Comparison: levels turned along each track by a random number of codas, 10,000 times.

- **Held:** *just after another* is above zero with one-sided p < .05, **and** it is above *just before another* with one-sided p < .05.
- **Not repeated:** the 95% interval of the first excludes +1.2 dB from below.
- **Undecided:** anything else.

Also reported without a vote: the same with `likely` of 0.3 or more, and by encounter. Nine of ten cases come from one encounter, 19 July 2017. A pass would hold for that group of whales only.

**Sensitivity first:** at turned levels 0, 1, 2 and 3 dB are added to the class *just after another*.
