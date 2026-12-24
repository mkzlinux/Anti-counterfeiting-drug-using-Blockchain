import json,sys,os
from lay import *
from multiprocessing import Pool
Q=24 # ticks per crotchet
CAT=[('Rukoko',1,11),('Rukudzo',12,30),('Sondo',31,31),('Mangwanani',32,32),('Manheru',33,34),('Kuparadzana',35,36),('Mwari Baba',37,49),('Kugadzirira kusvika kwake (Advent)',50,50),('Kubarwa kwake',51,62),('Upenyu hwake nebasa rake',63,69),('Kutambudzika kwake',70,81),('Rumuko rwake',82,87),('Mbiri yake',88,96),('Kudzoka kwake',97,99),('Mweya Mutsvene',100,107),('Umwe ari vatatu',108,108),('Kudaidzwa',109,124),('Rupinduko nerusununguko',125,144),('Kuzvipira kuna Kristu',145,166),('Umbowo hweUkristu',167,186),('Upenyu hutsva',187,200),('Kuvimba',201,208),('Zviedzo nemadambudziko',209,217),('Kunamata',218,220),('Kutungamirwa',221,236),('Runyaradzo',237,241),('Rufaro',242,246),('Kutenda',247,251),('Kusimba mubasa',252,257),('Kururama',258,266),('Uchengeti',267,269),('Kushandira vamwe',270,277),('Upenyu husingaperi',278,299),('Chinyorwa Chinoera',300,302),('Chimiro nekunzwana',303,306),('Ukama',307,311),('Kukwadzana kwevatsvene',312,313),('Rufanziso rweuvhangeri',314,325),('Rubhabhatidzo',326,327),('Chirariro ChaTenzi',328,328),('Kugashira nhengo',329,329),('Kupira imba yeChechi',330,330),('Muchato',331,332),('Gore Idzva',333,334),('Kukohwa',335,337),('Musha weChiKristu',338,338),('Chikoro',339,341),('Nyika yedu',342,343),('Ndwiyo dzevana',344,352),('Magumo',353,353)]
def inbox(b,c): return b[0]-1<c[1]<b[2] and b[1]<c[2]<b[3]+1
def boxlist(P):
    o=[]
    for b in P['boxes']:
        cs=[c for c in P['tx'] if inbox(b,c)]
        t=re.sub(r'\s+',' ',''.join(c[0] for c in sorted(cs,key=lambda c:c[1]))).strip(' |"')
        o.append((t,b,{id(c) for c in cs}))
    return o
def region_map(H):
    """(page)->[(y,hymn)] starts"""
    M=collections.defaultdict(list)
    for n,h in sorted(H.items()): M[h['page']].append((h['ty'],n))
    last=None;R={}
    for pg in range(14,414):
        R[pg]=([(-1,last)] if last else [])+sorted(M[pg])
        if M[pg]: last=sorted(M[pg])[-1][1]
    return R
def owner(R,pg,y,slack=6):
    o=None
    for t,n in R[pg]:
        if t-slack<=y:o=n
    return o
CAP=re.compile(r'\s+')
def clean(t): return CAP.sub(' ',t.replace('’',"'").replace('‘',"'").replace('`',"'").replace('“','"').replace('”','"').replace('…','...')).strip()
LOG=[];TUNE=set();VERSE=set()
def texts(H,R):
    for h in H.values(): h['verses']=[];h['tune']='';h['old']=None
    for pg in range(14,414):
        P=PG[pg];B=bands(P);bx=boxlist(P);skip=set().union(*[b[2] for b in bx]) if bx else set()
        free=[]
        for c in P['tx']:
            if id(c) in skip or c[2]<33 or c[3]>13: continue
            insys=any(a-2<=c[2]<=z+3 for k,s,a,z in B)
            if insys: continue
            free.append(c)
        # solfa / soprano lyric rows hugging a system
        keep=[]
        for r in runs(free,9):
            near=any(-24<r['y']-a<0 for k,s,a,z in B);below=any(0<r['y']-z<24 for k,s,a,z in B)
            r['near']=near;r['below']=below;keep.append(r)
        solY=[r['y'] for r in keep if (r['near'] or r['below']) and len(r['ch'])>1 and is_solfa(r['ch'])]
        vb=[(t,b) for t,b,_ in bx if re.fullmatch(r'\d+',t) and not any(a-2<b[1]<z+2 for k,s,a,z in B)]
        vobjs=[]
        for t,b in vb:
            n=owner(R,pg,b[3]);VERSE.update(id(c) for c in P['tx'] if inbox(b,c));v=dict(n=int(t),lines=[],x=b[2],y=b[3],pg=pg);H[n]['verses'].append(v);vobjs.append((v,b,n))
        for r in sorted(keep,key=lambda r:(r['y'],r['x'])):
            t=clean(r['t'])
            n=owner(R,pg,r['y'])
            if r['y']>600 and re.fullmatch(r'\d+',t): continue      # page number
            if r['y']>638 and (t.startswith('*') or r['s']<10):        # word meanings at the foot of the page
                if n: H[n].setdefault('gloss',[]).append(re.sub(r'^\*\s*','',t))
                VERSE.update(id(c) for c in r['ch']);continue
            ti=[ty for ty,m in R[pg] if m==n and ty>0]
            if re.fullmatch(r'\(\s*\d+[a-zA-Z]?\s*\)?',t) and ti: VERSE.update(id(c) for c in r['ch']);H[n]['old']=re.sub(r'\D','',t);continue
            if re.fullmatch(r'(D\. ?[CS]\..*|Fine|FINE)',t): H[n].setdefault('dir',[]).append((pg,round(r['x']),round(r['y']),t));continue
            cand=[(v,b) for v,b,m in vobjs if m==n and b[1]-1<=r['y'] and -4<r['x']-b[2]<30]
            if any(abs(r['y']-y)<2 for y in solY) : continue
            if cand:
                v=max(cand,key=lambda q:q[1][1]);v[0]['lines'].append((r['y'],r['x'],t));VERSE.update(id(c) for c in r['ch']);continue
            if ':' in t or (re.search(r"\w ?- ?\w",t) and (r['near'] or r['below'])) : continue
            if ti and abs(r['y']-ti[-1])<30 and r['x1']>200 or (ti and abs(r['y']-ti[-1])<26):
                TUNE.update(id(c) for c in r['ch']);H[n]['tune']=(H[n]['tune']+' '+t).strip();continue
            if (r['near'] or r['below']): continue # sung text, handled with music
            # page-top continuation of a verse from the previous page
            pv=[v for v in H[n]['verses'] if v['pg']==pg-1] if n else []
            fs=min([a for k,s,a,z in B if owner(R,pg,a)==n],default=999)
            if pv:
                yb=max(l[0] for v in pv for l in v['lines']) if any(v['lines'] for v in pv) else 0
                pv2=[v for v in pv if v['lines'] and v['lines'][-1][0]>540] or pv
                v=min(pv2,key=lambda v:abs(v['x']-r['x']));v['lines'].append((1000+r['y'],r['x'],t));VERSE.update(id(c) for c in r['ch']);continue
            cand=[(v,b) for v,b,m in vobjs if m==n and b[1]-1<=r['y'] and abs(r['x']-b[2])<75]
            if cand and not any(a-2<r['y']<z+2 for k,s,a,z in B):
                v=max(cand,key=lambda q:q[1][1]);v[0]['lines'].append((r['y'],r['x'],t));VERSE.update(id(c) for c in r['ch']);continue
            if t.startswith(('Vamwe','Korasi')) and n: H[n].setdefault('gloss',[]).append(t);continue
            LOG.append((pg+1,n,round(r['x']),round(r['y']),t))
    for h in H.values():
        out=[]
        for v in sorted(h['verses'],key=lambda v:(v['n'],v['pg'],v['y'])):
            L=[]
            for y,x,t in sorted(v['lines']):
                if L and abs(L[-1][0]-y)<2:L[-1][1]+=' '+t
                else:L.append([y,t])
            out.append(dict(n=v['n'],lines=[t for _,t in L]))
        h['verses']=out
if __name__=='__main__':
    H=run();R=region_map(H);texts(H,R)
    print('log',len(LOG));[print(x) for x in LOG[:70]]
    for n,h in H.items():
        ns=[v['n'] for v in h['verses']]
        if ns!=list(range(2,2+len(ns))) or any(len(v['lines'])<2 for v in h['verses']):print('V',n,h['page']+1,ns,[len(v['lines']) for v in h['verses']])
    print([ (n,h['page']+1) for n,h in H.items() if not h['verses']])
    print([(n,h['tune']) for n,h in H.items()][:60]);print('notune',[n for n,h in H.items() if not h['tune']])
    print([(n,h['dir']) for n,h in H.items() if 'dir' in h])
    print(H[5]['verses'],H[6]['verses'])
