"""Write the app's data files (public/data) from ngoma.json + liturgy.json"""
import json,sys,os,re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
src,out,font=sys.argv[1:4]
J=json.load(open(f'{src}/ngoma.json'));L=json.load(open(f'{src}/liturgy.json'))
os.makedirs(f'{out}/hymns',exist_ok=True)
MAP={0x26:0xE050,0x3f:0xE062,0x23:0xE262,0x62:0xE260,0x6e:0xE261,0xcf:0xE0A4,0xfa:0xE0A3,0x77:0xE0A2,0x6a:0xE240,0x4a:0xE241,0xce:0xE4E5,0xee:0xE4E4,0xb7:0xE4E3,0xe4:0xE4E6,0x55:0xE4C0,0x75:0xE4C1,0x25:0xE047,
 256+0xaa:0xE1E7,256+0xa1:0xE003,256+0xa2:0xE004,256+0x73:0xE047,256+0xdc:0xE088,512+0x33:0xE883}
MAP.update({0x30+i:0xE080+i for i in range(10)})
f=TTFont(font);cm=f.getBestCmap();gs=f.getGlyphSet();up=f['head'].unitsPerEm
k=170/up  # font size 17pt, coordinates x10
glyph={}
for a,b in MAP.items():
    sp=SVGPathPen(gs,ntos=lambda v:str(round(v,1)).removesuffix('.0'));gs[cm[b]].draw(TransformPen(sp,(k,0,0,-k,0,0)));glyph[a]=sp.getCommands()
idx=[]
text=[]
clean=lambda t:re.sub(r'\s+',' ',t).strip()
for h in J:
    if h['n']==72: # two call-and-response rows the syllable reader cannot separate; taken from the page
        h['ts']=[4,4]
    lines=[clean(''.join(q[1]+('' if q[2] else ' ') for q in l['w'])) for l in h['lyr']]
    idx.append(dict(n=h['n'],t=h['title'],u=h['tune'],o=h['old'],c=h['cat'],k=h['key'],f=lines[0] if lines else '',v=1+len(h['verses']),ch=1 if any(l['s']=='c' for l in h['lyr']) else 0))
    text.append(' '.join(lines+h['echo']+[x for v in h['verses'] for x in v['lines']]))
    json.dump(h,open(f"{out}/hymns/{h['n']}.json",'w'),ensure_ascii=False,separators=(',',':'))
json.dump(idx,open(f'{out}/index.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(text,open(f'{out}/text.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(glyph,open(f'{out}/glyphs.json','w'),separators=(',',':'))
json.dump(L,open(f'{out}/liturgy.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(idx),'hymns')
