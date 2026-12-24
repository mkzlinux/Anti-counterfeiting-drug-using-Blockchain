from lyr import *
def r1(v): return round(v*10)
def prims(P,s,lo,hi,chars):
    """drawing data for one system, coordinates x10, y relative to lo"""
    Y=lambda y:r1(y-lo)
    inn=lambda y0,y1:lo<=y0 and y1<=hi
    L=collections.defaultdict(set)
    for h in P['hl']:
        if inn(h[2],h[2]):
            if len(h)==4:L['a' if h[3]<.6 else 'b'].add(f"M{r1(h[0])} {Y(h[2])}H{r1(h[1])}")
            else: L['a'].add(f"M{r1(h[0])} {Y(h[2])}L{r1(h[1])} {Y(h[4])}")
    for v in P['vl']:
        if inn(v[1],v[2]):L['a' if v[3]<.6 else 'b' if v[3]<1 else 'c'].add(f"M{r1(v[0])} {Y(v[1])}V{Y(v[2])}")
    for b in P['boxes']:
        if inn(b[1],b[3]) and any(b[0]-1<c[1]<b[2] and b[1]<c[2]<b[3]+1 for c in chars): L['a'].add(f"M{r1(b[0])} {Y(b[1])}H{r1(b[2])}V{Y(b[3])}H{r1(b[0])}Z")
    bars=collections.defaultdict(list)
    for f in P['fills']:
        ys=[q[1] for q in f];xs=[q[0] for q in f]
        if not inn(min(ys),max(ys)):continue
        if max(ys)-min(ys)<.8: bars[Y(min(ys)+.24)].append((min(xs),max(xs)))
        else:L['f'].add('M'+'L'.join(f"{r1(x)} {Y(y)}" for x,y in f)+'Z')
    for y,l in bars.items():
        cur=None
        for a,b in sorted(l):
            if cur and a<=cur[1]+.6:cur[1]=max(cur[1],b)
            else:
                if cur:L['a'].add(f"M{r1(cur[0])} {y}H{r1(cur[1])}")
                cur=[a,b]
        L['a'].add(f"M{r1(cur[0])} {y}H{r1(cur[1])}")
    for sl in P['slurs']:
        ys=[q[1] for b in sl for q in b]
        if inn(min(ys),max(ys)):
            p=f"M{r1(sl[0][0][0])} {Y(sl[0][0][1])}"
            for b in sl:p+='C'+' '.join(f"{r1(q[0])} {Y(q[1])}" for q in b[1:])
            L['f'].add(p+'Z')
    g=sorted({(q[1]+(256 if q[0]=='OpusSpecial' else 512 if q[0]=='OpusText' else 0),r1(q[2]),Y(q[3]),round(q[4])) for q in P['gl'] if lo-9<=q[3]<=hi+9})
    G=[]
    for q in g:
        if G and q[0]==G[-1][0] and abs(q[1]-G[-1][1])<=1 and abs(q[2]-G[-1][2])<=1: continue
        G.append(q)
    # which text rows are sol-fa, and for which part
    byy=collections.defaultdict(list)
    for c in chars:
        if 9.5<c[3]<18: byy[round(c[2])].append(c)
    part={}
    for y,cs in byy.items():
        if sum(c[0] in ':|' for c in cs)<3 or not is_solfa(cs): continue
        if len(s)==4: k=[i for i,z in enumerate(s) if z['bot']-3<y<z['bot']+17];k=k[0] if k else None
        elif y<s[0]['top']+4:k=0
        elif y>s[1]['bot']-2:k=3
        elif y<(s[0]['bot']+s[1]['top'])/2:k=1
        else:k=2
        if k is not None:part[y]=k+1
    T=[];cur=None
    for c in sorted(chars,key=lambda c:(c[6],c[1])):
        bold=1 if 'Bold' in c[4] else 0
        if cur and cur['id']==c[6] and abs(cur['y']-c[2])<.3 and c[1]-cur['x1']<.4 and c[3]==cur['s']: cur['t']+=c[0];cur['x1']=c[5]
        else:
            cur=dict(id=c[6],x=c[1],y=c[2],s=c[3],b=bold,t=c[0],x1=c[5]);T.append(cur)
    tx=[]
    for q in T:
        t=q['t'].rstrip()
        if not t: continue
        k=len(t)-len(t.lstrip())
        if k: continue_x=q['x']+k*q['s']*.25
        else: continue_x=q['x']
        tx.append([r1(continue_x),Y(q['y']),r1(q['s']),q['b'],t.strip()]+([part[round(q['y'])]] if round(q['y']) in part else []))
    return dict(h=r1(hi-lo),**{k:''.join(sorted(v)) for k,v in L.items()},g=[list(q[:3])+([q[3]] if q[3]!=17 else []) for q in G],t=tx)
def tick(f):
    v=f*Q;assert v.denominator==1 or True
    return round(v)
DUR={}
def build(args):
    h,V,tot,R=args
    music(h);n=h['n'];sysl=h['sys'];first={}
    # --- bar timeline
    t0=F(0)
    for b in h['bars']:
        b['t0']=t0;t0+=b['len']
    total=t0
    cols=collections.defaultdict(dict)
    si={(pg,k):i for i,(pg,k,s) in enumerate(sysl)}
    for b in h['bars']:
        for q in b['notes']: cols[si[b['pg'],b['k']]].setdefault(b['t0']+q['t'],[]).append(q['cx'])
    cur=[[tick(t),i,r1(min(x))] for i in sorted(cols) for t,x in sorted(cols[i].items())]
    # --- notes with ties
    notes=[]
    for v in range(4):
        L=sorted([(b['t0']+q['t'],q,b) for b in h['bars'] for q in b['notes'] if q['v']==v],key=lambda q:(q[0],-q[1]['p']))
        act=[]
        for t,q,b in L:
            tie=None
            for a in act:
                if a['p']==q['p'] and a['end']==t and a['t']<t:
                    P=PG[b['pg']];same=a['si']==si[b['pg'],b['k']]
                    PA=PG[a['pg']]
                    def hit(sl,x,end): 
                        e=sl[0][3] if end else sl[0][0];return abs(e[0]-x-3)<6.5
                    if same: sl=[s for s in P['slurs'] if hit(s,a['x'],0) and hit(s,q['x'],1) and abs(s[0][0][1]-q['y'])<13]
                    else:
                        sl=[s for s in PA['slurs'] if hit(s,a['x'],0) and s[0][3][0]>385 and abs(s[0][0][1]-a['y'])<13]
                    if sl and 'sf' not in q: tie=a
            if tie: tie['end']=t+q['d'];tie['x']=q['x'];tie['y']=q['y'];tie['si']=si[b['pg'],b['k']];tie['pg']=b['pg'];continue
            a=dict(p=q['p'],t=t,end=t+q['d'],x=q['x'],y=q['y'],si=si[b['pg'],b['k']],pg=b['pg'],v=v);act.append(a);notes.append(a)
            act=[z for z in act if z['end']>=t]
    notes.sort(key=lambda a:(a['t'],a['v']))
    seen=set();N=[]
    for a in notes:
        k=(a['v'],a['t'],a['p'])
        if k in seen: continue
        seen.add(k);N.append([a['v'],tick(a['t']),max(1,tick(a['end']-a['t'])),a['p']])
    # --- repeats -> order
    order=[];st=F(0)
    for b in h['bars']:
        if b['rs'] and b['t0']>st: order.append([st,b['t0'],0]);st=b['t0']
        if b['re']:
            order+= [[st,b['t0']+b['len'],0],[st,b['t0']+b['len'],1]];st=b['t0']+b['len']
    if st<total: order.append([st,total,0])
    # --- score + sung text
    score=[];rowtok=[];HY=[];chorus=None;boxes=[]
    for i,(pg,k,s) in enumerate(sysl):
        P=PG[pg];a,z=s[0]['top'],s[-1]['bot'];B=bands(P)
        above=[q[3] for q in B if q[3]<a];belowq=[q[2] for q in B if q[2]>z]
        lo=max([a-46]+[ (max(above)+a)/2+0 if max(above)+92>a else a-46] if above else [a-46]);hi=min([z+34]+[(min(belowq)+z)/2])if belowq else z+34
        ti=[ty for ty,m in R[pg] if ty>0]
        ch=[]
        bx=boxlist(P)
        for c in P['tx']:
            if c[0]==' ' and False: continue
            if not(lo<=c[2]<=hi) or c[3]>17.9 or id(c) in SKIP or c[2]<33 or c[2]>632: continue
            ch.append(c)
        for t,b,ids in bx:
            if t=='1' or t.startswith('Doh') : continue
        # content extents
        ink=[c[2]-(8 if c[3]>6 else 0) for c in ch]+[c[2]+3 for c in ch]+[a-4,z+4]
        ink+=[y for v in P['slurs'] for q in v for (_,y) in q if a-30<y<z+30]+[v[1] for v in P['vl'] if a-30<v[1] and v[2]<z+30]+[v[2] for v in P['vl'] if a-30<v[1] and v[2]<z+30]
        L0,H0=max(lo-6,min(ink)-3),min(hi+6,max(ink)+3)
        pr=prims(P,s,L0,H0,ch);score.append(pr)
        for t,b,ids in bx:
            if re.match(r'(?i)choru',t) and L0-2<b[1]<a and chorus is None:
                c=[(tk,x) for tk,q,x in cur if q==i and x>=r1(b[0])-45]
                if c: chorus=min(c)[0]
            if re.match(r'(?i)choru',t) and a<b[1]<z: h['chrow']=1
        rows=collections.defaultdict(list)
        rr=[]
        for c in sorted([c for c in ch if 9.5<c[3]<13 and 'Bold' not in c[4]],key=lambda c:c[2]):
            if any(id(c) in ids for t,b,ids in bx): continue
            if rr and c[2]-rr[-1][0][2]<1.6: rr[-1].append(c)
            else: rr.append([c])
        mid=[];oth=[]
        for r in rr:
            if is_solfa(r) or sum(c[0] in ':|' for c in r)>=3: continue
            if sum(c[0].isalpha() for c in r)<2: continue
            y=r[0][2]
            if s[0]['bot']-1<y<s[-1]['top']+1: mid.append(r)
            elif y<a or y>z: oth.append(r)
        rowtok.append((mid,oth))
    ctk=[[(q[0],q[2]/10) for q in cur if q[1]==i] for i in range(len(sysl))]
    def toks(i,r):
        sy,hy=syll(r);C=ctk[i];out=[];last=-1
        for t in sy:
            if not C: continue
            cx=(t[0]+t[1])/2-2.8;lx=t[0]
            c=min(C,key=lambda q:min(abs(q[1]-cx),abs(q[1]-lx)*1.1))
            if c[0]<=last:
                nx=[q for q in C if q[0]>last];c=nx[0] if nx and nx[0][1]-cx<14 else (last,0)
            last=c[0];x1=t[1]
            out.append([t[0],t[1],t[2],i,False,c[0]])
        if out: out[-1][4]=any(h>out[-1][1]-1 for h in hy)
        return out,hy
    def text_of(pick):
        S=[];HYs={}
        for i,(mid,oth) in enumerate(rowtok):
            r=pick(i,mid,oth)
            if not r: HYs[i]=[];continue
            o,hy=toks(i,r);S+=o;HYs[i]=hy
        if not S: return []
        ln=join_words(S,HYs,V,tot)
        return [[s[5],s[2],1 if l else 0] for s,l in zip(S,ln)]
    rep_t=[(o[0],o[1]) for o in order if o[2]==1]
    def inrep(tk): return any(a*Q<=tk<b*Q for a,b in rep_t)
    r0=text_of(lambda i,m,o:m[0] if m else (o[0] if o else None))
    r1_=[q for q in text_of(lambda i,m,o:m[1] if len(m)>1 else None)]
    p2=[q for q in r1_ if inrep(q[0])];ec=[q for q in r1_ if not inrep(q[0])]
    tg=[sum(max(1,vow(w)) for w in l.split()) for l in h['verses'][0]['lines']] if h['verses'] else []
    def words(tk):
        W=[];c=[]
        for q in tk:
            c.append(q)
            if not q[2]:W.append(c);c=[]
        if c:c[-1][2]=0;W.append(c)
        return W
    def lines(tk,targets):
        W=words(tk)
        if not W: return []
        e=split_lines([(sum(max(1,vow(q[1])) for q in w),w[-1][1][-1] in PUN,w[0][1][:1].isupper()) for w in W],targets)
        o=[];a=0
        for b in e:
            if b>a:o.append([q for w in W[a:b] for q in w])
            a=b
        return o
    lyr=[]
    if chorus is not None and chorus>0:
        v0=[q for q in r0 if q[0]<chorus];c0=[q for q in r0 if q[0]>=chorus];
        vp=[q for q in p2 if q[0]<chorus];cp=[q for q in p2 if q[0]>=chorus]
    else: v0,c0,vp,cp=r0,[],p2,[]
    # pass-2 text belongs right after its repeated section
    if vp:
        a,b=[(a*Q,b*Q) for a,b in rep_t if a*Q<=vp[0][0]<b*Q][0]
        pre=[q for q in v0 if q[0]<b];post=[q for q in v0 if q[0]>=b]
        seq=[(q,0) for q in pre]+[(q,1) for q in vp]+[(q,0) for q in post]
    else: seq=[(q,0) for q in v0]
    flat=[q for q,_ in seq];ps={id(q):p for q,p in seq}
    for l in lines(flat,tg): lyr.append(dict(s='c' if h.get('chrow') and ps[id(l[0])] else 'v',p=ps[id(l[0])],w=l))
    for l in lines(c0,[]): lyr.append(dict(s='c',p=0,w=l))
    for l in lines(cp,[]): lyr.append(dict(s='c',p=1,w=l))
    ech=lines(ec,[])
    cat=next(c for c,a,b in CAT if a<=n<=b)
    ts=h['ts'] or (4,4)
    st=h['st']
    return dict(n=n,old=h['old'],title=h['title'].rstrip(' .'),tune=h['tune'],cat=cat,key=h['key'],doh=h['doh'] if st['ok']==0 or True else 0,ts=list(ts),page=h['page']+1,
        len=tick(total),notes=N,bars=[tick(b['t0']) for b in h['bars']],order=[[tick(a),tick(b),p] for a,b,p in order],
        cur=cur,score=score,lyr=lyr,echo=[' '.join(''.join(q[1] for q in w) for w in words(l)) for l in ech],verses=h['verses'],gloss=h.get('gloss',[]),chorus=chorus,rows=max(len(m) for m,_ in rowtok))
SKIP=set()
def _w(c): return work(c)
if __name__=='__main__':
    H=run();R=region_map(H);texts(H,R)
    # characters that are not part of any score
    for pg in range(14,414):
        P=PG[pg];B=bands(P)
    SKIP|=TUNE|VERSE
    V=vocab(H);tot=sum(V.values())
    ks=sorted(H)
    build_args=[(H[n],V,tot,R) for n in ks]
    out=[]
    import os
    for a in build_args: pass
    def work(c):
        return [build(build_args[i]) for i in c]
    import multiprocessing as mp
    ctx=mp.get_context('fork')
    globals()['work']=work
    with ctx.Pool(4) as p: res=p.map(_w,[range(k,len(ks),4) for k in range(4)])
    out=sorted([h for r in res for h in r],key=lambda h:h['n'])
    json.dump(out,open('ngoma.json','w'),ensure_ascii=False,separators=(',',':'))
    print(len(out),os.path.getsize('ngoma.json')/1e6)
