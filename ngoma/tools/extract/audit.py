import pymupdf,json,re,collections
d=pymupdf.open('h.pdf')
key=lambda t:collections.Counter(c.lower() for c in t if c.isalpha() and ord(c)<0x250)
J=json.load(open('ngoma.json'));own=collections.Counter();tot=lost=0;rows=[]
# hymns: letters printed on pages 15-414 vs letters held by the app
A=collections.Counter();B=collections.Counter()
for i in range(14,414):
    for b in d[i].get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            for s in l['spans']:
                if 'Opus' not in s['font'] and s['origin'][1]>33: A+=key(s['text'])
for h in J:
    B+=key(h['title']+h['tune']+''.join(t[4] for s in h['score'] for t in s['t'])+''.join(x for v in h['verses'] for x in v['lines'])+''.join(h['gloss']))
print('hymn pages: printed',sum(A.values()),'held',sum(B.values()),'missing',sum((A-B).values()),'extra',sum((B-A).values()))
L=json.load(open('liturgy.json'))
T=' '.join(''.join(t for t,_ in q['s']) for g in L['lit'] for x in g['items'] for q in x['c'])+' '+' '.join(x['t']+' '+' '.join(''.join(t for t,_ in q['s']) for q in x['c']) for x in L['ps'])
P=' '.join(d[i].get_text() for i in list(range(1,6))+[8,9,10]+list(range(414,530)))
w=lambda t:collections.Counter(re.findall(r"[a-z]+",t.lower()))
a,b=w(P),w(T);print('service/reading words: printed',sum(a.values()),'missing',sum((a-b).values()),(a-b).most_common(25))
# music: every notehead position in the PDF accounted for in the engraving
import sys;sys.path.insert(0,'.')
from build import PG
from hymns import *
n=sum(len({(round(q[2]),round(q[3])) for q in PG[p]['gl'] if q[0]=='Opus' and q[1] in(0xcf,0xfa,0x77)}) for p in PG)
m=sum(len({(round(g[1]/10),g[2]//10) for g in s['g'] if g[0] in(0xcf,0xfa,0x77)}) for h in J for s in h['score'])
print('noteheads: printed',n,'drawn',m,'| sounded notes',sum(len(h['notes']) for h in J))
print('hymns with notes',sum(bool(h['notes']) for h in J),'with words',sum(bool(h['lyr']) for h in J),[h['n'] for h in J if not h['lyr']])
