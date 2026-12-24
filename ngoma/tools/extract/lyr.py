from export import *
import math
PUN=',.;:!?"'
def norm(w): return re.sub(r"[^a-z']","",w.lower()).strip("'")
def vow(w): return len(re.findall(r'[aeiou]',w.lower()))
def vocab(H):
    import pymupdf
    V=collections.Counter()
    for h in H.values():
        for t in [h['title']]+[l for v in h['verses'] for l in v['lines']]:
            for w in t.split(): V[norm(w)]+=2
    d=pymupdf.open('h.pdf')
    for i in list(range(2,11))+list(range(414,534)):
        for w in d[i].get_text().replace('’',"'").split():
            if norm(w): V[norm(w)]+=1
    del V['']
    return V
def syll(chars):
    """-> [(x0,x1,text)], hyphens separately"""
    toks=[];hy=[]
    cs=[];cur=[]
    for c in sorted(chars,key=lambda c:c[1]):
        if any(q[0]==c[0] and abs(q[1]-c[1])<1.2 for q in cs[-3:]) and c[0]!=' ': continue  # text printed twice
        cs.append(c)
    def flush():
        nonlocal cur
        if cur:toks.append([cur[0][1],cur[-1][5],''.join(c[0] for c in cur)]);cur=[]
    for c in cs:
        ch=c[0].replace('’',"'").replace('‘',"'").replace('`',"'")
        if ch in ' _\u00a0*': flush();continue
        if ch in '-–—': flush();hy.append(c[1]);continue
        c=(ch,)+c[1:]
        if cur and (c[1]-cur[-1][5]>.9 or c[6]!=cur[-1][6] and vow(''.join(q[0] for q in cur)) or (cur[-1][0] in PUN and ch.isalpha())): flush()
        cur.append(c)
    flush()
    out=[]
    for t in toks:
        if out and (not re.search(r'\w',t[2]) or (vow(out[-1][2])==0 and not out[-1][2][-1] in PUN and t[0]-out[-1][1]<2)) and t[0]-out[-1][1]<6: out[-1][1]=t[1];out[-1][2]+=t[2]
        else: out.append(t)
    return out,hy
def join_words(sy,hy,V,tot):
    """link[i]=True if syllable i joins i+1"""
    n=len(sy);link=[False]*n;amb=[]
    kind=[]
    for i in range(n-1):
        a,b=sy[i],sy[i+1]
        if a[3]!=b[3]: # across a system break: hyphen printed after the last syllable?
            kind.append('H' if a[4] else ('?' if a[2][-1] not in PUN else 'B'));continue
        if any(a[1]-1.5<h<b[0]+1.5 for h in hy[a[3]]): kind.append('H')
        elif a[2][-1] in PUN: kind.append('B')
        elif b[0]-a[1]>15: kind.append('B')
        else: kind.append('?')
    # dynamic programme over runs
    def ws(w):
        c=V.get(norm(w),0)
        return math.log((c+.0)/tot) if c else -11-1.1*len(norm(w))-(3 if vow(w)<2 else 0)
    best=[0]+[-1e9]*n;prev=[0]*(n+1)
    for j in range(1,n+1):
        w=''
        for i in range(j-1,max(-1,j-9),-1):
            if i<j-1 and kind[i]=='B': break
            w=sy[i][2]+w
            pen=0
            if i>0 and kind[i-1]=='H':
                if norm(w) in V and vow(w)>=2: pen=5   # the book hyphenates across some word gaps
                else: continue
            for q in range(i,j-1):          # joining across a printed gap
                if kind[q]=='?' and sy[q+1][3]==sy[q][3]:
                    g=sy[q+1][0]-sy[q][1]
                    pen+=3.5 if g<=1.6 else 9 if g>6 else 0
            if i>0 and kind[i-1]=='?' and sy[i-1][3]==sy[i][3] and 2.4<sy[i][0]-sy[i-1][1]<=5.2: pen+=2
            if len(w)>11 and norm(w) not in V: pen+=.25*(len(w)-11)**2
            s=best[i]+ws(w)-pen
            if re.search(r"[a-z][A-Z]",w) and norm(w) not in V: s-=4
            if s>best[j]:best[j]=s;prev[j]=i
        if best[j]<-1e8:best[j]=best[j-1]-20;prev[j]=j-1
    j=n
    while j>0:
        i=prev[j]
        for k in range(i,j-1):link[k]=True
        j=i
    return link
def split_lines(words,targets):
    """words: list of (nsyll,endsPunct); returns indices ending each line"""
    n=len(words);cum=[0]
    for w in words:cum.append(cum[-1]+w[0])
    T=len(targets)
    if T and .8<cum[-1]/max(1,sum(targets))<1.25 and n>=T:
        D=[[1e9]*(n+1) for _ in range(T+1)];B=[[0]*(n+1) for _ in range(T+1)];D[0][0]=0
        for a in range(1,T+1):
            for j in range(a,n+1):
                for i in range(a-1,j):
                    c=D[a-1][i]+(cum[j]-cum[i]-targets[a-1])**2-(3 if words[j-1][1] else 0)-(1.0 if j<n and words[j][2] else 0)
                    if c<D[a][j]:D[a][j]=c;B[a][j]=i
        e=[];j=n
        for a in range(T,0,-1):e.append(j);j=B[a][j]
        return e[::-1]
    e=[];s=0
    for i,w in enumerate(words):
        s+=w[0]
        if (w[1] and s>=5) or s>=12: e.append(i+1);s=0
    if not e or e[-1]!=n: e.append(n)
    return e
