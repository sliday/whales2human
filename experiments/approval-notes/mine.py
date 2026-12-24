"""Print the last approval of each merged pull request of one account, newest first, to look for notes in it.

python3 -I experiments/approval-notes/mine.py ACCOUNT [HOW_MANY]
One request to GitHub for each pull request and one for the list. Without a login GitHub allows 60 an hour.
"""
import json
import sys
import urllib.request

REPO = "DenisSergeevitch/whales2human"


def get(path):
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/" + path, headers={"User-Agent": "mine.py"})) as page:
        return json.load(page)


many = int(sys.argv[2]) if len(sys.argv) > 2 else 20
for pull in get(f"search/issues?q=repo:{REPO}+is:pr+is:merged+author:{sys.argv[1]}&sort=created&order=desc&per_page={many}")["items"]:
    said = [r["body"] for r in get(f"repos/{REPO}/pulls/{pull['number']}/reviews?per_page=100") if r["state"] == "APPROVED" and r["body"]]
    print(f"\n==== #{pull['number']} {pull['title']}\n{said[-1] if said else 'no approval with a text'}")
