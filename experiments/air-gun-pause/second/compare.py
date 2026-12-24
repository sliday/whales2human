"""Do both programs give the same scores for the same shots and clicks?

  python3 compare.py SAMPLE OURS_AND_THEIRS.txt

SAMPLE holds 700 whales of stations 14 and 16 with the shots of other days (branch data/air-gun-pause, sample/).
Its station names 13 to 19 are made up. No recording of the test is in it.
The text file is what `python3 second.py cross SAMPLE/part-0.jsonl.gz OUT` wrote.
"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import air_gun_pause as g

rows = [{"weeks": [g.week(r)], "scores": [[g.score(r)]]} for r in g.lines(sys.argv[1]) if g.takes_part(r)]
theirs = json.loads(pathlib.Path(sys.argv[2]).read_text())["primary"]
for name, col in (("delay", 0), ("pause", 2)):
    here = g.items(rows, col)
    value, error = g.a.contrast((1, here))
    other = theirs[name]["statistics"]["whales that heard shots − zero"]
    print(f"{name}, {len(here)} recordings: ours {value:+.5f} ± {error:.5f}, second program {other['value']:+.5f} ± {other['error']:.5f}")
