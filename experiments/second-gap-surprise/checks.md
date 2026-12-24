# Follow-up checks · after primary scoring

Primary code f0a0d1a. 145 development and 41 later cases. Adding conditional
surprise to a model which already knew marginal rarity increased log MSE
1.1626% and 0.0963%. The following diagnostics cannot change that verdict.

1. Independently rebuild predictions for the saved targets with a separate
   source read, interval counters, and ridge solver. Check every next onset,
   order, source role, elapsed time and bit score. Recompute the means.
2. Marginal and conditional rarity are correlated by design. Fit the same
   raw baseline with the conditional score alone added (no marginal score
   or matching-history support). Compare to raw and report the full
   development slope. This checks whether the strict baseline hides
   a simpler effect, not an additional confirmation.
3. For the original fits, check fixed predictions only where the prior
   B calls have complete intervals and end before A starts, with no B
   click already in progress. Inspect date influence by pooling windows.
