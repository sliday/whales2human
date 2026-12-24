# Does removing both sides of historical peak collisions change agreement errors?

Exploratory audit by @alitsvin with Codex. The same 231 S07 boat crops
joined to S01 catalogue labels as #2221 have been examined. No recipient,
response horizon, independent source identity or new encounter is claimed.
#2144 removed chosen duplicates, #2147 masked pulse features, callerblind
tested dependence on names, markfit removed ambiguous detections and
pcmoffers varied minimum deletion galleries at fixed fits. #2341 checked
roster support. Here test whether the three wrong natural agreement calls
on newcomer 5130 persist after **refitting both models** with neither
endpoint available. Loss or replacement of any of these three calls
defeats exact persistence. Sample depletion could itself change decisions.

Use id-pcmoffset-pairs.csv rows with limit 0, either low > 0
(always an equal-sample cross-label collision over tied solutions,
primary 26 endpoints) or high > 0 (possible, sensitivity 34).
Cross-check with tied optional_drop and implicated in pcmexclusive.
Preserve chosen 40 x features from id-pooledlag-features.csv and
original undirected #2141 components including paths through removed clips.
Use all 449 id-runoffmask-decisions.csv slots from #2221 at 0e77beb33.
January 23 and 26 2005 seed history. Test each February 1, 2, 3, 7,
17, 18 and March 2 against strictly earlier dates. For each supplied
single mask remove all earlier components touching that label first.
Compare intact, gallery removal only and removal from gallery plus both fits.
Keep every query fixed. Also restrict all arms to the same retained
queries per cutoff, and separately to queries retained by both. Record
withheld slots, any loss of enrollment and failed support separately.

As in #2221, fit on all unordered cross-day clip pairs using absolute
feature differences, target same name. Weight by inverse product of
endpoint label-component counts, normalize within unordered name pair
to one, then each target to half the training clip count. Score each
surviving name averaging predicted probability equally over dates,
components within date then clips within component. Rank descending,
numeric ID ascending for ties. Refit the top two directly on all
available prior clips of those names using equal mass per label, date
within label, component within date and clip within component,
total weight the direct training count. Both fits use weighted population
standardization (constant scale one) and L2 logistic with intercept,
lbfgs C=1 tol=1e-9 max_iter=2000. Direct tie keeps leader. Abstain on
fewer than two candidates or a missing verifier class.

Compare forced leader, forced direct winner, unique leader score >=.80
and this last rule also requiring direct agreement (primary). Count hits,
wrong names by status, abstentions, gained and withdrawn calls against
intact, separately natural and masked, by date and actual label, and
omit each date from totals. Verify intact against #2221. Repeated slots
are dependent. Query exclusion uses retrospective labels.
