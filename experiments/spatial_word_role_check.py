import hashlib, io, random, re, sys, zipfile
from collections import defaultdict
from xml.dom import minidom

EXPECTED = 'd6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416'
LEX = {'left','right','straight','up','down','north','south','east','west'}
NS = 'http://nite.sourceforge.net/'

def children(node, local):
    return [n for n in node.getElementsByTagName('*') if (n.localName or n.tagName.split(':')[-1]) == local]

def source(z):
    streams = defaultdict(list)
    for path in sorted(n for n in z.namelist() if '/timed-units/' in n and n.endswith('.xml')):
        doc = minidom.parseString(z.read(path))
        base = path.rsplit('/',1)[1]
        talk, role = base.split('.')[:2]
        group = talk[:4]
        root = doc.documentElement
        elements = [n for n in root.childNodes if n.nodeType == n.ELEMENT_NODE]
        ix = {n.getAttribute('id'): j for j,n in enumerate(elements) if n.hasAttribute('id')}
        moves_path = path.replace('timed-units','moves').replace('.timed-units.xml','.moves.xml')
        mdoc = minidom.parseString(z.read(moves_path))
        labels = defaultdict(set)
        for mv in children(mdoc, 'move'):
            label = mv.getAttribute('label')
            if not label: continue
            for ptr in children(mv, 'child'):
                href = ptr.getAttribute('href')
                match = re.search(r'#id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?$', href)
                if not match: continue
                first,last = match.group(1), match.group(2) or match.group(1)
                if first not in ix or last not in ix: continue
                lo,hi=sorted((ix[first],ix[last]))
                for tid,pos in ix.items():
                    if lo <= pos <= hi: labels[tid].add(label)
        for node in elements:
            if node.tagName.split(':')[-1] != 'tu': continue
            word=node.firstChild.data.casefold() if node.firstChild else ''
            if not re.fullmatch(r"[a-z']+", word) or word not in LEX: continue
            try: start,end=float(node.getAttribute('start')),float(node.getAttribute('end'))
            except ValueError: continue
            if end < start or node.getAttribute('punc')=='true' or node.getAttribute('c') in ('.','CD'): continue
            ls=labels.get(node.getAttribute('id'),set())
            if len(ls)==1: streams[(group,talk,role)].append((start,end,word,next(iter(ls)),ix[node.getAttribute('id')]))
    for k in streams: streams[k].sort(key=lambda r:(r[1],r[0],r[4]))
    return streams

def events_for(streams):
    talks=defaultdict(dict)
    for (group,talk,role),rows in streams.items(): talks[(group,talk)][role]=rows
    ev=[]
    for (group,talk),rs in sorted(talks.items()):
        if set(rs)!={'f','g'}: continue
        for role in ('f','g'):
            own,other=rs[role],rs['g' if role=='f' else 'f']
            for t in own:
                prev=[b for b in own if b[1]<t[0] and b[0]>=t[0]-30]
                if not prev: continue
                b=max(prev,key=lambda x:(x[1],x[0],x[4]))
                cues=[a for a in other if b[1]<a[1]<t[0]]
                if not cues: continue
                a=max(cues,key=lambda x:(x[1],x[0],x[4]))
                if a[2]!=b[2]: ev.append(dict(group=group,dialogue=talk,role=role,move=t[3],cue_move=a[3],target=t[2],partner=a[2],own=b[2]))
    return ev

def evaluate(ev, preserve_role=False, drop_small=False):
    scoring=defaultdict(list)
    for i,e in enumerate(ev): scoring[(e['group'],e['role'],e['move'])].append(i)
    included={i for ids in scoring.values() if len(ids)>=5 for i in ids}
    cells=defaultdict(list)
    for i,e in enumerate(ev):
        if i not in included: continue
        key=(e['dialogue'],e['cue_move'],e['move'])
        if preserve_role: key=(e['dialogue'],e['role'],e['cue_move'],e['move'])
        cells[key].append(i)
    if drop_small:
        cells={k:v for k,v in cells.items() if len(v)>=5}
        included.intersection_update(i for ids in cells.values() for i in ids)
    else: cells={k:v for k,v in cells.items() if len(v)>=2}
    groupmeans={}
    for g in sorted({e['group'] for e in ev}):
        strata=defaultdict(list)
        for i,e in enumerate(ev):
            if i in included and e['group']==g: strata[(e['role'],e['move'])].append(int(e['target']==e['partner'])-int(e['target']==e['own']))
        sm=[sum(v)/len(v) for v in strata.values() if len(v)>=5]
        groupmeans[g]=sum(sm)/len(sm) if sm else None
    good=[x for x in groupmeans.values() if x is not None]
    observed=sum(good)/len(good); rng=random.Random(20261223); exceed=0
    null_scores = []
    for _ in range(999):
        over={}
        for ids in cells.values():
            words=[ev[i]['partner'] for i in ids]; rng.shuffle(words); over.update(zip(ids,words))
        gm=[]
        for g in groupmeans:
            strata=defaultdict(list)
            for i,e in enumerate(ev):
                if i in included and e['group']==g: strata[(e['role'],e['move'])].append(int(e['target']==over.get(i,e['partner']))-int(e['target']==e['own']))
            v=[sum(x)/len(x) for x in strata.values() if len(x)>=5]
            if v: gm.append(sum(v)/len(v))
        shuffled = sum(gm) / len(gm)
        null_scores.append(shuffled)
        exceed += shuffled >= observed - 1e-12
    loo=[(sum(good)-v)/(len(good)-1) for v in good]
    center = sum(null_scores) / len(null_scores)
    sd = (sum((score - center) ** 2 for score in null_scores) / (len(null_scores) - 1)) ** .5
    return included,cells,groupmeans,observed,(1+exceed)/1000,loo,center,sd

def main(path):
    data=open(path,'rb').read()
    if hashlib.sha256(data).hexdigest()!=EXPECTED: raise SystemExit('digest mismatch')
    z=zipfile.ZipFile(io.BytesIO(data)); ev=events_for(source(z))
    included,cells,groupmeans,observed,p,loo,null_mean,null_sd=evaluate(ev)
    _,rolecells,_,role,p_role,_,_,_=evaluate(ev,preserve_role=True)
    _,smallcells,_,small,p_small,_,_,_=evaluate(ev,drop_small=True)
    _,bothcells,_,both,p_both,_,_,_=evaluate(ev,preserve_role=True,drop_small=True)
    good=[x for x in groupmeans.values() if x is not None]
    print('historical primary',len(ev),'included',len(included),'cells',len(cells),'estimate',f'{observed:.6f}','p',p,'positive_groups',sum(v>0 for v in good),'groups',len(good),'loo_range',f'{min(loo):.6f}',f'{max(loo):.6f}')
    print("shuffle_mean", f"{null_mean:.6f}", "shuffle_sample_sd", f"{null_sd:.6f}")
    print('posthoc role',f'{role:.6f}','p',p_role,'cells',len(rolecells))
    print('posthoc small',f'{small:.6f}','p',p_small,'cells',len(smallcells))
    print('posthoc both',f'{both:.6f}','p',p_both,'cells',len(bothcells))
    print('group_index,mean_delta')
    print('\n'.join(f'g{i:02d},{v:.6f}' for i,v in enumerate(groupmeans.values(),1)))

if __name__=='__main__': main(sys.argv[1])
