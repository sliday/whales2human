# Does one omitted pulse change the strongest lag advantage?

Exploratory @alitsvin follow-up to #2539 audiospecific 8ea594ec7.
Its strongest native lag x39 beats profile on screened triples
but loses on unmixed triples. #1399 tested click-level consistency,
markmask removed shared windows, audiopulse perturbed the query of
a fixed fitted classifier, audiopeakreject considered outsiders.
Here perturb both earlier clips and the later query in the same
untrained cross-date comparison. No source or listener inference.

Use audiospecific's exact 2,656 screened triples and 109 unmixed
subset, including all archive-wide 2 ms exclusions. For each
participating clip reproduce every #2144 mark's 441 samples
[-88,353) at 44.1 kHz. Demean, take absolute autocorrelation
divided by zero-lag energy at integer lags 89–220, then average
over retained pulses. Take the earliest largest sample for x39.
Profile uses maxima in bins floor(lag*10000/44100)−20. Verify
full features against #1754 and choices against audiospecific.

Remove each pulse contribution in turn without changing timing,
eligibility or other cuts. Report exact lag and bin changes, shifts
exceeding four samples (0.10 ms tolerance), and maximum shifts by
clip. Compare negative absolute lag distance and uncentered profile
cosine with half ties at 1e-12 on identical retained windows. Keep
the same clips and alternatives. Primary sensitivity deletes one
pulse in each of the three clips, enumerating all independent ordinal
choices equally to retain equal counts. Also pair the same ordinal
across all three, and perturb each role separately as diagnostics.
Report average credit and fraction of decisions changed including
ties, strict flips, triples with any change and full baselines.

Average within query × earlier date × rival, then over these cells
per query, queries per query label and day, labels per day and dates.
Report each query date, each date or label omitted in every role and
the two original panels. Require mean lag credit above profile on
both panels under all supported deletions and omissions to claim
a transferable advantage. Deletion variants are sensitivity checks,
not independent calls or a model of detector error.
