from voices import *
import json,re,sys
from voices import HAND
NOTE={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def head(P):
    T=[]
    big=[c for c in P['tx'] if c[3]>18 or (c[3]>12.5 and False)]
    rows=collections.defaultdict(list)
    for c in big: rows[round(c[2])].append(c)
    for y in sorted(rows):
        s=''.join(c[0] for c in sorted(rows[y],key=lambda c:c[1])).strip()
        m=re.match(r'(\d+)\s*\.?\s*(.*)',s)
        if m:T.append(dict(n=int(m[1]),title=re.sub(r'\s+',' ',m[2]).strip(),y=y))
        elif s: print('BIG?',s)
    return T
def run(verbose=False):
    H={};cur=None
    for pg in range(14,414):
        P=PG[pg];SS=systems(P);T=head(P)
        items=[(t['y'],0,t) for t in T]+[(s[0]['top'],1,(k,s)) for k,s in enumerate(SS)]
        for y,kind,o in sorted(items,key=lambda q:q[0]):
            if kind==0: cur=dict(n=o['n'],title=o['title'],page=pg,ty=y,sys=[]);H[o['n']]=cur
            else: cur['sys'].append((pg,o[0],o[1]))
    return H
def music(h):
    """fills h with bars; returns stats"""
    ts=None;alltot=collections.Counter();raw=[]
    doh=None
    for pg,k,s in h['sys']:
        P=PG[pg]
        near=[c for c in P['tx'] if s[0]['top']-32<c[2]<s[0]['top']+6 and c[1]<80 and c[3]<9.5]
        m=re.search(r'Doh is\s*([A-G])([b#]?)',''.join(c[0] for c in sorted(near,key=lambda c:(round(c[2]),c[1]))))
        if m and doh is None:doh=NOTE[m[1]]+{'b':-1,'#':1,'':0}[m[2]];h['key']=m[1]+m[2]
        R,ev,bars=solve(s,P,(s[0]['top']-28,s[-1]['bot']+28))
        a=s[0]['x0'];ms=[]
        dg=collections.defaultdict(list)
        for q in R[0]['digits']:
            dg[q[1]>(s[0]['top']+s[0]['bot'])/2].append((q[0],q[2]))
        sig=[]
        def grp(l):
            g=[]
            for x,v in sorted(l):
                if g and x-g[-1][0]<7: g[-1]=(x,g[-1][1]*10+v)
                else:g.append((x,v))
            return g
        for (x,n),(x2,dn) in zip(grp(dg[False]),grp(dg[True])): sig.append((x,n,dn))
        for b in bars+[s[0]['x1']+5]:
            m=[e for e in ev if a<=e['x']<b]
            for x,n,dn in sig:
                if x<b and x>=a-1 : ts2=(n,dn);ms.append(('ts',ts2)) if (not m or x<min(e['x'] for e in m)) else None
            if m: ms.append(('bar',m,a,b))
            a=b
        late=[(n,dn) for x,n,dn in sig if not any(z==('ts',(n,dn)) for z in ms)]
        for l in late: ms.append(('ts',l))
        raw.append((pg,k,s,R,ms,bars))
    kc=collections.Counter()
    for r in raw:
        k=r[3][0]['ks'].get(False,{});kc[sum(a[0] for a in k.values())]+=1
    sh=kc.most_common(1)[0][0];kd=(7*sh)%12
    if doh!=kd:h['keynote']=(h.get('key'),sh)
    doh=kd;h['key']=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'][kd]
    vote=collections.Counter()
    # sol-fa may name a doh the key signature does not (No. 286): trust the sol-fa when it is unanimous
    h['doh_alt']=None
    # typical bar length per time signature
    cnt=collections.defaultdict(collections.Counter);t0=None
    for r in raw:
        for m in r[4]:
            if m[0]=='ts':t0=m[1]
            else:
                e=[q for q in m[1] if q.get('rest')!=0xb7]
                if e:cnt[t0][tl(e,7.5)[0]]+=1
    t0=None;out=[];carry={}
    st=dict(ok=0,miss=0,cmp=0,odd=[],bars=0,alt=0);h['ts']=None
    for pg,k,s,R,ms,bars in raw:
        ks=[r['ks'].get(False,{}) for r in R];so=solfa_rows(PG[pg],s)
        for m in ms:
            if m[0]=='ts':
                t0=m[1];h['ts']=h['ts'] or t0;continue
            nom=F(4*t0[0],t0[1]) if t0 else F(4)
            mode,c=cnt[t0].most_common(1)[0]
            want=nom if cnt[t0][nom]*2>=c else mode
            ev=m[1];tot,bad,note=fit(ev,want)
            if tot<want:pass
            st['bars']+=1
            if note.startswith('alt'):st['alt']+=1
            if bad or tot not in(want,): st['odd'].append((pg+1,k,str(tot),str(want),bad))
            V=assign(ev,tot);acc=[{},{}];notes=[]
            for v in range(4):
                si=v//2 if len(s)==2 else v
                for e in sorted(V[v],key=lambda e:e['t']):
                    for hd in e['hs']:
                        # accidental: explicit, earlier in bar same step, key signature
                        prev=[q for q in ev if q['s']==si and q['t']<=e['t'] for q in q['hs'] if q['step']==hd['step'] and q['acc'] is not None and q['x']<=hd['x']+1]
                        if hd['acc'] is not None:al=hd['acc']
                        elif prev:al=max(prev,key=lambda q:q['x'])['acc']
                        else:al=ks[si].get(hd['step']%7,(0,))[0]
                        mid=pitch(hd['step'],al)-(12 if R[si]['oct8'] else 0)
                        notes.append(dict(v=v,t=e['t'],d=e['d'],p=mid,x=hd['x'],y=hd['y'],cx=e['x']))
            # sol-fa check
            for n in notes:
                c=[q for q in so.get(n['v'],[]) if abs(q[0]-(n['cx']-1))<6.5]
                if c and doh is not None:
                    q=min(c,key=lambda q:abs(q[0]-n['cx']+1));st['cmp']+=1
                    n['sf']=q[1]
                    if (n['p']-doh)%12==q[1]:st['ok']+=1
                    else: n['bad']=q[1];st.setdefault('mm',[]).append((pg+1,k,n['v'],round(n['cx']),(n['p']-doh)%12,q[1]))
            hand=HAND.get((pg,k,len(out)))
            if hand:
                xs=sorted({(e['t'],e['x']) for e in ev});tot=want;notes=[];t_=[n for n in V]
                cx=sorted({round(e['x']) for e in ev});span=(cx[0],m[3])
                for v,l in enumerate(hand):
                    t=F(0)
                    for dd,p in l:
                        x=span[0]+(span[1]-span[0])*float(t/want);x=min(cx,key=lambda c:abs(c-x))
                        notes.append(dict(v=v,t=t,d=dd,p=p,x=x,y=0,cx=x));t+=dd
            rep=[x[0] for x in R[0]['rep']]
            out.append(dict(pg=pg,k=k,len=tot,want=want,notes=notes,x0=m[2],x1=m[3],
                rs=any(m[2]-1<x<m[2]+14 for x in rep) and any(x>m[2] and x-m[2]<9 for x in rep), re=any(0<m[3]-x<12 for x in rep)))
    if st['cmp'] and st['ok']<.2*st['cmp']:
        off=collections.Counter((m[4]-m[5])%12 for m in st['mm']).most_common(1)[0]
        doh=(doh+off[0])%12;h['key']=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'][doh];st['ok']=off[1]
    h['bars']=out;h['doh']=doh;h['st']=st
    return st
if __name__=='__main__':
    H=run();print(len(H),[n for n in range(1,354) if n not in H],[n for n in H if not H[n]['sys']])
    tot=collections.Counter();w=[]
    for n,h in H.items():
        st=music(h)
        for k in('ok','cmp','bars','alt'):tot[k]+=st[k]
        tot['odd']+=len(st['odd'])
        w.append((st['ok']/max(1,st['cmp']),n,h.get('key'),h['ts'],st['cmp'],st['ok'],len(st['odd']),sum(len(b['notes']) for b in h['bars'])))
        if '-v' in sys.argv and st['odd']:print(n,st['odd'])
    print(tot);w.sort()
    for x in w[:45]:print(x)
    print('hymns >=97%',sum(x[0]>=.97 for x in w))
