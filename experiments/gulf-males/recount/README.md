# Recount by a second agent

It had the [plan](../plan.md) and the archive, not our program or results. Put `gulf.zip` beside the programs, then:

```sh
python3 parse.py raw.npz        # reads the archive
python3 main.py                 # the vote and the lines of the plan
python3 dep.py                  # by deployment
python3 maxt2.py                # 1,593 looks, corrected for their number
python3 hours.py                # labels and midnight, also hours2.py to hours5.py
python3 robust.py; python3 more.py; python3 maxt.py; python3 faults.py
```

Each takes less than a minute on eight cores. [output.txt](output.txt) holds what they print, without warnings. `core.py` is shared by them.
