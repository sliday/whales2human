# T-1755 · One sonar for two

[Result](../../theories/failed/one-sonar.md) · [Plan](plan.md) · [Output](output.txt) · [Checks](checks-output.txt) · [Recount](recount-score.txt) and [its checks](recount-check.txt)

Python 3.12 with NumPy 2.2.6. Keep `clall.txt` of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (417 MB, linked under "Related Files" in the authors' supplement) outside the checkout. No licence is stated, so we do not pass it on. The scorer imports [companion_stop.py](../companion-stop/companion_stop.py), which checks the digest, and [hunt_together.py](../hunt-together/hunt_together.py).

```sh
python3 experiments/one-sonar/score.py --selftest
python3 experiments/one-sonar/score.py "$D/clall.txt" --power    # the plan's table, two minutes
python3 experiments/one-sonar/score.py "$D/clall.txt" --score    # output.txt, ten seconds
python3 experiments/one-sonar/checks.py "$D/clall.txt"           # after the score, one minute
python3 experiments/one-sonar/phase.py --selftest               # added in review: chance that keeps the phase of the dive
python3 experiments/one-sonar/phase.py "$D/clall.txt"            # phase-output.txt, ten seconds
```

Expect 3,711 s against 3,258 s, 1.09 (1.00–1.18), p high .0161 and `SILENT TOGETHER`. **That reading is withdrawn**, because its chance level ignores the phase of the dive. `phase.py` gives 1.11 (1.00–1.22) from the start of a dive and 1.07 (0.97–1.18) from its end. The recount reads from a folder `in/` beside the program:

```sh
mkdir -p "$D/recount/in"
cp experiments/one-sonar/recount.py "$D/recount/"
cp experiments/companion-stop/companion_stop.py experiments/hunt-together/hunt_together.py "$D/clall.txt" "$D/recount/in/"
python3 "$D/recount/recount.py" cache && python3 "$D/recount/recount.py" score
```

No manual step.
