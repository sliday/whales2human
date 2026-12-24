# Method, in words. Write your own program from this page.

Question: does the rhythm of a bat's call tell whether the addressee then leaves, beyond what was known before the call? And does that depend on the situation?

Inputs in in/: Annotations.csv, FileInfo.csv (Prat et al. 2017, CC0), Metadata.txt (their description), held_out_days.txt (recording days set aside by a seeded draw).
FileInfo: column 6 is the recording time, columns 7 and on are start and end samples of the voice segments, 250,000 samples a second.

Case: one row of Annotations with emitter > 0 and addressee > 0 (a minus sign means the roles are in doubt), context 2 to 12, the addressee's action before and after not 0. Its segments are those of the file that overlap
the annotated section (end after its start sample, start before its end sample). At least two segments. Contexts with fewer than 100 such cases are dropped.
Outcome: the addressee leaves, action after = 2 or 4. Otherwise not.
Eight signs: ln number of segments; ln time from the first start to the last end; ln median segment; ln median pause (pauses under 1 ms count as 1 ms, everywhere); ln segments a second (number / that time); standard deviation (divide by n) of ln segment
duration; ln first segment; ln first pause. Scaled by mean and standard deviation of the training cases, cut at -4 and +4.
Base: context, emitter's and addressee's action before, emitter, addressee, each as 0/1 columns for every value.
Models: logistic regression with a ridge penalty lam/2 x sum of squared coefficients, no penalty on the constant, on the sum of the losses. A = base. B = base + signs. C = B + each sign times each context.
lam from 1, 3, 10, 30, 100, 300, for each model by five folds of the open days (your own random folds).
Train on the open days, test once on the held-out days. Loss = minus log likelihood of a case.
Q1: loss A - loss B. Q2: loss B - loss C. Both: A - C. Sum by day, then the signs of whole days are flipped at random (10,000 times), one-sided p for a sum above 0.
Rival: the same with the last two signs only (first segment, first pause).
Q4, situation from rhythm: means of the scaled signs by context on the open days, their pooled covariance S (divide by the number of cases), 0.5 S + 0.5 I trace(S)/8, weights = inverse times mean. For two held-out cases of one day in different
contexts a and b: right if value(a) - value(b) is larger for the case from a, half right if equal. Share for each day and pair of contexts, averaged with weight na nb / (na + nb). Chance: contexts shuffled within days, 99 times.
Planted reactions: keep all cases, replace the outcome by a draw with log odds = fitted model A on the open days (lam 10) + s x 0.5 x z, z = the rate sign in standard deviations. "Same": s = 1. "Mixed": contexts sorted by number of cases, s = -1, +1, -1, ...
Take n = 100, 300, 1,000, 3,000, 9,000 cases at random from the open days to train and as many from the held-out days to test, lam 10, 100 tries each. How often is B better than A at p <= .05, and C better than A?
