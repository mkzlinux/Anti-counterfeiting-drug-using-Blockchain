"""measures -> SATB notes, plus tonic sol-fa cross-check"""
import itertools,collections
from fractions import Fraction as F
from build import *
def cols_tol(evs,tol):
    cols=[]
    for e in sorted(evs,key=lambda e:e['x']):
        if cols:
            c=cols[-1];dx=e['x']-c[0]['x'];same=[q for q in c if q['s']==e['s']]
            if dx<3.2 or (4.7<dx<6.3 and any(q['dir']==e['dir'] and q['d']==e['d'] and q['hs'] and e['hs'] and abs(q['hs'][0]['step']-e['hs'][0]['step'])==1 for q in same)) or (dx<tol and not any(q['dir']==e['dir']!=0 and not q.get('mixed') for q in same)): c.append(e);continue
        cols.append([e])
    return cols
def tl(evs,tol):
    cols=cols_tol(evs,tol);t=F(0);act=[];n=0;starts=[]
    for c in cols:
        if starts:
            ends=[x for x in act if x>t];t=min(ends) if ends else t+F(1,2)
        for e in c:e['t']=t;act.append(t+e['d'])
        starts.append(t)
    tot=max(act,default=F(0));S=set(starts)|{tot}
    bad=sum(1 for a in act if a not in S)
    if len(starts)!=len(set(starts)):bad+=5
    # overlap: same staff+direction voice must not overlap
    for s in(0,1,2,3):
        for dr in(1,-1):
            v=sorted([e for e in evs if e['s']==s and e['dir']==dr],key=lambda e:e['t'])
            for a,b in zip(v,v[1:]):
                if a['t']<b['t']<a['t']+a['d'] and not a.get('mixed'): bad+=1
    return tot,bad
def patch(evs,where):
    """two collided bars read by hand from the page (beats, midi) per voice"""
    if where not in HAND: return False
    return HAND[where]
T3=F(1,3)
HAND={(69,1,9):[[(1,67),(1,72),(1,64),(1,62)],[(1,64),(F(1,2),60),(F(1,2),62),(1,60),(1,59)],[(1,60),(F(1,2),55),(F(1,2),57),(F(3,2),55),(F(1,2),53)],[(1,52),(F(1,2),52),(F(1,2),53),(1,55),(1,43)]],
 (123,3,14):[[(T3,72),(T3,68),(T3,65),(1,63),(1,60)],[(2*T3,61),(T3,61),(1,60),(1,56)],[(2*T3,53),(T3,56),(1,56),(1,56)],[(2*T3,49),(T3,49),(1,44),(1,44)]]}
def fit(evs,want):
    """choose tolerance / dot readings so the bar is self-consistent and (if possible) `want` beats long"""
    big=[e for e in evs if e.get('rest')==0xb7]
    evs=[e for e in evs if e.get('rest')!=0xb7]
    for e in big:e['t']=F(0)
    if not evs: return want,0,'rest'
    best=None
    base=[e['d'] for e in evs]
    def attempt(cost,note):
        nonlocal best
        for i,tol in enumerate((7.5,6,9,4.5,11)):
            tot,bad=tl(evs,tol)
            sc=(0 if tot==want else 3)+bad*2+cost+i*.1
            if best is None or sc<best[0]: best=(sc,tol,[e['d'] for e in evs],tot,bad,note)
    attempt(0,'')
    if best[0]>=1:
        def alts(e):
            d=e['d'];o=[]
            if d.numerator%3==0:o.append(d*F(2,3))
            else:o.append(d*F(3,2))
            if d<=1:o+= [d*2,d/2]
            return o
        for i,e in enumerate(evs):
            for a in alts(e):
                e['d']=a;attempt(1.2,'alt');e['d']=base[i]
        if best[0]>=2.5 and len(evs)<=22:
            for (i,e),(j,f) in itertools.combinations(enumerate(evs),2):
                for a in alts(e)[:1]:
                    for b in alts(f)[:1]:
                        e['d']=a;f['d']=b;attempt(2.2,'alt2')
                e['d']=base[i];f['d']=base[j]
    for e,x in zip(evs,best[2]):e['d']=x
    tl(evs,best[1])
    return best[3],best[4],best[5]
def assign(evs,tot):
    """-> dict voice index 0..3 -> list of (t,d,[heads],x) ; heads empty for rest"""
    V={0:[],1:[],2:[],3:[]}
    if any(e['s']>1 for e in evs):
        for e in evs: V[e['s']].append(dict(t=e['t'],d=e['d'],hs=e['hs'],x=e['x']))
        return V
    for s in(0,1):
        E=[e for e in evs if e['s']==s];busy=[F(-1),F(-1)]
        for t in sorted({e['t'] for e in E}):
            here=[e for e in E if e['t']==t];notes=[e for e in here if e['hs']];rests=[e for e in here if not e['hs']]
            up=[];lo=[]
            if len(notes)==1:
                e=notes[0];hs=sorted(e['hs'],key=lambda h:-h['step'])
                if len(hs)>=2 and not rests and max(busy)<=t: up=[(e,hs[:1])] if len(hs)==2 else [(e,hs[:-1])];lo=[(e,hs[-1:])]
                elif busy[0]>t and busy[1]<=t: lo=[(e,hs)]
                elif busy[1]>t and busy[0]<=t: up=[(e,hs)]
                elif rests:
                    top=min(h['y'] for h in hs);ry=rests[0]['y']
                    if ry<top: lo=[(e,hs)]
                    else: up=[(e,hs)]
                    if len(rests)>1: up=[(e,hs)]
                elif len(hs)>=2: up=[(e,hs[:1])];lo=[(e,hs[1:])]
                else: up=[(e,hs)];lo=[(e,hs)]
            elif len(notes)>=2:
                notes.sort(key=lambda e:(-e['dir'],-max(h['step'] for h in e['hs'])))
                up=[(notes[0],notes[0]['hs'])]
                for e in notes[1:]:
                    (up if e['dir']==1 and notes[-1]['dir']==-1 else lo).append((e,e['hs']))
            else:
                for e in rests: up=[(e,[])];lo=[(e,[])]
            for k,L in((0,up),(1,lo)):
                for e,hs in L:
                    if busy[k]>t and not hs: continue
                    V[2*s+k].append(dict(t=t,d=e['d'],hs=hs,x=e['x']));busy[k]=max(busy[k],t+e['d'])
    return V
SOL={'d':0,'r':2,'m':4,'f':5,'s':7,'l':9,'t':11}
def solfa_rows(P,sys_):
    t,b=sys_[0],sys_[-1];rows=collections.defaultdict(list)
    for c in P['tx']:
        if t['top']-30<c[2]<b['bot']+30 and 9.5<c[3]<18: rows[round(c[2])].append(c)
    # merge adjacent baselines
    ys=sorted(rows);cand=[]
    for y in ys:
        s=[c for c in rows[y]];n=sum(1 for c in s if c[0] in ':|');l=sum(1 for c in s if c[0].isalpha())
        if n>=3 and n>=l*.35: cand.append((y,s))
    out={}
    for y,s in cand:
        if len(sys_)==4:
            k=[i for i,z in enumerate(sys_) if z['bot']-3<y<z['bot']+17]
            if not k: continue
            k=k[0]
        elif y<t['top']+4:k=0
        elif y>b['bot']-2:k=3
        elif t['bot']-4<y<(t['bot']+b['top'])/2-0:k=1
        elif (t['bot']+b['top'])/2<=y<b['top']+6:k=2
        else: continue
        out.setdefault(k,[]).extend(s)
    res={}
    for k,s in out.items():
        s=sorted([c for c in s if c[0]!=' '],key=lambda c:c[1]);tk=[];i=0
        while i<len(s):
            c=s[i]
            if c[0].lower() in SOL:
                v=SOL[c[0].lower()];x=c[1]
                if i+1<len(s) and s[i+1][0] in 'eai' and s[i+1][1]-c[1]<7:
                    v+={'e':1,'i':1,'a':-1}[s[i+1][0]];i+=1
                tk.append((x,v%12))
            i+=1
        res[k]=tk
    return res
