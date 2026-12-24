"""Read notes from the vector staff notation of one PDF page."""
import collections
from fractions import Fraction as F
W={0xcf:5.7,0xfa:5.7,0x77:7.2}
BASE={0xcf:F(1),0xfa:F(2),0x77:F(4)}
REST={0xce:F(1),0xee:F(2),0xb7:F(4),0xe4:F(1,2)}
SP=4.25
def load(p):
    gl=[];tx=[];sid=[0]
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                sid[0]+=1
                for ch in s['chars']:
                    x,y=ch['origin'];c=ord(ch['c'])
                    if s['font'].split('+')[-1] in('Opus','OpusSpecial','OpusText'):
                        gl.append((s['font'].split('+')[-1],c&0xff,x,y,s['size']))
                    else: tx.append((ch['c'],x,y,s['size'],s['font'].split('+')[-1],ch['bbox'][2],sid[0]))
    hl=[];vl=[];fills=[];slurs=[];boxes=[]
    for g in p.get_drawings():
        w=round(g.get('width') or 0,2);it=g['items'];r=g['rect']
        if g['type']=='s' and it[0][0]=='l' and len(it)==1:
            a,b=it[0][1:]
            if abs(a.y-b.y)<.05: hl.append((min(a.x,b.x),max(a.x,b.x),a.y,w))
            elif abs(a.x-b.x)<.05: vl.append((a.x,min(a.y,b.y),max(a.y,b.y),w))
            else: hl.append((a.x,b.x,a.y,w,b.y))
        elif g['type']=='s' and it[0][0]=='re': boxes.append(tuple(r))
        elif g['type']=='s' and it[0][0]=='c': pass
        elif g['type']=='f':
            if it[0][0]=="c": slurs.append([tuple((q.x,q.y) for q in i[1:]) for i in it])
            elif it[0][0]=='re': fills.append([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1)])
            elif it[0][0]=='l': fills.append([(i[1].x,i[1].y) for i in it])
    return dict(gl=gl,tx=tx,hl=hl,vl=vl,fills=fills,slurs=slurs,boxes=boxes)
def staves(P):
    L=collections.defaultdict(list)
    for h in P['hl']:
        if len(h)==4 and abs(h[3]-.42)<.03 and h[1]-h[0]>40: L[round(h[2],1)].append(h)
    ys=sorted(L);out=[];i=0
    while i+4<len(ys):
        g=ys[i:i+5]
        if all(abs(g[k+1]-g[k]-SP)<.25 for k in range(4)):
            out.append(dict(top=g[0],bot=g[4],x0=min(h[0] for h in L[g[0]]),x1=max(h[1] for h in L[g[0]])));i+=5
        else:i+=1
    return out
def yat(poly,x):
    """y-range of a polygon at x, or None."""
    ys=[];n=len(poly)
    for i in range(n):
        (x1,y1),(x2,y2)=poly[i],poly[(i+1)%n]
        if abs(x1-x2)<.01:
            if abs(x-x1)<.01: ys+=[y1,y2]
        elif min(x1,x2)<=x<=max(x1,x2): ys.append(y1+(y2-y1)*(x-x1)/(x2-x1))
    return (min(ys),max(ys)) if ys else None
DIA=[0,2,4,5,7,9,11]
def pitch(step,alt): # step 0 = C4 diatonic index
    return 60+12*(step//7)+DIA[step%7]+alt
def read_staff(P,st,lo,hi):
    """events within [lo,hi] y window belonging to staff st"""
    g=[q for q in P['gl'] if lo<=q[3]<hi]
    clef='G' if any(q[1]==0x26 and q[0]=='Opus' and st['top']-2<q[3]<st['bot']+2 for q in g) else 'F'
    base=2 if clef=='G' else -10 # bottom line E4 / G2
    oct8=any(q[0]=='OpusSpecial' and q[1]==0xdc for q in g)
    step=lambda y: base+round((st['bot']-y)/(SP/2))
    heads=[dict(c=q[1],x=q[2],y=q[3]) for q in g if q[0]=='Opus' and q[1] in BASE]
    clefx=min([q[2] for q in g if q[1] in(0x26,0x3f)],default=st['x0'])
    firstbar=[]
    acc=[(q[2],q[3],{0x23:1,0x62:-1,0x6e:0}[q[1]]) for q in g if q[0]=='Opus' and q[1] in(0x23,0x62,0x6e)]
    bars=sorted({round(v[0],1):v for v in P['vl'] if v[3]>=.6 and abs(v[1]-st['top'])<1 and abs(v[2]-st['bot'])<1}.values())
    digits=[(q[2],q[3],q[1]-0x30) for q in g if q[0]=='Opus' and 0x30<=q[1]<=0x39 and q[1]!=0x3f and st['top']-1<q[3]<st['bot']+3]
    xs0=min([h['x'] for h in heads]+[q[2] for q in g if q[0]=='Opus' and q[1] in REST],default=0)
    # accidentals belong to a head if one follows within 14pt on same step; otherwise key signature
    ks={};na=[]
    kx=clefx+14.9;kn=0;acc=sorted(acc);kset=set()
    for q in acc:
        if q[2]!=0 and abs(q[0]-(kx+4.8*kn))<1.6: ks.setdefault(False,{})[step(q[1])%7]=(q[2],q[0]);kset.add(q);kn+=1
    for q in acc:
        if q in kset: continue
        x,y,a=q
        h=[q for q in heads if abs(q['y']-y)<1.2 and 0<q['x']-x<13]
        if h: na.append((x,y,a,h))
        else: ks.setdefault(x>clefx+40,{})
        if not h: ks[x>clefx+40][step(y)%7]=(a,x)
    for h in heads:
        h['step']=step(h['y']);h['acc']=None
        for x,y,a,hs in na:
            if h in hs and h['x']-x==min(h['x']-z[0] for z in na if h in z[3]): h['acc']=a
    stems=[]
    for v in P['vl']:
        if not (abs(v[3]-.42)<.05 or v[3]<.6): continue
        if v[2]-v[1]<5: continue
        hs=[]
        for h in heads:
            w=W[h['c']]
            if h['c']!=0x77 and v[1]-1.8<=h['y']<=v[2]+1.8 and (abs(v[0]-h['x'])<.55 or abs(v[0]-h['x']-w)<.55): hs.append(h)
        if hs: stems.append(dict(x=v[0],y0=v[1],y1=v[2],hs=hs))
    # merge duplicate/overlapping collinear stems of the same chord
    m=[]
    for s in sorted(stems,key=lambda s:(s['x'],s['y0'])):
        for t in m:
            if abs(t['x']-s['x'])<.3 and s['y0']<=t['y1']+.5:
                t['y0']=min(t['y0'],s['y0']);t['y1']=max(t['y1'],s['y1']);t['hs']+=[h for h in s['hs'] if h not in t['hs']];break
        else:m.append(s)
    stems=m
    beams=[f for f in P['fills'] if max(q[1] for q in f)-min(q[1] for q in f)>1.2 and max(q[0] for q in f)-min(q[0] for q in f)>2]
    flags=[(q[1],q[2],q[3]) for q in g if q[0]=='Opus' and q[1] in(0x6a,0x4a)]
    dots=[(q[2],q[3]) for q in g if q[0]=='OpusSpecial' and q[1]==0xaa]
    bx=[v[0] for v in P['vl'] if v[3]>1.5]
    rep=[d for d in dots if any(abs(d[0]-b)<8 for b in bx) and any(abs(e[0]-d[0])<.5 and abs(abs(e[1]-d[1])-SP)<.4 for e in dots) and st['top']+4<d[1]<st['bot']-4]
    dots=[d for d in dots if d not in rep]
    ev=[];used=set()
    for s in stems:
        ym=sum(h['y'] for h in s['hs'])/len(s['hs'])
        lo_=min(h['y'] for h in s['hs']);hi_=max(h['y'] for h in s['hs'])
        up=(lo_-s['y0'])>(s['y1']-hi_)
        s['up']=up;end=s['y0'] if up else s['y1']
        fl={0 for f in flags if abs(f[1]-s['x'])<1 and ((f[0]==0x6a)==up) and abs(f[2]-end)<14}
        nb=set()
        for f in beams:
            for dx in(0,-.6,.6):
                r=yat(f,s['x']+dx)
                if r:
                    if s['y0']-2<=(r[0]+r[1])/2<=s['y1']+2 and abs((r[0]+r[1])/2-end)<11: nb.add(round((r[0]+r[1])/2/1.2))
                    break
        nb=len(cl(sorted(nb)))
        s['n']=max(len(cl(sorted(fl),3)),nb)
    # a head coincident with another (unison) and matched by two stems: split
    for s in stems:
        ks_=collections.defaultdict(list)
        for h in s['hs']: ks_[(round(h['x'],0),round(h['y'],0),h['c'])].append(h)
        s['hs']=[v[0] for v in ks_.values()]
    # head matched by two different same-direction stems: keep correct side
    for s in stems:
        s['hx']=s['x']-5.7 if s['up'] else s['x']
        for h in s['hs']: used.add(id(h))
    def dotted(hs):
        return any(any(1<d[0]-h['x']-W[h['c']]<9 and abs(d[1]-h['y'])<2.6 for d in dots) for h in hs)
    for s in stems:
        for c in(0xfa,0xcf):
            hs=[h for h in s['hs'] if h['c']==c]
            if not hs: continue
            d=BASE[c]
            if c==0xcf: d=d/2**s['n']
            dd=[h for h in hs if dotted([h])]
            # one stem carrying a dotted and an undotted note: split
            groups=[hs] if len(dd) in(0,len(hs)) else [dd,[h for h in hs if h not in dd]]
            for q in groups:
                ev.append(dict(x=s['hx'],d=d*F(3,2) if q[0] in dd else d,dir=1 if s['up'] else -1,hs=q,stem=s,mixed=len(hs)<len(s['hs']) or len(groups)>1))
    wh=collections.defaultdict(list)
    seen=set()
    pos={(round(h['x']),round(h['y'])) for h in heads if id(h) in used}
    for h in heads:
        if id(h) in used or (round(h['x']),round(h['y'])) in pos: continue
        k=(round(h['x']),round(h['y']))
        if k in seen: continue
        seen.add(k);wh[(round(h['x']/3),h['c'])].append(h)
    for (k,c),hs in wh.items():
        d=BASE[c]
        if dotted(hs): d*=F(3,2)
        ev.append(dict(x=min(h['x'] for h in hs),d=d,dir=0,hs=hs,orphan=c!=0x77))
    # triplets
    for q in g:
        if q[0]=='OpusText' and q[1]==0x33:
            br=[h for h in P['hl'] if abs(h[2]-q[3])<5.5 and h[1]-h[0]<60 and (abs(h[1]-q[2])<9 or abs(h[0]-q[2])<12)]
            a,b=(min(h[0] for h in br),max(h[1] for h in br)) if br else (q[2]-19,q[2]+19)
            acc_=F(0);lx=None;ld=F(0)
            for e in sorted(ev,key=lambda e:e['x']):
                if not(a-4<=e['x']+2 and e['x']+2<=b+2): continue
                if lx is None or e['x']-lx>4:
                    if acc_>=F(3,2): break
                    acc_+=e['d'];lx=e['x']
                e['d']=e['d']*F(2,3);e['trip']=1
    seen=set()
    for q in g:
        if q[0]=='Opus' and q[1] in REST:
            k=(round(q[2]),round(q[3]))
            if k in seen: continue
            seen.add(k)
            d=REST[q[1]]
            if any(0<z[0]-q[2]<11 and abs(z[1]-q[3])<4.5 for z in dots): d*=F(3,2)
            mid=(st['top']+st['bot'])/2
            ev.append(dict(x=q[2],d=d,dir=0,hs=[],rest=q[1],y=q[3]))
    return dict(clef=clef,oct8=oct8,ks=ks,ev=ev,bars=bars,digits=digits,rep=rep,trip=[q for q in g if q[0]=='OpusText' and q[1]==0x33])
def cl(v,t=1):
    o=[]
    for x in v:
        if not o or x-o[-1]>t:o.append(x)
        
    return o
