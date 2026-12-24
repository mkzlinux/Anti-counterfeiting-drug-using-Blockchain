"""classify page text: page header, title, tune, solfa, syllable rows, verses"""
from hymns import *
def runs(chars,gap=6):
    rows=[]
    for c in sorted(chars,key=lambda c:(c[2],c[1])):
        for r in rows:
            if abs(r[0][2]-c[2])<1.2: r.append(c);break
        else: rows.append([c])
    out=[]
    for r in rows:
        r.sort(key=lambda c:c[1]);cur=[]
        for c in r:
            if cur and c[1]-cur[-1][5]>gap: out.append(cur);cur=[]
            cur.append(c)
        out.append(cur)
    res=[]
    for r in out:
        t=''.join(c[0] for c in r)
        if t.strip(): 
            z=[c for c in r if c[0]!=' ']
            res.append(dict(t=t.strip(),x=z[0][1],x1=z[-1][5],y=z[0][2],s=max(c[3] for c in r),f=z[0][4],ch=r))
    return res
def bands(P):
    """system vertical extents"""
    return [(k,s,s[0]['top'],s[-1]['bot']) for k,s in enumerate(systems(P))]
def is_solfa(chars):
    t=''.join(c[0] for c in chars);return sum(c in ':|' for c in t)>=2 and not re.search(r'[bcghjknopquvwyz]',t.lower())
if __name__=='__main__':
    boxes=collections.Counter();rowsn=collections.Counter();ab=[]
    for pg in range(14,414):
        P=PG[pg];B=bands(P)
        for b in P['boxes']:
            t=''.join(c[0] for c in sorted(P['tx'],key=lambda c:c[1]) if b[0]-1<c[1]<b[2] and b[1]<c[2]<b[3]+1)
            ins=[k for k,s,a,z in B if a-2<b[1]<z+2]
            boxes[(re.sub(r'Doh is.*','Doh',t),'in' if ins else 'out')]+=1
        for k,s,a,z in B:
            r=collections.defaultdict(list)
            for c in P['tx']:
                if a-45<c[2]<z+40 and 9.5<c[3]<13 and c[0]!=' ': r[round(c[2]*.8)].append(c)
            bt=0
            for y,cs in sorted(r.items()):
                if is_solfa(cs): continue
                yy=cs[0][2]
                if s[0]['bot']<yy<s[-1]['top']: 
                    if len(cs)>3: bt+=1
                elif a-45<yy<a and len(cs)>3: ab.append((pg+1,k,'above',round(a-yy),''.join(c[0] for c in sorted(cs,key=lambda c:c[1]))[:60]))
                elif z<yy and len(cs)>3 and yy<z+26: ab.append((pg+1,k,'below',round(yy-z),''.join(c[0] for c in sorted(cs,key=lambda c:c[1]))[:60]))
            rowsn[bt]+=1
    print(boxes.most_common());print(rowsn);print(len(ab))
    for x in ab[:200:2]:print(x)
