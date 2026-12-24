from lit import *
def paras(a,b):
    out=[];blank=True;prev=None
    for p in range(a-1,b):
        first=True
        for r in page(p):
            if r['e']: blank=True;continue
            if r['sz']<7.5: continue            # footnote reference number rows
            fn=r['sz']<10.5
            segs=[]
            for q in r['s']:
                t=cl(q[2]);st=('b' if q[3] else '')+('i' if q[4] else '')
                if q[5]<9 and not fn: t=''.join('⁰¹²³⁴⁵⁶⁷⁸⁹'[int(c)] if c.isdigit() else c for c in t.strip())
                if segs and segs[-1][1]==st: segs[-1][0]+=t
                else: segs.append([t,st])
            t=r['t'];mark=re.match(r'^(\(?[a-zA-Z0-9]{1,3}[.)]|•|\d+\.\d+)',t)
            head=r['sz']>=14 or (r['x']>90 and r['b'] and t.upper()==t and len(t)>3) or (re.match(r'^(NZIYO|RWIYO) ?\d+[a-c]?\b',t) and r['x']>90)
            if head: k='h'
            elif fn:k='fn'
            else:k='p'
            j=prev and prev['k']==k and ((k=='p' and not mark and prev['x1']>374 and (not blank or first) and not re.match(r'^[A-Z ]+:',t)) or (k=='h' and not blank and not mark and r['sz']>=14))
            if j and k=='p' and (r['b']!=prev['b']) and re.match(r'[A-Z]',t) and prev['end']: j=False
            if j:
                if prev['segs'][-1][1]==segs[0][1]: prev['segs'][-1][0]=prev['segs'][-1][0].rstrip()+' '+segs[0][0].lstrip();prev['segs']+=segs[1:]
                else: prev['segs'][-1][0]=prev['segs'][-1][0].rstrip()+' ';prev['segs']+=segs
                prev['x1']=r['x1'];prev['end']=t[-1] in '.!?;:,'
            else:
                prev=dict(k=k,segs=segs,x1=r['x1'],b=r['b'],end=t[-1] in '.!?;:,',ind=r['x']>42,gap=blank);out.append(prev)
            blank=False;first=False
    o=[]
    for q in out:
        s=[[re.sub(r'\s+',' ',t),st] for t,st in q['segs'] if t]
        while len(s)>1 and not s[-1][0].strip(): s.pop()
        if not s: continue
        s[0][0]=s[0][0].lstrip();s[-1][0]=s[-1][0].rstrip()
        o.append(dict(k=q['k'],s=s,**({'in':1} if q['ind'] else {}),**({'g':1} if q['gap'] else {})))
    return o
tx=lambda q:''.join(t for t,_ in q['s'])
TOC=[('Rusando',[('Nhungamiro yeRusando rweSondo',9,10),('Rumano rweChirariro ChaTenzi',415,421)]),
('Rubhabhatidzo neKugashirwa',[('Rubhabhatidzo rwevakuru nevana',422,428),('Kugashirwa kwenhengo dzabva kune mamwe maChechi',429,429),('Kusimbisa nekugashirwa kwenhengo dzizere',430,431),('Kugashirwa kwenhengo dzabva kune imwe mitanha',432,432),('Kusimbisa Chitenderano cheRubhabhatidzo',433,434)]),
('Mapato',[('Kugashirwa kwenhengo dzeRukwadzano rweWadzimai',435,435),('Kugashirwa kwenhengo dzeVabvuwi (MUMC)',436,438),('Kugashirwa kwenhengo dzeUMYF',439,439)]),
('Muchato',[('Rusando rwemuchato',440,445),('Kukomborerwa kwemuchato',446,447),('Kusimbiswa kwemhiko dzemuchato wavapo kare',448,449)]),
('Kugadzwa kweVashandi',[('Vatungamiri veChechi',450,451),('Vaparidzi',452,453),('Vatungamiri veUMYF',454,456),('Vatungamiri veRRW',457,458),('Vatungamiri veMUMC',459,460)]),
('Vashakabvu',[('Kuviga mwana',461,466),('Kuviga nhengo',467,473),('Kucherechedzwa kwevashakabvu nekumisa dombo reguva',474,478)]),
('Kupira Zvinhu',[('Kutangisa hwaro hwezvivako zveChechi',479,482),('Kukomborerwa kwezvivako zveChechi',483,486),('Kukomborera imba',487,487)]),
('Vasandiri',[('Kugadzwa nekugashirwa kweVasandiri (deacons and elders)',488,499),('Kugadzwa nekutumwa kwaSadunhu',500,502)]),
('Zvimwe',[('Chitatu Chemadota (Ash Wednesday)',503,504),('Nyasha',505,506)]),
('Nezvebhuku rino',[('Nhungamiro mukuimba (John Wesley)',11,11),('Nhangarugwaro (Preface)',3,6),('Copyright',2,2)])]
if __name__=='__main__':
    L=[]
    for g,items in TOC: L.append(dict(g=g,items=[dict(t=t,p=a,c=paras(a,b)) for t,a,b in items]))
    ps=[];cur=None
    for q in paras(507,530):
        m=re.match(r'^(NZIYO|RWIYO) ?(\d+\s?[a-cA-C]?)(.*)',tx(q)) if q['k']=='h' else None
        if m: cur=dict(t='Nziyo '+m[2].strip()+(' '+m[3].strip() if m[3].strip() else ''),c=[]);ps.append(cur)
        elif q['k']=='h' and cur and tx(q).upper()==tx(q) and len(tx(q))>3: cur=dict(t=tx(q),c=[]);ps.append(cur)
        elif cur: cur['c'].append(q)
        else: print('pre',tx(q)[:90])
    print(len(ps),[p['t'] for p in ps]);print([ (p['t'],len(p['c'])) for p in ps if len(p['c'])<5 or len(p['c'])>45])
    json.dump(dict(lit=L,ps=ps),open('liturgy.json','w'),ensure_ascii=False,separators=(',',':'))
    for q in L[0]['items'][1]['c'][:16]:print(q)
    print([ (x['t'],len(x['c'])) for g in L for x in g['items']])
    for q in ps[3]['c'][:8]:print(q)
