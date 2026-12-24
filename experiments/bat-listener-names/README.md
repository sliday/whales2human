# T-2675 · Replay

Page: [A bat's calls to two partners differ a little within the hour, but that is not shown to be a name](../../theories/current/bat-listener-names.md). Plan: [plan.md](plan.md).

Data: Prat, Taub, Pratt and Yovel 2017, [figshare collection 3666502](https://doi.org/10.6084/m9.figshare.c.3666502), CC0. Put `Annotations.csv` and `FileInfo.csv` in `$DATA`; SHA-256 in the plan. Python 3.12, NumPy 2.5.5. No downloaded code is run.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I list_archives.py zipdir.json                      # what is in the archives, 27 MB
python3 -I select_calls.py $DATA zipdir.json young.csv       # counts.txt
python3 -I select_adult.py $DATA zipdir.json adult.csv
python3 -I read_sound.py young.csv zipdir.json young.npz     # about 330 MB pass, 34 MB are kept, 20 minutes
python3 -I read_sound.py adult.csv zipdir.json adult.npz     # about 40 MB pass
python3 -I bat_names.py toy                                  # toy.txt
python3 -I bat_names.py calibrate young.csv young.npz        # calibration.txt, 10 to 15 minutes
python3 -I bat_names.py score young.csv young.npz            # score.txt, 15 seconds
python3 -I published_style.py adult.csv adult.npz all        # published_style.txt, first line
python3 -I published_style.py young.csv young.npz            # the table by caller
python3 -I published_style.py young.csv young.npz toy        # last lines, partners dealt again before scoring
python3 -I checks.py young.csv young.npz $DATA               # checks.txt, chosen after the score
python3 -I recount.py $DATA young.csv young.npz              # recount.txt, 3 minutes
python3 -I check.py $DATA young.csv young.npz                # check.txt, by a second agent, imports nothing from the study, 4 minutes
python3 -I gap.py young.csv young.npz                        # gap.txt, how sure the lack in near pairs is, 1 to 2 minutes
```

After the review by @DenisSergeevitch:

```sh
python3 -I shape.py $DATA young.csv young.npz                # shape.txt, 2 minutes: length and pieces of the whole call, neighbouring runs kept different
python3 -I measures.py write young.csv young.npz measures    # the 83 numbers of each call, already in the folder
python3 -I measures.py score young.csv measures              # measures.txt: 0.5679 from the table, no sound needed
```

`read_sound.py` names recordings the server refused; read those again before scoring. In our run 12 were read in a second pass. `calibrate` was run part by part (`size`, `power:0.05,0.06`, `false`, `travel`, `echo`), each with its own random start, so one run of all parts gives slightly other counts.

**Labels in `score.txt`.** The program prints "not shown" for tests 2 and 3 because it asks of every test that it also holds without the strongest caller. The plan asks that of test 1 only. By the plan's rule, p ≤ .05, both are a yes (.013 and .028). The page says why they are not counted.

`check.py` and `gap.py` were written after the score.

## Constants the plan leaves out

Found by the second agent. All are in `bat_names.py`, which has not changed since the plan was pushed.

| Constant | Value | If changed |
| --- | --- | --- |
| Floor in the scaling of the 80 numbers | 5% of the largest spread | without it 57.3% |
| Seed of the ten night groups | 1 | other draws 55.5 to 56.8% |
| Log spread of a coefficient | log(spread + 1) | not tried |
| Test 4: penalty, and weight of each voice | 0.05; one over the root of its number of calls | another way of weighting gives 58.9% |
| Test 4: partner 221 | left out, as none of its own calls were read | needed |
