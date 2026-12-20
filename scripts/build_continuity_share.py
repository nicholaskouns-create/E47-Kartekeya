#!/usr/bin/env python3
"""Render only the new continuity surfaces with the existing, unmodified v5 renderer."""
import hashlib, html, json, math, re
from pathlib import Path
from PIL import Image
import spectral_folio_card_v5 as sf
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'website'
BASE='https://nicholaskouns-create.github.io/E47-Kartekeya/'
CITY='https://nicholaskouns-create.github.io/'
def reader(cr,L):
    for x,col in [(875,sf.APRICOT),(991,sf.MINT)]:
        cr.rectangle(x,170,94,225);sf.stroke(cr,col,2)
        for y in range(194,377,24):
            cr.move_to(x+13,y);cr.line_to(x+81,y);sf.stroke(cr,sf.SOFT,1.3)
    for y in (218,290,362):
        cr.move_to(969,y);cr.line_to(991,y);sf.stroke(cr,sf.DIM,1.5)
def nicaea(cr,L):
    for i,(x,y) in enumerate([(875,185),(1005,185),(875,315),(1005,315)]):
        cr.rectangle(x,y,74,86);sf.stroke(cr,sf.MINT if i<2 else sf.APRICOT,1.8)
        for j in range(4):
            cr.move_to(x+12,y+16+j*15);cr.line_to(x+62,y+16+j*15);sf.stroke(cr,sf.SOFT,1.1)
        cr.move_to(x+37,y+43);cr.line_to(sf.CX,sf.CY);sf.stroke(cr,sf.DIM,1.2)
    sf.dot(cr,sf.CX,sf.CY,9,sf.PAPER)
def pent(cr,L):
    cr.arc(sf.CX,sf.CY,120,0,math.tau);sf.stroke(cr,sf.SOFT,1.2)
    for j in range(49):
        a=-math.pi/2+j*math.tau/49
        sf.dot(cr,sf.CX+120*math.cos(a),sf.CY+120*math.sin(a),5 if j%7==0 else 2.4,sf.APRICOT if j%7==0 else sf.MINT)
    sf.dot(cr,sf.CX,sf.CY-120,7,sf.PAPER)
def atlas(cr,L):
    pts=[(sf.CX+130*math.cos(j*math.tau/8),sf.CY+130*math.sin(j*math.tau/8)) for j in range(8)]
    for j,p in enumerate(pts):
        for k in ((j+1)%8,(j+3)%8):
            cr.move_to(*p);cr.line_to(*pts[k]);sf.stroke(cr,sf.DIM,1.6)
    for j,p in enumerate(pts):sf.dot(cr,*p,8,sf.MINT if j%2 else sf.APRICOT)
sf.MOTIFS.update(continuity_reader=reader,continuity_nicaea=nicaea,continuity_pent=pent,continuity_atlas=atlas)
def spec(title,deck,facts,kicker,foot,sub,motif,page,file,alt,collection='HUMANITIES',**extra):
    return dict(title=title,deck=deck,facts=facts,kicker=kicker,foot=foot,sub=sub,motif=motif,page=page,file=file,alt=alt,collection=collection,**extra)
S={
 'reader':spec('Manuscript Reader','Hebrew and Greek scripture, facsimiles and the critical apparatus','VATICAN · TEXT · ANATOMY','PARALLEL TEXTS','HEBREW / GREEK','SCHEMATIC COLLATION','continuity_reader','interfaces/ars-sacra/manuscripts.html','sf-v5-manuscript-reader.png','Two schematic manuscript columns linked by comparison.'),
 'nicaea':spec('NICAEA','The geometry of the Logos: creed and semantic continuity','325 · 381 · FOUR LANGUAGE TRADITIONS','CONCILIAR TRANSMISSION','GREEK · LATIN · SYRIAC · GE’EZ','SCHEMATIC WITNESSES','continuity_nicaea','interfaces/ars-sacra/nicaea.html','sf-v5-nicaea.png','Four schematic manuscript witnesses; not manuscript facsimiles.'),
 'pent':spec('PENTĒKOSTĒ','The geometry of sacred time: Basil, Canon XX and recurrence','7 × 7 + 1 · 49 INTERVALS','PASCHA · PENTECOST','FIRST DAY / FIFTIETH DAY','WEEKDAY PHASE','continuity_pent','interfaces/ars-sacra/pentekoste.html','sf-v5-pentekoste.png','Forty-nine points with seven weekly phases highlighted.'),
 'atlas':spec('Continuity Atlas','Independent research instruments across mathematics and history','25 DESTINATIONS · 50 RECIPROCAL PAIRS','CONNECTED RESEARCH','CLAY · PARCHMENT · COPPER · CODE','SCHEMATIC NETWORK','continuity_atlas',None,'sf-v5-continuity-atlas.png','Schematic linked research domains; not the actual 25-node graph.','CITY ATLAS',url=CITY+'continuity/'),
 'collection':spec('App Collection','Explore independent scientific and historical research instruments','102 DESTINATIONS · 12 COLLECTIONS','RESEARCH COLLECTIONS','ONE TILE PER DESTINATION','COLLECTION MOSAIC','mosaic','interfaces/spectral-folio/index.html','sf-v5-collection-continuity.png','One schematic tile per destination across twelve collections.','CITY ATLAS',groups=[11,3,13,16,3,8,4,14,4,16,9,1])
}
def patch(path,L,url):
    t=path.read_text(encoding='utf-8')
    desc=re.search(r'<meta name="description" content="([^"]*)">',t)
    desc=html.unescape(desc[1]) if desc else L['deck']
    t=re.sub(r'<!-- city-share:start[\s\S]*?<!-- city-share:end -->\s*','',t)
    t=re.sub(r'<meta\b[^>]*\b(?:property|name)=["\'](?:og:|twitter:)[^"\']+["\'][^>]*>\s*','',t)
    im=BASE+'assets/share/'+L['file']
    fields={'og:type':'article' if L['collection']=='HUMANITIES' else 'website','og:site_name':'The Mathematical City','og:title':L['title']+' · '+L['deck'].split(':')[0] if L['collection']=='HUMANITIES' else L['title'],'og:description':desc,'og:url':url,'og:image':im,'og:image:type':'image/png','og:image:width':1200,'og:image:height':630,'og:image:alt':L['alt'],'twitter:card':'summary_large_image','twitter:title':L['title'],'twitter:description':desc,'twitter:image':im,'twitter:image:alt':L['alt']}
    block='\n<!-- city-share:start · Spectral Folio v5 -->\n'+'\n'.join('<meta '+('property' if k.startswith('og:') else 'name')+'="'+k+'" content="'+html.escape(str(v),quote=True)+'">' for k,v in fields.items())+'\n<!-- city-share:end -->\n'
    if '</head>' in t:t=t.replace('</head>',block+'</head>',1)
    else:t=re.sub(r'<body\b',lambda m:block+m[0],t,count=1)
    path.write_text(t,encoding='utf-8')
def main():
    gallery=WEB/'share-cards/all/index.html'
    t=gallery.read_text(encoding='utf-8')
    m=re.search(r'(<script[^>]*id="data"[^>]*>)([\s\S]*?)(</script>)',t)
    rows=json.loads(m[2])
    for key,L in S.items():
        out=sf.render(key,L,WEB/'assets/share'/L['file'])
        with Image.open(out) as im:
            assert im.size==(1200,630) and im.mode=='RGB'
            im.verify()
        url=L.get('url') or BASE+L['page'].removesuffix('index.html')
        if L['page']:patch(WEB/L['page'],L,url)
        if key=='collection':patch(WEB/'interfaces/spectral-folio/gallery.html',L,url)
        route='/'+L['page'].removesuffix('index.html') if L['page'] else '/external/continuity-atlas'
        rows=[r for r in rows if r.get('url')!=url and r.get('route')!=route]
        rows.append(dict(title=L['title'],url=url,route=route,img='../share/'+L['file'],type='Humanities' if L['collection']=='HUMANITIES' else 'Portal',group='Humanities' if L['collection']=='HUMANITIES' else 'Portal',made=False,added='17 Dec',redirect=False))
        print(key,hashlib.sha256(out.read_bytes()).hexdigest())
    t=t[:m.start(2)]+json.dumps(rows,ensure_ascii=False,indent=2)+t[m.end(2):]
    t=re.sub(r'All \d+ pages of the Mathematical City',f'All {len(rows)} pages of the Mathematical City',t)
    t=re.sub(r'\d+ pages, each with its share card',f'{len(rows)} pages, each with its share card',t)
    t=re.sub(r'\d+ pages of the Mathematical City, filed',f'{len(rows)} pages of the Mathematical City, filed',t)
    gallery.write_text(t,encoding='utf-8')
if __name__=='__main__':main()
