# Near-collisions of hunting clicks, replay

[Result](../../theories/failed/near-collision.md) · [Plan](plan.md)

Save `clall.txt` (417,146,705 bytes, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`) from Related Files in the [S429C supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) as `$D/clall.txt`, outside the checkout. Python 3.12.10, NumPy 2.4.1. No manual step. The programs print totals, never click times.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I score.py --selftest                       # made-up trains, half a minute
python3 -I score.py "$D/clall.txt" --score           # score.txt, about a minute
python3 -I score.py "$D/clall.txt" --limit -0.18 100 # limit.txt, about ten minutes
python3 -I score.py "$D/clall.txt" --extra           # extra.txt, 10 September 2003
python3 -I check.py "$D/clall.txt"                   # check.txt, second program, four minutes
python3 -I score.py "$D/clall.txt" --develop 40      # develop.txt, before the score, half an hour
python3 -I after.py "$D/clall.txt" 60                # after.txt, after the score, ten minutes
python3 -I after.py "$D/clall.txt" 60 --more         # more.txt, after the score
python3 -I after.py "$D/clall.txt" 60 --wrong        # wrong.txt, after the review: wrong clocks, seldom heard, eight minutes
python3 -I after.py "$D/clall.txt" 100 --sooner      # sooner.txt, after the review: the next click comes sooner, five minutes
python3 -I review_check.py "$D/clall.txt" --attack 100 # review_check.txt, second agent, about twelve minutes
python3 -I versus.py "$D/clall.txt" 40               # versus.txt, T-429's score on the same plants, after the score
```

Expect `NOT FOUND`, step score −0.18, p .8065.

**Changed after the score:** `score.py --extra` stopped with an error, because "without any one date" has no meaning for one date. That line was mended. `--score` prints the same as before.

**Added in review:** `review_check.py` is the recount of a second agent of the same model. It had read `score.py` before writing it, and shares no code with it. It counts 15,534 clicks within 15 ms where `score.py` counts 15,536. `after.py --wrong` repeats its tests of clocks and hearing with the first program. `after.py --sooner` answers @DenisSergeevitch, who also [recounted the scores](https://github.com/DenisSergeevitch/whales2human/pull/2655#pullrequestreview-6497386913) with his own code.
