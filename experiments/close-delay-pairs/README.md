## T-2583 · Delay gave 22 correct, 9 tied and 1 wrong. Passing required half credit for ties

[Report, credits and commands](../../theories/current/close-delay-pairs.md) · [Plan](plan.md) · [Original analysis](test.py) · [Output](out.txt) · [Post hoc checks](sensitivity.py) · [Results](sensitivity.txt)

The planned nominal result was 85.63% for delay vs 70.00% for level across four dates (date sign-flip p = 0.25). Nine of ten pairs on 20 June had identical lags of −5 samples. Their half credits were necessary to pass. Giving unresolved ties zero credit leaves 74.38% vs 70.00% overall, 65.83% vs 80.00% without 4 July and 55.00% vs 70.00% without both July dates. No independent localization is established.

[Post hoc geometry](directions.py) · [Counts and error bounds](directions.txt)
