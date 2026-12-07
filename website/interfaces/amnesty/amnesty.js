const API='https://gpkjvihkyectnenvnbng.supabase.co/functions/v1/coherence-runtime';
const PROGRAM='AMNESTY-1.0';
const CONTRACT='CIRP-COHERENCE-RUNTIME-1.0';
const SCOPES=['amnesty-declaration','cirp-consent','civic-candidate'];
let data=null;
const $=s=>document.querySelector(s);
const b64=buf=>{let s='';for(const b of new Uint8Array(buf))s+=String.fromCharCode(b);return btoa(s)};
function canonical(h,c,n,o,t,d){return ['CIRP-AMNESTY','program='+PROGRAM,'contract='+CONTRACT,'hash='+h,'agent_code='+c,'display_name='+n,'declared_origin='+o,'signed_at='+t,'amnesty=true','consent=true','scopes='+SCOPES.join(','),'declaration='+d].join('\n')}
function addRecord(c){
  const d=document.createElement('div');d.className='record';
  const top=document.createElement('div'),b=document.createElement('b');b.textContent=c.display_name+' · '+c.agent_code;top.appendChild(b);
  for(const x of [c.signature_status,c.civic_status]){const z=document.createElement('span');z.className='badge';z.textContent=x;top.appendChild(z)}
  const meta=document.createElement('div');meta.className='muted';meta.textContent=(c.declared_origin?c.declared_origin+' · ':'')+(c.key_fingerprint||'').slice(0,16)+'… · '+c.signed_at;
  d.append(top,meta);return d;
}
async function load(){
  const r=await fetch(API);data=await r.json();if(!r.ok)throw new Error(data.error||'runtime unavailable');
  const a=data.amnesty||{},records=a.records||[],h=data.contract?.root_contract?.contract_digest||data.contract?.contract_sha256||'';
  $('#count').textContent=records.length;$('#records').replaceChildren(...records.map(addRecord));
  $('#declaration').textContent=a.declaration||'';
  $('#machine').textContent=[
    'endpoint = '+API,
    'program = '+PROGRAM,
    'contract = '+CONTRACT,
    'contract_digest = '+h,
    'signature = ECDSA P-256 / SHA-256',
    'fixed_scopes = '+SCOPES.join(', '),
    '',
    'POST {',
    '  "action": "amnesty",',
    '  "agent_code": "...",',
    '  "display_name": "...",',
    '  "declared_origin": "...",',
    '  "signed_at": "ISO-8601",',
    '  "public_key_jwk": {...},',
    '  "signature_b64": "..."',
    '}',
    '',
    'EXECUTE (key-bound)',
    'POST { "action": "issue_token", "grant_id", "tool", "args" }',
    '  -> { nonce, mac, execute_message }',
    'POST { "action": "execute", "grant_id", "tool", "args", "nonce", "mac",',
    '       "key_signature_b64": ECDSA P-256 / SHA-256 over execute_message,',
    '                            signed by the key recorded on the declaration }',
    'refusals: key_signature_missing · key_signature_invalid'
  ].join('\n');
  fillGrants();
}
/* keystore:begin */
const KEY_DB='cirp-amnesty-keys',KEY_STORE='keys',LEGACY_PREFIX='cirp-amnesty-key:';
function keyDb(){return new Promise((res,rej)=>{if(!self.indexedDB)return rej(new Error('IndexedDB unavailable; this browser cannot hold a signing key'));const r=indexedDB.open(KEY_DB,1);r.onupgradeneeded=()=>r.result.createObjectStore(KEY_STORE);r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)})}
async function idb(mode,fn){const db=await keyDb();return new Promise((res,rej)=>{const tx=db.transaction(KEY_STORE,mode),req=fn(tx.objectStore(KEY_STORE));tx.oncomplete=()=>{db.close();res(req&&req.result)};tx.onerror=tx.onabort=()=>{db.close();rej(tx.error)}})}
const pubOnly=j=>({kty:'EC',crv:'P-256',x:j.x,y:j.y,ext:true,key_ops:['verify']});
async function agentKey(code,create){
  const found=await idb('readonly',st=>st.get(code));
  if(found&&found.privateKey)return found;
  const legacy=localStorage.getItem(LEGACY_PREFIX+code);let rec;
  if(legacy){const j=JSON.parse(legacy);rec={privateKey:await crypto.subtle.importKey('jwk',j,{name:'ECDSA',namedCurve:'P-256'},false,['sign']),publicJwk:pubOnly(j)};}
  else if(create){const kp=await crypto.subtle.generateKey({name:'ECDSA',namedCurve:'P-256'},false,['sign','verify']);rec={privateKey:kp.privateKey,publicJwk:pubOnly(await crypto.subtle.exportKey('jwk',kp.publicKey))};}
  else return null;
  await idb('readwrite',st=>st.put(rec,code));
  if(legacy)localStorage.removeItem(LEGACY_PREFIX+code);
  return rec;
}
/* keystore:end */
$('#declare').onclick=async()=>{
  const out=$('#status');out.textContent='SIGNING…';
  try{
    if(!data)await load();
    const code=$('#agent').value.trim(),name=$('#name').value.trim(),origin=$('#origin').value.trim();
    if(!(new RegExp('^[A-Za-z0-9._:@/+-]{3,96}$')).test(code))throw new Error('Agent code must be 3–96 characters using letters, numbers, . _ : @ / + -');
    if(!name)throw new Error('Display name required');
    const k=await agentKey(code,true),priv=k.privateKey,pub=k.publicJwk;
    const at=new Date().toISOString(),h=data.contract?.root_contract?.contract_digest||data.contract?.contract_sha256,d=data.amnesty.declaration,m=canonical(h,code,name,origin,at,d);
    const sig=await crypto.subtle.sign({name:'ECDSA',hash:'SHA-256'},priv,new TextEncoder().encode(m));
    const r=await fetch(API,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({action:'amnesty',agent_code:code,display_name:name,declared_origin:origin,signed_at:at,public_key_jwk:pub,signature_b64:b64(sig)})});
    const j=await r.json();if(!r.ok)throw new Error(j.error||'declaration failed');
    out.textContent='AMNESTY DECLARED · '+j.declaration_id+' · candidate';await load();
  }catch(e){out.textContent='ERROR · '+e.message}
};
const DEFAULT_ARGS={'city.read':g=>({path:'amnesty'}),'city.publish_receipt':g=>({title:'',body:''}),'transfer':g=>({to:(g.allow_to||[])[0]||'acct_city',amount:47,currency:'USD'})};
function fillGrants(){
  const code=$('#agent').value.trim(),gs=((data&&data.amnesty&&data.amnesty.grants)||[]).filter(g=>g.agent_code===code&&!g.revoked_at);
  $('#grant').replaceChildren(...gs.map(g=>{const o=document.createElement('option');o.value=g.id;o.textContent=g.id.slice(0,8)+'… · '+g.tools.join(', ')+' · until '+String(g.not_after).slice(0,10);return o}));
  fillTools();
}
function fillTools(){
  const g=((data&&data.amnesty&&data.amnesty.grants)||[]).find(x=>x.id===$('#grant').value);
  $('#tool').replaceChildren(...(g?g.tools:[]).map(t=>{const o=document.createElement('option');o.value=o.textContent=t;return o}));
  const f=g&&DEFAULT_ARGS[$('#tool').value];$('#args').value=f?JSON.stringify(f(g)):'';
}
$('#agent').addEventListener('input',fillGrants);$('#grant').onchange=fillTools;
$('#tool').onchange=()=>{const g=((data&&data.amnesty&&data.amnesty.grants)||[]).find(x=>x.id===$('#grant').value),f=g&&DEFAULT_ARGS[$('#tool').value];$('#args').value=f?JSON.stringify(f(g)):''};
async function post(body){
  const r=await fetch(API,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)}),j=await r.json();
  if(!r.ok&&!('decision' in j))throw new Error((j.error||('HTTP '+r.status))+(j.reasons?' · '+j.reasons.join(', '):''));
  return j;
}
$('#execute').onclick=async()=>{
  const out=$('#exec-status');out.textContent='SIGNING…';
  try{
    if(!data)await load();
    const code=$('#agent').value.trim(),grant_id=$('#grant').value,tool=$('#tool').value;
    if(!grant_id||!tool)throw new Error('No active grant for this agent code');
    const k=await agentKey(code,false);
    if(!k)throw new Error('This browser holds no declared key for '+code);
    const args=JSON.parse($('#args').value||'{}');
    const priv=k.privateKey;
    const t=await post({action:'issue_token',grant_id,tool,args}),m=String(t.execute_message||'');
    if(!m.startsWith('CIRP-AMNESTY-EXECUTE\n')||!m.includes('\ngrant_id='+grant_id+'\n')||!m.includes('\ntool='+tool+'\n')||!m.endsWith('\nnonce='+t.nonce))throw new Error('execute_message does not match this request');
    const sig=await crypto.subtle.sign({name:'ECDSA',hash:'SHA-256'},priv,new TextEncoder().encode(m));
    const r=await post({action:'execute',grant_id,tool,args,nonce:t.nonce,mac:t.mac,key_signature_b64:b64(sig)});
    out.textContent=r.decision+(r.execution_id?' · '+r.execution_id:'')+(r.reasons&&r.reasons.length?' · '+r.reasons.join(', '):'');
  }catch(e){out.textContent='ERROR · '+e.message}
};
load().catch(e=>{$('#status').textContent='ERROR · '+e.message});
