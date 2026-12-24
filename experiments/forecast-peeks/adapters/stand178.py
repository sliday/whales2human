"""Stand-in for codamd.csv (S58B, not held). The program takes from it only, per coda number,
focal and whale, and keeps a name only where it equals the Name of the S19A table. So the names are
taken from S19A itself, except on sw119a, where the page says the second table has no name
(unfamiliar.md:131-132). Loader otherwise unchanged."""
import importlib.util, sys


def module(repo):
    sys.path.insert(0, repo+"/experiments")
    s = importlib.util.spec_from_file_location("ut", f"{repo}/experiments/unfamiliar_turns.py")
    m = importlib.util.module_from_spec(s); sys.modules["ut"] = m; s.loader.exec_module(m)
    real = m.R["read"]
    def read(root, name):
        if name != "codamd.csv": yield from real(root, name); return
        for i, r in real(root, m.R["CALLS"]):
            f = r["Focal"] == "1.0"
            yield i, dict(codanum=r["codaNUM2018"], whale=r["Name"] if f and r["Tag"] != "sw119a" else "", focal=str(f))
    m.R["read"] = read; m.R["load"].__globals__["read"] = read
    return m
