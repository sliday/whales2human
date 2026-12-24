# Does requiring both pulse views to match help?

Exploratory after [#1414](id-pair.md), [#1544](id-cepstrum.md),
[#1729](id-coloration.md), [#1754](id-pooledlag.md) and
[#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111).
Unlike additive fusion, a reference pair gets only the similarity
of its worse matching view. One view might otherwise hide a mismatch.
Channel and shared audio could also affect both views together.

Use [#1754 features](id-pooledlag-features.csv) for S01/S07 IDs
5560 and 5561 only. Freeze all Jan 23 2005 references. At clip end,
test Feb 3 and Feb 17 separately, the only later dates with both IDs.
Compute cosine between mean-centered profiles for autocorrelation
(x9 to x38 inclusive) and cepstrum (c0 to c29). A flat profile maps
to zero. Take the smaller cosine for each query/reference pair, then
the median over references per ID. Choose larger median, half credit
on exact ties. Compare each view alone and arithmetic mean cosine
before median. Also compare negative log(1 + absolute x39 difference)
alone and added to the sum of both cosines as in #1802. No fitting.

Average accuracy equally over IDs then dates. Require minimum fusion
to beat mean fusion by five points overall and improve on each date,
without losing to either individual view overall. Report correct
credits by date and ID. Repeat after limiting enrollment and test
to clean=1, to type 1+1+3 and to both. Require positive gain for
clean and same type separately. Omit dates without both IDs in
either split. No inference about true caller, listener or behavior.
