import pymupdf as fitz,re,collections,json
from fractions import Fraction as F
from music import *
import pickle
PG=pickle.load(open('pages.pkl','rb'))
TITLE=re.compile(r'\s*(\d+)\s*\.')
def lines_of(tx,gap=14):
    """cluster chars into text runs (y, then x gaps)"""
    rows=collections.defaultdict(list)
    for c in tx: rows[round(c[2]*2)/2].append(c)
    out=[]
    for y in sorted(rows):
        cur=[]
        for c in sorted(rows[y],key=lambda c:c[1]):
            if cur and c[1]-cur[-1][5]>gap: out.append(cur);cur=[]
            cur.append(c)
        out.append(cur)
    return out
def systems(P):
    """group staves joined by the thick left bracket line; 2 staves (SA/TB) or 4 (S,A,T,B)"""
    S=staves(P);o=[]
    for v in sorted((v for v in P['vl'] if v[3]>2 and v[0]<36),key=lambda v:v[1]):
        g=[s for s in S if v[1]-1<=s['top'] and s['bot']<=v[2]+1]
        if g:o.append(tuple(g))
    if not o:o=[(S[i],S[i+1]) for i in range(0,len(S)-1,2)]
    return o
def solve(sys,P,limits):
    R=[];ev=[]
    for i,st in enumerate(sys):
        lo=limits[0] if i==0 else (sys[i-1]['bot']+st['top'])/2
        hi=limits[1] if i==len(sys)-1 else (st['bot']+sys[i+1]['top'])/2
        R.append(read_staff(P,st,lo,hi))
    for si,r in enumerate(R):
        for e in r['ev']: e['s']=si;ev.append(e)
    b2=[]
    for x in sorted(set(round(v[0],1) for r in R for v in r['bars'])):
        if not b2 or x-b2[-1]>7:b2.append(x)
        else:b2[-1]=x
    return R,ev,b2
def columns(evs):
    """cluster events by x; return list of lists"""
    cols=[]
    for e in sorted(evs,key=lambda e:e['x']):
        if cols:
            c=cols[-1];dx=e['x']-c[0]['x']
            same=[q for q in c if q['s']==e['s']]
            if dx<3.2 or (dx<7.5 and same and all(q['dir']!=e['dir'] or e['dir']==0 for q in same)) and (e['d']>=F(1,2) or dx<6.0) :
                c.append(e);continue
        cols.append([e])
    return cols
def timeline(evs):
    cols=columns(evs);t=F(0);active=[];out=[]
    for c in cols:
        if out:
            ends=[x for x in active if x>t]
            t=min(ends) if ends else t
        for e in c: e['t']=t;active.append(t+e['d'])
        out.append(t)
    return max(active,default=F(0)),cols
