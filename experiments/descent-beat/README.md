# Descent beat

[Result](../../theories/failed/descent-beat.md) · [Plan](plan.md), frozen before the score. [score.py](score.py) needs Python 3 and NumPy (we used 3.13.12 and 2.4.6) and two files of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), which stay outside this repository. It checks the SHA-256 of the first.

~~~sh
python3 -I experiments/descent-beat/score.py clall.txt ListOfTagsUsed.txt count
python3 -I experiments/descent-beat/score.py clall.txt ListOfTagsUsed.txt dev
python3 -I experiments/descent-beat/score.py clall.txt ListOfTagsUsed.txt score
python3 -I experiments/descent-beat/checks.py clall.txt ListOfTagsUsed.txt score
python3 -I experiments/descent-beat/recount.py clall.txt ListOfTagsUsed.txt
~~~

`score` reads the frozen `model.json`. `dev` prints the refit from the development dates and how far it is from that file, and writes nothing (until 23 December 2026 it wrote the refit over the file). `score` should print, for A: 202 dives, 27 dates, error 182 → 189.6 m, slope 160, p .00624. For B: 268 dives, 23 dates, 112.1 → 120.7 m, slope 92, p .02872. `recount.py` is the second program, written from the plan alone. [dates.csv](dates.csv) holds the error of both forecasts by date.
