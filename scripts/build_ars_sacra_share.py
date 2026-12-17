#!/usr/bin/env python3
"""Render Ars Sacra with the unmodified 15 Dec 2026 Spectral Folio v5 renderer.
Run from any directory; writes only the Ars Sacra card, metadata and their index entries.
"""
import hashlib, html, json, re
from pathlib import Path
import spectral_folio_card_v5 as sf
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'website'
BASE = 'https://nicholaskouns-create.github.io/E47-Kartekeya/'
SPEC = json.loads((ROOT/'scripts/spectral_folio_texts/ars-sacra-v5.json').read_text(encoding='utf-8'))
OUT = WEB/'assets/share'
def ars(cr,L):
    # Clay, manuscript, plate and graph: schematic media, not facsimiles.
    for y,col in [(145,sf.APRICOT),(235,sf.SOFT),(325,sf.APRICOT),(415,sf.MINT)]:
        cr.rectangle(892,y-28,170,56);sf.stroke(cr,col,1.8)
    for y in (190,280,370):
        cr.move_to(977,y-14);cr.line_to(977,y+14);sf.stroke(cr,sf.DIM,1.5)
        cr.move_to(971,y+8);cr.line_to(977,y+14);cr.line_to(983,y+8);sf.stroke(cr,sf.DIM,1.5)
    for x in (924,959,994):
        for y in (133,149):
            cr.move_to(x,y-4);cr.line_to(x+12,y);cr.line_to(x,y+4);sf.stroke(cr,sf.APRICOT,1.8)
    for y in (220,232,244): 
        cr.move_to(914,y);cr.line_to(1040,y);sf.stroke(cr,sf.SOFT,1.4)
    for x in range(915,1020,15):
        cr.move_to(x,343);cr.line_to(x+34,308);sf.stroke(cr,sf.APRICOT,1.3)
    pts=[(925,415),(977,399),(977,431),(1029,415)]
    for i,j in [(0,1),(0,2),(1,3),(2,3)]:
        cr.move_to(*pts[i]);cr.line_to(*pts[j]);sf.stroke(cr,sf.MINT,1.5)
    for x,y in pts:sf.dot(cr,x,y,4.5,sf.MINT)
sf.MOTIFS['ars']=ars
def metadata(path,L):
    url=BASE+L['page'].removesuffix('index.html')
    image=BASE+'assets/share/'+L['file']
    title='ARS SACRA · From Clay to Copper'
    text=path.read_text(encoding='utf-8')
    def get_desc(s):
        m=re.search(r'<meta name="description" content="([^"]*)">',s)
        return html.unescape(m[1]) if m else L['deck']
    desc=get_desc(text)
    text=re.sub(r'<!-- city-share:start[\s\S]*?<!-- city-share:end -->\s*','',text)
    text=re.sub(r'<meta\b[^>]*\b(?:property|name)=["\'](?:og:|twitter:)[^"\']+["\'][^>]*>\s*','',text)
    def tag(key,value):
        attr='property' if key.startswith('og:') else 'name'
        return f'<meta {attr}="{key}" content="{html.escape(str(value),quote=True)}">'
    fields={'og:type':'article','og:site_name':'The Mathematical City','og:title':title,'og:description':desc,'og:url':url,'og:image':image,'og:image:type':'image/png','og:image:width':1200,'og:image:height':630,'og:image:alt':L['alt'],'twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc,'twitter:image':image,'twitter:image:alt':L['alt']}
    block='\n<!-- city-share:start · Mathematical City link-share card (Spectral Folio v5) -->\n'+'\n'.join(tag(k,v) for k,v in fields.items())+'\n<!-- city-share:end -->\n'
    text=text.replace('</head>',block+'</head>',1)
    def structured(m):
        j=json.loads(m[1]);j.update(headline=title,description=desc,url=url,image={'@type':'ImageObject','url':image,'width':1200,'height':630,'caption':L['alt']});return '<script type="application/ld+json">'+json.dumps(j,ensure_ascii=False,separators=(',',':'))+'</script>'
    text=re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>',structured,text,count=1)
    path.write_text(text,encoding='utf-8')
def gallery():
    path=WEB/'share-cards/all/index.html'
    text=path.read_text(encoding='utf-8')
    m=re.search(r'(<script[^>]*id="data"[^>]*>)([\s\S]*?)(</script>)',text)
    entries=json.loads(m[2])
    for L in SPEC.values():
        route='/'+L['page'].removesuffix('index.html')
        row={'title':'ARS SACRA · From Clay to Copper','url':BASE.rstrip('/')+route,'route':route,'img':'../share/'+L['file'],'type':'Humanities','group':'Humanities','made':False,'added':'17 Dec','redirect':False}
        entries=[v for v in entries if v['route']!=route]
        entries.append(row)
    text=text[:m.start(2)]+json.dumps(entries,ensure_ascii=False,indent=2)+text[m.end(2):]
    text=re.sub(r'All \d+ pages of the Mathematical City',f'All {len(entries)} pages of the Mathematical City',text)
    text=re.sub(r'\d+ pages, each with its share card',f'{len(entries)} pages, each with its share card',text)
    text=re.sub(r'\d+ pages of the Mathematical City, filed',f'{len(entries)} pages of the Mathematical City, filed',text)
    text=text.replace('The latest addition is Mathematical City — Operational Surface, added on 2 December 2026.','The latest additions include Ars Sacra.')
    path.write_text(text,encoding='utf-8')
for key,L in SPEC.items():
    assert L['file']=='sf-v5-ars-sacra.png'
    path=sf.render(key,L,OUT/L['file'])
    with Image.open(path) as im:
        assert im.size==(1200,630) and im.mode=='RGB'
        im.verify()
    metadata(WEB/L['page'],L)
    print(key,path,hashlib.sha256(path.read_bytes()).hexdigest())
gallery()
