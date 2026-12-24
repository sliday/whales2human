"""Name, size and SHA-256 of the raw echosounder file behind every line of an hourly table, and of the XML files with the coefficients.    python3 checksums.py HOURS.csv OUT.csv

Every file is read again from the NOAA archive, turned into its line once more by echosounder.py and compared with the table. Nothing is stored."""
import csv
import hashlib
import sys
from datetime import datetime, timezone
from multiprocessing import Pool

import echosounder as E


def one(a):
    key, size, season, co = a
    b = E.fetch(key)
    E.fetch = lambda k, tries=5: b                                                # the same bytes go into the line
    row = E.one((key, season, co))[1]
    E.fetch = fetch
    return key, len(b), hashlib.sha256(b).hexdigest(), row


fetch = E.fetch
if __name__ == "__main__":
    table = {(r["season"], int(r["hour"])): [r[k] for k in E.FIELDS] for r in csv.DictReader(open(sys.argv[1]))}
    out, seen, bad = [], set(), 0
    with Pool(12) as pool:
        for season in dict.fromkeys(s for s, _ in table):
            for deployment in E.SEASONS[season]:
                files = [(k, s) for k, s in E.listing(f"{E.ROOT}{deployment}/AZFP/") if s > 2.0e6]
                serial = E.pings(fetch(files[0][0]))[0][0]["serial"]
                co = E.coefficients(serial)
                for k, _ in E.listing(E.ROOT + "ancillary/CONFIG/"):
                    if k.endswith(".XML") and f"<SerialNumber>{serial}<" in fetch(k).decode():
                        b = fetch(k)
                        out.append([season, "coefficients", k[len(E.ROOT):], len(b), hashlib.sha256(b).hexdigest()])
                        break
                hour = lambda k: int(datetime.strptime("20" + k.split("/")[-1][:8], "%Y%m%d%H").replace(tzinfo=timezone.utc).timestamp() // 3600)
                jobs = [(k, s, season, co) for k, s in files if (season, hour(k)) in table]
                n = 0
                for key, size, sha, row in pool.imap(one, jobs, chunksize=4):
                    line = [str(x) for x in row]
                    same = line == table[season, hour(key)]
                    bad += not same
                    n += same
                    if same:
                        seen.add((season, hour(key)))
                    out.append([season, hour(key), key[len(E.ROOT):], size, sha])
                print(season, deployment, "serial", serial, len(jobs), "files,", n, "give the line of the table again", flush=True)
    with open(sys.argv[2], "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["season", "hour", "file", "bytes", "sha256"], *out])
    print(len(seen), "of", len(table), "lines have their file,", bad, "files give another line")
