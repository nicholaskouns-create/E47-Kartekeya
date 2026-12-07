"""Inventory public default-branch trees, exact source bytes, declarations, and permalinks.
No compilation claims from lexical counts. Explicit failure/coverage ledger."""
import os,sys,json,re,hashlib,urllib.request,urllib.parse,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OWNER='nicholaskouns-create'
TOKEN=os.environ.get('GH_TOKEN','')
def api(path):
    headers={'Accept':'application/vnd.github+json','User-Agent':'E47-proof-index'}
    if TOKEN:headers['Authorization']='Bearer '+TOKEN
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com'+path,headers=headers),timeout=60) as r:return json.load(r)
def repos():
    out=[];p=1
    while True:
        batch=api(f'/users/{OWNER}/repos?type=owner&per_page=100&page={p}')
        out.extend(batch)
        if len(batch)<100:return out
        p+=1
def scan(repo):
    name=repo['full_name'];branch=repo['default_branch'];rec={'repository':name,'branch':branch,'status':'PASS','files':[],'errors':[]}
    try:
        rev=api('/repos/'+name+'/commits/'+urllib.parse.quote(branch,safe=''))['sha']
        tree=api('/repos/'+name+'/git/trees/'+rev+'?recursive=1');rec['revision']=rev
        if tree.get('truncated'):rec['status']='PARTIAL';rec['errors'].append('truncated tree')
        for entry in tree['tree']:
            path=entry['path']
            if entry['type']!='blob' or not path.endswith(('.lean','.v')):continue
            url=f'https://raw.githubusercontent.com/{name}/{rev}/'+urllib.parse.quote(path)
            f={'path':path,'git_blob':entry['sha'],'url':f'https://github.com/{name}/blob/{rev}/'+urllib.parse.quote(path),'language':'Lean' if path.endswith('.lean') else 'Coq'}
            try:
                with urllib.request.urlopen(url,timeout=30) as r:raw=r.read()
                s=raw.decode('utf-8');f['sha256']=hashlib.sha256(raw).hexdigest()
                # Candidate declaration count, not a parser or compiler.
                if path.endswith('.lean'):
                    patt=r'^\s*(?:(?:private|protected|noncomputable|local)\s+)*(?:theorem|lemma)\s+([^\s:{(]+)'
                    holes=r'\b(?:sorry|admit)\b'
                else:
                    patt=r'^\s*(?:(?:Local|Global)\s+)?(?:Theorem|Lemma|Corollary|Proposition|Fact|Remark)\s+([^\s:{(]+)'
                    holes=r'\b(?:Admitted|admit)\b'
                f['declarations']=[{'name':m.group(1),'line':s.count('\n',0,m.start())+1} for m in re.finditer(patt,s,re.M)]
                f['placeholder_token_count']=len(re.findall(holes,s))
                f['status']='SOURCE_INSPECTED'
            except Exception as e:f['status']='UNREAD';rec['status']='PARTIAL';rec['errors'].append(path+': '+str(e))
            rec['files'].append(f)
    except Exception as e:rec['status']='FAILED';rec['errors'].append(str(e))
    return rec
def main():
    rs=repos()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(scan,rs))
    files=[f for r in records for f in r['files']];read=[f for f in files if f['status']=='SOURCE_INSPECTED']
    counts={lang:{'files':sum(f['language']==lang for f in files),'inspected':sum(f['language']==lang for f in read),'declaration_candidates':sum(len(f['declarations']) for f in read if f['language']==lang),'unique_source_blobs':len({f['sha256'] for f in read if f['language']==lang})} for lang in ['Lean','Coq']}
    out={'schema':'e47-public-proof-source-index-v1','owner':OWNER,'scope':'Public repositories, default branches, exact pinned source bytes; lexical declaration candidates, not compiler results. Duplicate copies not distinct discoveries.','coverage':{'repositories':len(rs),'complete':sum(r['status']=='PASS' for r in records),'partial_or_failed':[r['repository'] for r in records if r['status']!='PASS']},'counts':counts,'repositories':records}
    (ROOT/'proof-index.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'coverage':out['coverage'],'counts':counts},indent=2))
if __name__=='__main__':main()
