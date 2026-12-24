"""After the score: the same without tags that the authors of S429C mark as exposed to sonar (all tags missing from their list). Usage: no_sonar.py clall.txt ListOfTagsUsed.txt"""
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
for word, dominica in (("other seas", False), ("Dominica", True)):
    D = s.load(dominica)
    print(f"{word}: sonar tags left out: " + ", ".join(t for t, (_, p) in D.items() if p == "not named"))
    D = {t: v for t, v in D.items() if v[1] != "not named"}
    s.summary(word, [s.slope(w) for w, _ in D.values()], D)
# the second program with places from the list alone
src = pathlib.Path(__file__).with_name("check.py").read_text()
old = '(place.get(tag) == "Dominica" or bool(re.match(r"sw1[456]_", tag))) != want'
assert old in src
exec(compile(src.replace(old, 'tag not in place or (place[tag] == "Dominica") != want'), "check.py", "exec"), {"__name__": "check"})
