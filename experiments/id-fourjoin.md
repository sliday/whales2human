# Four-click crops add seven provisional 5722 links on two dates

[Plan c74b9c927](id-fourjoin-plan.md) · [Blind decisions f5e84163f](id-fourjoin-blind.csv) · [All duration candidates](id-fourjoin-candidates.csv) · [Locator comparison](id-fourjoin-audit.csv)

The most important limitation is the crop itself. **13/14 retained files
had just one candidate of any click count** after comparing WAV length
to catalogue duration plus one second, within one sample. All seven
5722 files had this property. The detector checks compatibility with
the proposed timing. It provides little evidence for choosing among
multiple catalogue rows or for a biological identity.

The [duration-free audit](id-fouranchor.md) found 2–47 competing
four-hit rows per provisional 5722 crop. All seven files matched
by length alone. None supports independent enrolment of a caller.
When the proposed rows were removed across all crops, the combined
rule admitted two alternatives versus eleven for length alone.

## Support

The screen tested 362 mono S07 crops against 8,705 valid S01 rows
including 818 four-click rows. 39 files had at least one four-click
duration candidate. Eleven of these have a different count under
the [#1011 locator](s07-join-audit/clip-rows.csv). None passed.
Of 28 proposed four-click files, eight lacked four aligned detections,
six had an insufficient lead and 14 passed. All 14 agreed with the
locator. All were distinct row claims with nonzero IDN. The locator
itself remains a hypothesis. The detector in #1011 was developed
on this release, so even the blind comparison reuses information.

| 2005 date | Proposed IDN | Linked / proposed | Type |
|---|---|---:|---|
| Jan 23 | 5561 | 1/1 | 4-NOISE |
| Jan 23 | 5703 | 1/1 | 4R1 |
| Feb 1 | 5130 | 2/2 | 4D |
| Feb 7 | 5130 | 2/7 | 4D |
| Feb 11 | 5722 | 0/3 | 4D |
| Feb 15 | 5130 | 1/1 | 4D |
| Feb 15 | 5722 | 4/6 | 4D |
| Feb 27 | 5722 | 3/7 | 4D |

The accepted clips occupy 14 of 263 PCM components across the full
mono inventory. Three (36, 165, 166) share PCM with existing linked
clips in [#1395](id-waveform.md) and 35 shares PCM with another
unretained clip. No linked date conflict was found. All seven 5722
components are singletons under the exact block check. A variable
1102-sample block must align on one side. This can miss shorter
overlaps, shifted sample grids and other common recording context.

Feb 15 supplies the first supported arrival in this subset, four
clips against a single returning 5130 of the same type. Feb 27
supplies only three returns with one previous date and no same-day
four-click competitor. Thus there is at most one arrival and one
return occasion. The rejected Feb 11 proposals matter for claims
about first appearance. These are catalogue labels. Source identity
and independence of acoustic attribution would need external
verification. No classifier was trained.

## Attempts to break the join

- Of 23 fully aligned four-click pairs inside the gate, three disagree
  with the locator. Clips 298, 352 and 355 tie another row even
  with the proposed row present. All three are withheld.
- Removing each clip's own locator from its candidate list yields
  two wrong-row proposals among the 28 four-click cases. Clip 352
  matches line 1129 (IDN zero), 355 matches 1764 (5722). Both are
  2010 recordings under the catalogue dates. The second illustrates
  how even an apparently correct name can conceal a wrong recording.
  Neither survived the original competition. Zero additional
  proposals arose on the other 334 files.
- Reversing intervals yields one accepted placebo on clip 273, line
  883, despite a change above 4 ms in an internal mark. Outside
  the length gate 2,757/296,069 clip-pattern pairs align on all
  four positions. The 25% ambiguity screen removed no proposal.
  These repeated and deliberately perturbed tests describe failure
  modes. They do not measure a false identification rate.

## Replay

From this PR checkout with the [S01 and S07 releases](../SOURCES.md)
under D, using Python 3.11, NumPy 2.3.5 and SciPy 1.17.1, run

```bash
set -eo pipefail
python -IB experiments/id_fourjoin.py D | cmp - experiments/id-fourjoin-blind.txt
python -IB experiments/id_fourjoin_check.py D | cmp - experiments/id-fourjoin-results.txt
git diff --exit-code -- 'experiments/id-fourjoin-*.csv'
```

The first command verifies the input bytes and [detector](s07-join-audit/common.py)
and [score](s07-join-audit/score.py) before use. The second reads the
frozen decisions and [existing gallery](id-pooledlag-features.csv).
Only the 44.1 kHz mono panel is in scope.

## Does matching a row identify four detections?

[Distinct peak sets](id-fourtrains.md) show that 17 of 28 short
clips have 2–5 different sets matching the same proposed row. Only
three have one set, and only one of those has competing sets for
other rows. A post hoc test credited any compatible winner. On the
20 clips with a compatible set, spectral similarity scored 19 and
level 17. The compatible spectral winners also fit 37 other rows.

[Crop geometry controls](id-trainplacebo.md) found a compatible
peak set among the best endpoint matches in all 20 supported clips,
with ties in 16. Breaking those ties by spectral similarity gave 20
compatible choices and by level gave 19. Only clip 273 separated the
two methods. Both endpoints reflect the original cropping convention.
