import json,urllib.request,csv,sys,time
out=sys.argv[1]
D=dict(uk='7ba44a6f-e031-4c43-9c7c-d8de11263558',fr='f6baa711-9c3f-4820-97ce-83fe50744678',nl='66e240a7-ae35-4f59-9ad9-c62687015ed8',be='c504799c-060b-4e4a-b580-a8597350d1b7',nmnh='821cc27a-e3bb-4bc5-ac34-89ada245069d')
S=dict(physeter='Physeter macrocephalus',minke='Balaenoptera acutorostrata',fin='Balaenoptera physalus',sei='Balaenoptera borealis',humpback='Megaptera novaeangliae',kbrev='Kogia breviceps',ksima='Kogia sima',ziphius='Ziphius cavirostris',mbidens='Mesoplodon bidens',hyper='Hyperoodon ampullatus',mmirus='Mesoplodon mirus',meur='Mesoplodon europaeus',mdens='Mesoplodon densirostris',grampus='Grampus griseus',pilot='Globicephala melas')
def get(u):
    for t in range(8):
        try: return json.load(urllib.request.urlopen(u,timeout=40))
        except Exception as e: print('retry',e,flush=True); time.sleep(4)
    raise SystemExit('fail '+u)
F=['gbifID','catalogNumber','species','eventDate','individualCount','decimalLatitude','decimalLongitude','locality','stateProvince','county','countryCode','sex','lifeStage','occurrenceRemarks','basisOfRecord','higherGeography']
key={s:get('https://api.gbif.org/v1/species/match?name='+n.replace(' ','%20')) for s,n in S.items()}
for k in sys.argv[2:]:
    with open(f'{out}/{k}-species.csv','w',newline='') as fh:
        w=csv.writer(fh); w.writerow(F+['q'])
        for s,m in key.items():
            off=n=0
            while True:
                d=get(f"https://api.gbif.org/v1/occurrence/search?datasetKey={D[k]}&taxonKey={m['usageKey']}&limit=300&offset={off}")
                for r in d['results']: w.writerow([r.get(f,'') for f in F]+[s]); n+=1
                off+=300
                if d['endOfRecords']: break
            print(k,s,m['usageKey'],n,d['count'],flush=True)
