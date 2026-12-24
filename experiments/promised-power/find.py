"""find.py REPO HEADS OUT: passages of plan files that give a chance of passing.

REPO   a clone of this repository that holds the commits named in HEADS
HEADS  heads.txt: "main COMMIT" and one "NUMBER COMMIT" for each open pull request
OUT    a file for the passages, one JSON line for each plan file that has any

A plan file is a .md whose name holds plan, prereg, protocol, proposal or design, or
the README.md of a folder whose name holds plan. From a pull request only files that it
adds or changes are read. Seven nets, each made to catch what the ones before missed:
  1  a sentence with a share next to a word for power or for made-up data
  2  a sentence that ties an assumed size to one seen before, and gives a share
  3  a row of a table of power that names such a size
  4  a sentence with a share, a word for passing and a word for chance, that names
     earlier work or follows a sentence that does
  5  a paragraph with a number whose heading or first words announce power
Two more since a review named a plan that these five had missed (w04-fifth-remote-plan.md):
  6  a sentence that gives the share in words ("half of 200 worlds"), one with "86% of
     tries" and a word for passing but none for power, or a paragraph that begins with
     "could we see it?"
  7  a table of planted or simulated sizes with a share in its rows
At the end it names every plan of promises.csv that no net catches. Nothing but plan
files is opened.
"""
import csv, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

N = r'\d+(?:\.\d+)?\s?(?:%|percent)'
U = (r'(?:tries|draws|runs|worlds|sets|samples|cases|studies|simulat\w*|trials|replicates|made-up|planted|corpora'
     r'|times|synthetic|tables|repeats|experiments)')
SHARE = [
    rf'{N} of (?:the |all )?(?:\d[\d,]* )?{U}',
    rf'power[^.;|]{{0,70}}?(?:{N}|\b0?\.\d+\b)',
    rf'(?:{N}|\b0?\.\d+\b)[^.;|]{{0,25}}\bpower\b',
    rf'\b(?:found|finds?|pass(?:es|ed)?|detect(?:s|ed)?|seen|sees?|told|comes? out|reach(?:es)?|holds?|succeeds?)\b[^.;|]{{0,60}}?{N}',
    rf'\b\d[\d,]* (?:of|out of|in) (?:the )?\d[\d,]* (?:\w+ )?{U}',
    r'chance (?:of|to) (?:pass|succe|hold|find)']
NEAR = r'\bpower|planted|simulat|made-up|made up|worlds|chance to|chance of pass|draws|resampl|bootstrap'
NOT = (r'power (?:spectr|ceps|law)|spectral power|power ratio|power maxima|FFT|kHz.{0,60}power|median power'
       r'|band[- ]power')

SIZE = (r'as (?:in|on|off|at) (?:the |our )?(?:lead|development|first|Dominica|S\d|T-\d|#\d|old|parent|earlier)'
        r'|as (?:seen|found|at first seen|strong as|large as)'
        r'|the (?:lead|parent|published|old|earlier|first|observed|development)(?:.s)? '
        r'(?:size|effect|slope|rate|difference|estimate|value|odds|ratio|result)'
        r'|size (?:we |that we )?(?:saw|seen|found|observed)|if (?:the )?(?:true )?(?:effect|difference|slope|drop)'
        r'|half (?:as|of|the)')
SHARE2 = (r'\d+(?:\.\d+)?\s?(?:%|percent)|\b0?\.\d\d\b|\b\d+ (?:of|in|out of) (?:the )?\d+|half (?:of )?the'
          r'|two thirds|nine (?:in|of) ten|always|almost')
VERB = (r'\b(?:power|chance|probab\w+|would (?:pass|hold|find|show|be found|miss)|passes|holds in|found in'
        r'|finds? (?:it|this)|resampl\w+|simulat\w+|draws|tries|enough|worlds|made-up)\b')

HEAD = (r'\bpower\b|found in|passes? in|share (?:of (?:runs|worlds|studies|tries|sets|draws)|passing|found)'
        r'|chance (?:of|to)|detected|\bpass(?:es|ed)?\b|rule (?:holds|says)|holds in|held in|supported in|says yes|finds')
ROW = (r'development|published|\blead\b|\bseen\b|parent|as (?:on|off|in|found|seen|reported)|observed|#\d{3,4}'
       r'|T-\d{2,4}|Dominica|reported size|measured')
MADE = r'power|planted|simulat|made-up|worlds|tries|draws|chance of'
CELL = r'\d ?%|\b0?\.\d\d|\d+/\d+|\d+ of \d+'

SH4 = (r'\d+(?:\.\d+)?\s?%|(?<![\d.])0?\.\d+\b|\b\d+ (?:of|in|out of) (?:the )?\d+|\bhalf (?:of )?(?:the|all)'
       r'|two thirds|nine (?:in|of|out of) ten|\balways\b|almost (?:always|surely|certain)'
       r'|\bthird of (?:the )?(?:tries|runs|worlds|draws)')
PASS4 = (r'\b(?:hold|holds|held|pass|passes|passed|find|finds|found|detect\w*|sees?|seen|confirm\w*|succe\w+'
         r'|support\w*|reach\w*|repeat\w*|miss|misses|missed|shows?|significant)\b')
CHANCE4 = (r'\b(?:power|powered|probab\w+|chances?|likely|odds of|sure|would|expect\w*|simulat\w+|made-up|worlds'
           r'|tries|resampl\w+|draws|drawn|bootstrap\w*|poisson|binomial)\b')
OLD4 = (r'\bas (?:on|in|off|at|with|before|large|big|strong|seen|found|reported|observed)\b'
        r'|\b(?:development|publish\w*|lead(?:.s)?|lean|parent(?:.s)?|earlier|old'
        r'|first (?:test|set|score|find|look)|observed|discovery|original|previous\w*|same size|this size'
        r'|that size|size of|we saw|was seen|Dominica|on the tags|exploratory)\b|#\d{3,4}|\bT-\d{2,4}')
HEAD5 = (r'^\s*(?:#+\s*|[-*]\s+|\d+\.\s+)?\**_?(?:(?:statistical |planned |blind |expected |approximate |its '
         r'|the )?power|chances?\b|how (?:sure|sharp|strong|well|small|likely|much can)'
         r'|what (?:it|this|the test|we|the plan)[^.]{0,25}(?:can|could|will) (?:see|show|find|miss|detect)'
         r'|can (?:it|we|this)|sensitivity|will it|could it|is it enough|detectab|smallest effect'
         r'|minimum detect|would (?:it|we)|odds of|probability of)')
NUM5 = r'\d ?%|(?<![\d.])0?\.\d|\d+ (?:of|in|out of) \d+|half|third'

U6 = (r'(?:tries|runs|worlds|draws|trials|sets|cases|simulations?|samples|replicates|seas|studies|times|data ?sets'
      r'|nights|repeats|attempts|corpora)')
WORD6 = (r'\b(?:half|thirds?|quarters?|fifths?|tenths?|most|nearly all|almost all|all|few|none|one|two|three|four|five'
         r'|six|seven|eight|nine) (?:of|in|out of) (?:the |all |a |its |these |those |every )?'
         r'(?:\d[\d,]* |two |three |four |five |six |ten |hundred )?'
         rf'(?:simulated |made-up |planted |synthetic |shuffled |such |drawn )?{U6}\b'
         rf'|\bhalf the {U6}\b|\bcoin (?:toss|flip)'
         r'|\b(?:one|two|three|four|nine) (?:in|out of) (?:two|three|four|five|ten)\b'
         r'|\bnearly (?:always|certain|sure)|\bhardly be missed|\bmore often than not|\brarely (?:found|pass)'
         r'|\beven (?:chance|odds)|\b50[/:-]50\b|\bfifty')
MADE6 = (r'\b(?:power\w*|simulat\w+|made-up|made up|worlds|planted|draws?|drawn|resampl\w+|bootstrap\w*'
         r'|chance (?:to|of)|would (?:pass|hold|find|be found|show|miss|say)|verdict would'
         r'|true (?:size|share|rate|effect|slope|ratio|difference))\b')
TRIES6 = rf'\d ?% of (?:the |all |these |such )?(?:\d[\d,]* )?(?:\w+[- ])?{U6}\b'
HEAD6 = r'^\s*(?:#+\s*|[-*]\s+|\d+\.\s+)?\**_?could (?:we|this)\b'

HEAD7 = HEAD + r'|planted|simulated|true (?:size|effect|rate|share|slope)|\bx ?1\b|×'
MADE7 = r'\bpower\b|planted|simulat|made-up|worlds|\btries\b|redrawn|resampl'
CELL7 = r'\d ?%|(?<![\d.])[01]?\.\d\d|\d+/\d+|\d+ of \d+'


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True, errors='replace').stdout


def is_plan(f):
    return f.endswith('.md') and bool(
        re.search(r'plan|prereg|protocol|proposal|design', f.rsplit('/', 1)[-1], re.I)
        or re.search(r'plan[^/]*/README\.md$', f, re.I))


def flat(x):
    return re.sub(r'\s+', ' ', x).strip()


def sentences(para):
    return re.split(r'(?<=[.!?])\s+(?=[A-Z*\[_`0-9])', flat(para))


def tables(text):
    """(line of the header, line after the last row) of every table"""
    L, i = text.splitlines(), 0
    while i < len(L):
        j = i
        while j < len(L) and L[j].lstrip().startswith('|'):
            j += 1
        if j > i:
            yield L, i, j
        i = max(j, i + 1)


def nets(text):
    one, two, three, four, five, six, seven = [], [], [], [], [], [], []
    for para in re.split(r'\n\s*\n|\n(?=\s*[-*|] )', text):
        s = re.split(r'(?<=[.!?:])\s+(?=[A-Z*\[_`0-9])', flat(para))
        hit = [i for i, x in enumerate(s) if any(re.search(p, x, re.I) for p in SHARE) and not re.search(NOT, x)]
        if hit and re.search(NEAR, para, re.I):
            keep = sorted({j for i in hit for j in (i - 1, i, i + 1) if 0 <= j < len(s)})
            one.append(' '.join(s[j] for j in keep))
        for x in s:
            if re.search(SIZE, x, re.I) and re.search(SHARE2, x) and re.search(VERB, x, re.I):
                two.append(x)
        s = sentences(para)
        four += [x for i, x in enumerate(s)
                 if all(re.search(p, x, re.I) for p in (SH4, PASS4, CHANCE4))
                 and re.search(OLD4, ' '.join(s[max(0, i - 1):i + 1]), re.I)]
        six += [' '.join(s[max(0, i - 1):i + 1]) for i, x in enumerate(s)
                if re.search(PASS4, x, re.I)
                and (re.search(TRIES6, x, re.I) or re.search(WORD6, x, re.I) and re.search(MADE6, x, re.I))]
    P = re.split(r'\n\s*\n|\n(?=\s*[-*] )', text)
    for i, para in enumerate(P):
        for head, net in (HEAD5, five), (HEAD6, six):
            if re.search(head, para, re.I):
                x = flat(para)
                if para.lstrip().startswith('#') and len(x) < 140:
                    x += ' ' + ' '.join(map(flat, P[i + 1:i + 4]))
                if re.search(NUM5, x):
                    net.append(x)
    for L, i, j in tables(text):
        before = ' '.join(x for x in L[max(0, i - 4):i] if x.strip())
        if re.search(HEAD, L[i] + ' ' + before[-300:], re.I) and re.search(MADE, before + L[i], re.I):
            three += [r for r in L[i + 2:j] if re.search(ROW, r, re.I) and re.search(CELL, r)]
        before = ' '.join(x for x in L[max(0, i - 6):i] if x.strip())[-500:]
        if re.search(MADE7, before + ' ' + L[i], re.I) and re.search(HEAD7, before[-300:] + ' ' + L[i], re.I):
            seven += [r for r in L[i + 2:j] if re.search(CELL7, r)]
    return one, two, three, four, five, six, seven


def look(a):
    where, commit, f = a
    return (where, f, *nets(git('show', f'{commit}:{f}')))


def plans(line):
    where, commit = line.split()
    if where == 'main':
        names = git('ls-tree', '-r', '--name-only', commit)
    else:
        names = git('diff', '--name-only', '--diff-filter=AM', f'{MAIN}...{commit}', '--', '*.md')
    return [(where, commit, f) for f in names.splitlines() if is_plan(f)]


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    REPO, heads, out = sys.argv[1:]
    lines = [x for x in open(heads).read().splitlines() if x and x[0] != '#']
    MAIN = lines[0].split()[1]
    with ThreadPoolExecutor(12) as ex:
        todo = [p for r in ex.map(plans, lines) for p in r]
        got = list(ex.map(look, todo))
    with open(out, 'w') as w:
        for where, f, *n in got:
            if any(n):
                w.write(json.dumps(dict(where=where, file=f, nets=n)) + '\n')
    for name, side in ('main', lambda x: x == 'main'), ('open pull requests', lambda x: x != 'main'):
        a = [g[2:] for g in got if side(g[0])]
        new = [sum(bool(g[k]) and not any(g[:k]) for g in a) for k in range(7)]
        print(f'{name}: {len(a)} plan files; caught by net 1 {new[0]},', 'then',
              ', '.join(f'{x} more by net {k}' for k, x in enumerate(new[1:], 2)),
              f'({sum(new[:5])} by the first five, {sum(new)} in all)')
    caught = {(w, f) for w, f, *n in got if any(n)}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'promises.csv'), newline='') as f:
        rows = list(csv.DictReader(f))
    lost = [r['id'] for r in rows
            if ('main' if r['sample'] == 'main' else r['pr'], 'experiments/' + r['plan']) not in caught]
    print(f'rows of promises.csv whose plan is caught: {len(rows) - len(lost)} of {len(rows)}', *lost)
