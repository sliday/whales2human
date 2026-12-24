# Can earlier gap scores forecast the veto quota?

Local feasibility check after galleryjack. #2198 tuned a score
threshold on earlier simulated hidden failures. Cohortnorm-forward
and galleryjack used a quota from the current batch. Here estimate
the gap threshold and volume without any current score or hidden
outcome. The gallerysupport audit already showed that only
February 3 had mixed success among issued calls.

Preserve all #2198 target folds. For each mask (including none),
replay that same omission on *every* earlier query day with a
trainable gallery, even when the omitted label did not return.
Purge its past PCM components exactly as in galleryjack. Keep
the full query batches. Ignore all truth and error fields during
calibration. Never copy natural outcomes into an omitted fold.
Fit once per historical fold. Count earlier .80 calls and those
kept by the fixed galleryjack veto. A cutoff separating kept and
removed volumes needs both types and at least two earlier days
with .80 calls for even minimal date replication.

Before forecasting, count target days, original calls and veto
opportunities on eligible folds. Require at least two distinct
target days per schedule with both retained and declined .80 calls
after this history gate, so that one date cannot determine the
volume comparison. Otherwise report only the support audit and
already frozen .80 and veto coverage and errors. No fallback
borrowing or outcome-driven change to the gate.

If supported, forecast volume by historical veto count divided
by all historical query clips times current batch size. Use the
gap of the last retained position when ranking all historical
.80 calls by gap to that historical count. Include boundary ties.
Apply that cutoff unchanged to current .80 calls. Compare absolute
count errors, coverage and wrong calls per issue against .80 and
galleryjack by date, natural and mask schedules separately.
