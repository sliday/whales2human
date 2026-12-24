# T-1869 · Which side do killer whales lie on at depth?

[Result](../../theories/current/orca-right.md) · [Plan](plan.md) · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy, Matplotlib for the figure. Inputs, with checksums in [inputs.sha256](inputs.sha256): the 25 files `oo*prh50.mat` of [S1850K](../../SOURCES.md#s1850k-killer-whale-tags), and `case_study_1_data.csv` and `case_study_2_data.csv` of [S1869P](../../SOURCES.md#s1869p-killer-whales-of-2020). The first two commands run once for each `.mat` file and fill a folder `DIR`. The vote itself needs only the two tables. All others take a minute or less.

```sh
E=experiments/orca-right
python3 -I $E/reduce.py oo09_234aprh50.mat DIR/oo09_234aprh50.npz
python3 -I $E/lean.py oo09_234aprh50.mat DIR/oo09_234aprh50.lean.json
python3 -I $E/first.py DIR                                                        # where it was found
python3 -I $E/power.py                                                            # power of the vote for 6 and 7 whales
python3 -I $E/score.py case_study_2_data.csv case_study_1_data.csv --real         # the vote
python3 -I $E/check.py case_study_2_data.csv                                      # second program, by dive
python3 -I $E/attack.py DIR case_study_2_data.csv case_study_1_data.csv           # zero, depth, lean, single whales
python3 -I $E/start.py DIR                                                        # without the first minutes
python3 -I $E/phase.py DIR case_study_2_data.csv case_study_1_data.csv            # way down, bottom, way up
python3 -I $E/when.py DIR foraging_data.csv                                       # catches, and the length of spells
python3 -I $E/dates.py DIR case_study_2_data.csv case_study_1_data.csv               # dates in place of whales
python3 -I $E/turns.py DIR                                                        # which way the path bends
python3 -I $E/turn_ways.py DIR                                                    # after review: how the turn hangs on the heading used
python3 -I $E/turn_attack.py DIR                                                  # tilted axes, edges of spells
python3 -I $E/circle.py DIR                                                       # net turn of whole bottoms
python3 -I $E/sperm_turns.py S06 S06_NEW                                          # the same for sperm whales
python3 -I $E/sperm.py S06 S06_NEW                                                # sperm whales
python3 -I $E/sperm_rock.py S06 S06_NEW                                           # sperm whales take sides in turn
python3 -I $E/figure.py DIR case_study_2_data.csv case_study_1_data.csv side.png
```

Expect 72% on the right side, 6 of 7 whales, exact one-sided p .0234.
