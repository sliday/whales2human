"""Second count of the main row, written apart from company.py, with a database in memory.

    python3 -I recount.py PHOTOS.xlsx
Families of the five are typed in from counts.txt. It shares no code with company.py.
"""
import math, re, sqlite3, sys, zipfile

FAM = dict(A="5586 5710 5712 5714 5719 5720 5723 6088 6196", J="5978 5979 5981 5987", N="5121 5133 5147 5148 5739 5877 6090",
           R="5729 5730 5731 5732 5733 6033", T="5163 5585 5698 5699 5701 5946")
BIRTHS = "A 5586 2010,A 5723 2010,A 5712 2016,J 5987 2010,J 5979 2016,N 5739 2010,R 5732 2015,R 5733 2015,T 5698 2010"

z = zipfile.ZipFile(sys.argv[1])
text = re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)
text = ["".join(re.findall(r"<t[^>]*>([^<]*)</t>", t)) for t in text]
db = sqlite3.connect(":memory:")
db.execute("create table p(t real, cluster text, adults text, class text, year text, who text)")
for r in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet1.xml").decode(), re.S)[1:]:
    d = {}
    for ref, attrs, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>.*?<v>([^<]*)</v>', r.replace("/><c", "></c><c")):
        d[ref] = text[int(v)] if 't="s"' in attrs else v
    if d.get("A") and d.get("U", "").strip() and d.get("C", "").strip() not in ("", "."):
        db.execute("insert into p values(?,?,?,?,?,?)", (float(d["A"]), d["C"].strip(), d.get("F", "").strip(), d.get("I", "").strip(), d["K"], d["U"].strip()))
db.create_function("num", 1, lambda s: int(s.rstrip("?")) if re.fullmatch(r"\d+\??", s or "") else None)
db.execute("create table f(fam text, who text)")
db.executemany("insert into f values(?,?)", [(k, w) for k, v in FAM.items() for w in v.split()])
db.execute("create table b(fam text, who text, year text)")
db.executemany("insert into b values(?,?,?)", [x.split() for x in BIRTHS.split(",")])
db.executescript("""
create table c as select cluster, cast(min(t) as int) day, max(num(adults)) > 1 together from p group by cluster
  having min(cast(t as int)) = max(cast(t as int)) and max(num(adults)) >= 1;
create table g as select who, year from p group by who, year
  having sum(class in ('C','c','CC','CA','C?')) + sum(class glob 'M*') < .5 * count(*)
     and sum(class in ('C','c','CC','CA','C?') or class glob 'M*') < .5 * count(*);
create table s as select f.fam, q.who, q.year, c.day, avg(c.together) share
  from (select distinct who, year, cluster from p) q join c using (cluster) join f using (who) join g using (who, year)
  group by q.who, c.day;
create table x as select s.fam, s.who, s.year, s.day, s.share - avg(o.share) d from s join s o
  on o.fam = s.fam and o.day = s.day and o.who <> s.who
  where not exists (select 1 from b where b.who = o.who and b.year = o.year) group by s.who, s.day;
""")
votes = {}
for fam, who, year in db.execute("select * from b").fetchall():
    a, n = db.execute("select avg(d), count(*) from x where who=? and year=?", (who, year)).fetchone()
    e, m = db.execute("select avg(d), count(*) from x where who=? and year<>?", (who, year)).fetchone()
    print(fam, who, year, f"{a - e:+.3f}", n, m)
    votes.setdefault(fam, []).append(a - e)
v = [sum(q) / len(q) for q in votes.values()]
mean = sum(v) / 5
half = 2.132 * math.sqrt(sum((q - mean) ** 2 for q in v) / 4 / 5)
print(f"mean {mean:+.3f}, range {mean - half:+.3f} to {mean + half:+.3f}")
