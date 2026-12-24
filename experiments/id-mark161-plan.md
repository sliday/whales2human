# Does January 26 support matter more than the particular feature vector?

Markvote found 25 agreement calls lost when deleting component 161
at Feb 18. #1729 already split fitting from reference deletion on an
older verifier. #2207 and #2210 remove training pairs on different
folds. #2320 tests scoring history under a frozen fit. New here are
the full #2221 stage interaction and a fixed-design feature exchange.

1. Reproduce the 28 natural Feb 18 decisions using only earlier
   history, including 27 labels 5703 and one 5727. For every
   historical PCM component containing 5703 remove all its clips
   independently from each of three stages (all eight combinations).
   Stages are verifier fitting including standardization, reference
   scoring, and direct all-prior pair fitting. Always use the actual
   leading pair from the first two stages. Preserve original query
   features, .80 gate, weights and all other inputs. Report support,
   candidate changes, correct, wrong and withheld for first choice,
   direct choice and agreement. Do not select a component.
2. For 161 separate changes in scale and regularization from lost
   training evidence. Refit without it using original verifier
   standardization and original total weight, maintaining equal class
   mass. Compare with deletion of only positive 5703 pairs and only
   negatives touching 161 under those same frozen moments and mass.
   Hold scoring gallery and direct fits intact for these checks.
3. Isolate historical allocation at constant sample count. Exchange
   all 40 variables of 161 with each Jan 23 clip labelled 5703, one
   at a time. Preserve day, label, query variables, sample weights,
   PCM membership and number of pairs. Compare fit-only exchanges
   with exchanges in all stages. These deliberately synthetic swaps
   move the feature vector given the rare date's weight. They need
   not represent feasible audio or independent biological examples.
   Summarize by swapped clip and component. No inference beyond the
   single late evaluation date.
