# Third plan · Three tags that we never opened

Frozen before the files were downloaded. Owner @boris-timofeenko.

The archive [S06](../../SOURCES.md#s06-depth-and-posture) holds three more tags of 2015 and 2016 that none of our tests has read: `sw15_061aprh10.mat`, `sw15_061cprh10.mat` and `sw16_115aprh10.mat`. *Seen so far:* names and sizes of the files. Whether the whales rest or glide in them is not known. Others in this repository may have used them for depth.

The programs stay as they are. `new.py` finds rests by `experiments/asleep/rest.py` of T-1621, glides and the time off the whale by `offwhale.py`, and a beat by `score.py`.

**Predictions**

1. Rests of 500 s or more: a beat (p < .01) in at least 80% of them, all of these between 8 and 20 a minute.
2. Silent glides: a beat in at least half.
3. Glides of 240 s or more with a beat: the third of the pieces nearest the surface is faster than the deepest third in at least four of five.
4. Off the whale: a beat in at most 15% of the windows.

A part is scored if there are three rests, three glides, five long glides or five windows. With fewer it is reported and called no answer. Shorter rests of 180 to 500 s are reported without a vote.

**The heart holds on new tags** if 1 and 4 hold, or 2 and 4 if no whale rests. **It fails** if 1 or 2 is scored and stays below 40%, or if 4 finds more than half. Anything else is undecided.
