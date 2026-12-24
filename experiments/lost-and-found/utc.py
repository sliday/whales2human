"""Added at the last stage, after the score. The archive of 2002 to 2005 prints its times 6 h behind GMT (GBIF field eventTime,
and the tagging times in the team's report). Distances do not change, but the calendar day that makes a joint day does.

  python3 -I utc.py swss.csv GPS.csv ARGOS.csv
"""
import importlib.util, os, sys

spec = importlib.util.spec_from_file_location("lost", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lost.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

data = L.load(*sys.argv[1:4])
for hours in (0, 6):
    moved = {y: {k: [(t + (hours / 24 if y <= 2005 else 0), a, b) for t, a, b in v] for k, v in ws.items()} for y, ws in data.items()}
    v, s = L.verdict(moved), L.verdict(moved, t=L.tables(moved, *L.STRICT))
    for name, x in (("all losses", v), ("lasting losses", s)):
        print(f"archive times + {hours} h  {name:15s} losses {x['loss']:3d}  meetings {x['meet']:2d}  watched {x['watched']:3d}"
              f"  by accident {x['expected']:.1f} ({x['span'][0]:.1f} to {x['span'][1]:.1f})  ratio {x['ratio']:.2f}  p {x['p']:.3f}")
    print("   by the planned rule:", L.word(v, s))
