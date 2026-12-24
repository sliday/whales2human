# T-1985 · Do sperm whales open a conversation with a long call?

[Result](../../theories/current/long-hello.md) · [Plan](plan.md) · [Second plan](plan-2.md) · [Third plan](plan-3.md) · [Fourth plan](plan-4.md) · [Fifth plan](plan-5.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, pandas, SciPy and xlrd. Inputs: `S782M_codas.csv` ([S782M](../../SOURCES.md#s782m-mediterranean-dialects)), `S02_pacific.csv` ([S02](../../SOURCES.md#s02-pacific-codas)), the worksheets of [S04](../../SOURCES.md#s04-may-recordings), the table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the files `sw*prh*.mat` of [S06](../../SOURCES.md#s06-depth-and-posture).

```sh
E=experiments/long-hello
python3 -I $E/score.py S782M_codas.csv S02_pacific.csv S04 --real      # the vote, also --planted (slow for the Pacific)
python3 -I $E/check.py S782M_codas.csv S02_pacific.csv                 # second program
python3 -I $E/look.py S19A.csv S06 S06_NEW                             # the look at Dominica, and attempts to break it
python3 -I $E/on_record.py S19A.csv S06 S06_NEW                            # after review: only openings after a silence on record
python3 -I $E/pacific_all.py S02.csv                                      # after review: the Pacific with every numbered call
python3 -I $E/same_whale.py S19A.csv                                   # the first call against later calls of the same whale
python3 -I $E/may.py S782M_codas.csv S02_pacific.csv S04               # 2018 without doubled worksheets
```

The second plan, on the 33 worksheets of [S62R](../../SOURCES.md#s62r-remote-codas) (hashes in `experiments/paired-opening.sha256`):

```sh
python3 -I $E/later.py S62R --real             # the vote, also --planted
python3 -I $E/later_attack.py S62R             # attempts to break it
```

The third plan, on listeners:

```sh
python3 -I $E/join.py S19A.csv S06 S06_NEW --real      # the vote, also --planted
python3 -I $E/join_check.py S19A.csv                    # second program
```

The fourth plan, on silences inside exchanges:

```sh
python3 -I $E/silence.py S19A.csv S62R --real      # both votes, also --planted
```

The fifth plan, on openings with the silence on record (`S05_Haifa.csv`):

```sh
python3 -I $E/july.py S05_Haifa.csv --real      # also --planted
```

Expect −0.14 (p .96) for the Mediterranean, +1.27 (p .0002) in the look at Dominica, and +0.78 (p .0002 and .0013) for 2022 and 2023.
