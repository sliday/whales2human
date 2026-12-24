# Pace of hunting whales, by day and from hunt to hunt

[Result](../../theories/current/day-pace.md) · [Plan 1](plan.md), exploratory · [Plan 2](plan-confirm.md), on unused pairs, public before the score

Python 3.11 or newer with NumPy. Keep these files of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) outside the repository. No licence is stated, so no click rows are published here. The programs check the first two by SHA-256.

- `clall.txt`, under "Related Files" in the authors' supplement
- `ListOfTagsUsed.txt` and `data/ACCURATE_spermwhale_sizefromIPIs.xlsx`, revision `f35af43` of the authors' repository

```sh
E=experiments/day-pace
python3 -I $E/day_pace.py clall.txt ListOfTagsUsed.txt --planted                 # planted.txt, a minute
python3 -I $E/day_pace.py clall.txt ListOfTagsUsed.txt --score sizes.xlsx        # output.txt
python3 -I $E/same_hunt.py clall.txt ListOfTagsUsed.txt --planted                # planted-hunts.txt
python3 -I $E/same_hunt.py clall.txt ListOfTagsUsed.txt --score                  # output-hunts.txt
python3 -I $E/after.py clall.txt ListOfTagsUsed.txt sizes.xlsx                   # after.txt, checks that were not planned
python3 -I $E/confirm.py clall.txt ListOfTagsUsed.txt --old                      # confirm-old.txt, opened pairs against strangers
python3 -I $E/confirm.py clall.txt ListOfTagsUsed.txt --planted                  # confirm-planted.txt
python3 -I $E/confirm.py clall.txt ListOfTagsUsed.txt --rehearse                 # strangers in place of the companions
python3 -I $E/confirm.py clall.txt ListOfTagsUsed.txt --score                    # confirm-output.txt, the vote
python3 -I $E/confirm_after.py clall.txt ListOfTagsUsed.txt                      # confirm-after.txt, the shared depth, not planned
python3 -I $E/next_minutes.py clall.txt ListOfTagsUsed.txt                       # next-minutes.txt, after a comment, not planned
python3 -I $E/clock_shift.py clall.txt ListOfTagsUsed.txt                        # clock-shift.txt, the same
python3 -I $E/same_or_next.py clall.txt ListOfTagsUsed.txt                       # same-or-next.txt, after #2097, not planned
```

Expect r +0.37, p .0298 from the vote and +0.23, p .16 with the depth of each hunt held. Each run takes ten seconds to a minute.

[recount/](recount/) is the work of a second agent that saw only [METHOD.md](recount/METHOD.md). Put `clall.txt` and `ListOfTagsUsed.txt` beside its programs and run `recount.py parse`, `recount.py run`, then `extra.py`, `extra2.py`, `extra3.py` and `shared.py`. [output.txt](recount/output.txt) holds all of them.
