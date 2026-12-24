# What survives hiding the candidate pair while keeping true groups?

Local follow-up to [#2296](https://github.com/DenisSergeevitch/whales2human/pull/2296).
Its first two isolated marks per group gave 14 strict correct orders
and six ties among 20 seconds when supplied both names. #2173 used
seven-mark windows with a 4.41-sample gate and #2179 required stable
assignments. Here remove only the candidate-pair hint on #2296's
same 20 hand-supported seconds, then stress absent names. Known
data, no physical identity, detection or real source validation.

## Fixed rule

Rebuild the two #2296 query lags from the saved anchors. Use #1399
peak of the mean absolute normalized autocorrelation of demeaned
441-frame cuts at lags 89..220. Earlier dates only. Drop clips
touching duplicated #2144 windows. For each catalogue label take
the median over component medians of clip peaks. Verify the true
pair reference costs before broadening the candidate set.

Keep both known groups anonymous to the scoring function. Compare
all ordered assignments of different earlier labels by summed
absolute lag error, no radius gate and no second try. Refuse on
any tie for minimum or fewer than two labels. Then delete the
first, second or both true labels separately from all past data,
including entire components touching a removed label even via a
clip ineligible for training. Rebuild medians before each stress
test. No query data enter the gallery.

## Failure analysis

Report intact ordered exact, wrong, swapped, partial and withheld
proposals and the fates of the original 14 strict successes.
Count any assignment with missing names as a false pair, including
those with one correctly retained group. Show number of candidates,
components and reference dates, single deletions together and
separately, both removed, date groups, pairs, omitted query dates
and equal-component rates. These stress folds are dependent. Report
lack of support separately from tied minima. To retain the supplied
pair result require all 14 strict successes unchanged and no false
pairs after removals. Otherwise document the failure without tuning.
