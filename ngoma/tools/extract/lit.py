import pymupdf,re,json,collections
d=pymupdf.open('h.pdf')
def cl(t): return t.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\t',' ').replace('\uf0b7','•')
def page(i):
    rows=[]
    allsp=[s for b in d[i].get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
    for s in sorted(allsp,key=lambda s:s['size']<9):
        for _ in (0,):
            for _ in (0,):
                if not s['text'].strip() and not rows: continue
                x0,y0,x1,y1=s['bbox'];by=s['origin'][1]
                if by>615 and re.fullmatch(r'\s*\d+\s*',s['text']): continue
                sup=s['size']<8 and by<600 and 'Arial' not in s['font']
                f=s['font']
                for r in rows:
                    if abs(r['y']-by)<(6.5 if s['size']<9 else 2.2): r['s'].append((x0,x1,s['text'],'B' if 'Bold' in f else '','I' if 'Italic' in f else '',s['size'],f));break
                else: rows.append(dict(y=by,s=[(x0,x1,s['text'],'B' if 'Bold' in f else '','I' if 'Italic' in f else '',s['size'],f)]))
    rows.sort(key=lambda r:r['y'])
    for r in rows:
        r['s'].sort();r['s']=[q for q in r['s']]
        t=[q for q in r['s'] if q[2].strip()]
        r['e']=not t
        if t:r['x']=t[0][0];r['x1']=max(q[1] for q in t);r['sz']=max(q[5] for q in t);r['b']=all(q[3] for q in t);r['i']=all(q[4] for q in t);r['t']=cl(''.join(q[2] for q in r['s'])).strip()
    return rows
if __name__=='__main__':
    for p in(415,416,423,506,508,520):
        print('==',p)
        for r in page(p-1):
            if r['e']: print(round(r['y']),'.');continue
            print(round(r['y']),round(r['x']),round(r['x1']),round(r['sz'],1),'B' if r['b'] else '-','I' if r['i'] else '-',r['s'][0][6][7:],r['t'][:80])
