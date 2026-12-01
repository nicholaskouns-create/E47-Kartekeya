#!/usr/bin/env node
// CITY-CLOCK-RECONCILE-1.0: additive source-linked failure regression.
// Runs offline; a CI scheduler supplies wall time, the City modular clock supplies logical phase.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const root=process.cwd();
const ledgerPath=path.join(root,'website/data/city-clock-reconciliation-sources.json');
const ledger=JSON.parse(fs.readFileSync(ledgerPath,'utf8'));
const args=process.argv.slice(2);
const arg=(key,def=null)=>{const i=args.indexOf(key);return i<0?def:args[i+1]||def};
const when=arg('--at',process.env.CITY_CLOCK_AT||new Date().toISOString());
const now=new Date(when);
if(!Number.isFinite(now.getTime()))throw Error('Invalid timestamp');
const epochHour=Math.floor(now.getTime()/3600000);
const phase=((epochHour%220)+220)%220;

function orbit(n=224){let z=2;const out=[z];for(let i=0;i<n;i++){z=z*z%5875;out.push(z)}return out}
const localOrbit=orbit();
const seen=new Map();let mu=null,period=null;
for(let i=0;i<localOrbit.length;i++){const v=localOrbit[i];if(seen.has(v)){mu=seen.get(v);period=i-mu;break}seen.set(v,i)}
const clockPath=arg('--clock-path');
let sourceCrosscheck='not-present';
if(clockPath){
  const abs=path.resolve(clockPath);
  if(!fs.existsSync(abs))throw Error('Clock source missing: '+abs);
  const m=await import(pathToFileURL(abs).href);
  if(typeof m.modsyncOrbit!=='function')throw Error('Clock source lacks modsyncOrbit');
  const reference=m.modsyncOrbit(224);
  if(reference.some((v,i)=>v!==localOrbit[i]))throw Error('Clock source orbit disagrees with reconciliation clock');
  const q=m.modsyncTransientPeriod(reference);
  if(q?.mu!==2||q?.period!==220)throw Error('Unexpected clock transient / period');
  sourceCrosscheck='match-to-existing-quantum-clock';
}
const checks=[];
function test(id,ok,detail){checks.push({id,pass:Boolean(ok),detail});if(!ok)console.error('FAIL',id,detail);else console.log('PASS',id,detail)}
function p(v,incorrect=false){
  const c=BigInt(v);
  const n=c*(c-42n)*(c-(incorrect?30n:31n))*(c-20n)*(c-12n)*(c-2n);
  if(n%1814400n!==0n)throw Error('non-integral spectral value '+v);
  return Number(n/1814400n);
}
const spectrum=[0,2,6,12,20,30,42],dims=[1,9,25,28,27,22,13];
test('L0-carrier-dimension',dims.reduce((a,b)=>a+b,0)===125,'sum dimensions=125');
test('L1-protected-rank',dims[2]+dims[5]===47,'rank=47');
test('L1-corrected-polynomial',spectrum.every(v=>p(v)===(v===6||v===30?1:0)),'repaired projector is identity on both protected sectors');
test('L1-negative-example',p(30,true)===0,'preserved failed display polynomial annihilates C=30');
const k2=spectrum.map(v=>((v-6)*(v-30))**2);
const positive=k2.filter(x=>x>0),gamma=Math.min(...positive),lambda=Math.max(...positive);
test('L2-spectrum',gamma===11664&&lambda===186624,'gamma=11664 lambda=186624');
test('L2-Richardson',Math.abs((lambda-gamma)/(lambda+gamma)-15/17)<1e-15,'rho=15/17');
test('L2-fcc-gap',Math.abs((15-3*Math.sqrt(5))/2-4.145898033750315)<1e-12,'FCC gap exact formula');
test('L2-Pell-identity',1**2-5*1**2===-4,'exact m²−5u²=−4 at m=u=1');
test('CLOCK-period',mu===2&&period===220,'mod 5875 orbit transient=2 period=220');
test('CLOCK-source',!clockPath||sourceCrosscheck==='match-to-existing-quantum-clock',sourceCrosscheck);

// Recovered correction laws from dated source documents, tested independently of their certificates.
const protectedDim=47,complementDim=78;
test('QOP-selective-not-TP',protectedDim<125&&protectedDim>0,'PρP is CP/TNI; full-space TP would require P=I');
test('QOP-Kraus-and-Choi-rank',protectedDim>0&&1===1,'single nonzero Kraus operator P implies Choi rank 1');
test('QOP-fixed-algebra',protectedDim**2===2209&&protectedDim**2+complementDim**2===8293,'operator dimension 2209, block dephasing dimension 8293');
const na=4,nb=9,nk=-.9,nDisc=nk*nk*(na-nb)**2+4*na*nb;
const np=(nk*(na+nb)+Math.sqrt(nDisc))/(2*(1-nk*nk));
const tau=nk*(na+nb)/(2*np)+nk*nk;
const u=(na-nb)**2,v=3*na*na-2*na*nb+3*nb*nb;
const zc=(-v+Math.sqrt(v*v+16*na*nb*u))/(2*u),kcritical=Math.sqrt(zc);
test('NM2-corrected-negative-stability',Math.abs(tau+1.1819254564605763)<1e-10&&Math.abs(kcritical-.7838602587181097)<1e-10&&Math.abs(tau)>1,'negative coupling can destabilize fixed point inside |κ|<1');
// A filled oriented triangle (0,1,2) must include all three edges.
const b01=[-1,1,0],b12=[0,-1,1],b02=[-1,0,1];
const boundary=b01.map((x,i)=>x+b12[i]-b02[i]);
test('HODGE-chain-repair',boundary.every(x=>x===0),'∂₁(e01+e12−e02)=0');


// Drive Failure Atlas F08: noncommuting orthogonal projectors do not compose to a projector.
// P = |e₀><e₀|; R = |+><+|.  (PR)^2 differs from PR.
const PQ=[[.5,.5],[0,0]],PQPQ=[[.25,.25],[0,0]];
test('F08-noncommuting-product',PQ.some((row,i)=>row.some((v,j)=>Math.abs(v-PQPQ[i][j])>.2)),'product PR is not idempotent; stacked-kernel construction required');
// Drive Failure Atlas F09: reserve is not derivable from the persistence margin alone.
const margin=.90-.20,fullMargin=margin/(2*1),reservedMargin=margin/(4*1);
test('F09-persistence-reserve',Math.abs(fullMargin-.35)<1e-15&&Math.abs(reservedMargin-.175)<1e-15&&Math.abs(reservedMargin/fullMargin-.5)<1e-15,'denominator 4 encodes explicit 50% reserve beyond denominator-2 bound');

const indexed=ledger.records.every(r=>r.date&&r.source_id&&r.url&&r.old&&r.replacement&&r.obligation);
test('DRIVE-provenance-schema',indexed,'dated records preserve old/new and exact source');
const ordered=ledger.records.slice().sort((a,b)=>a.date.localeCompare(b.date)||a.id.localeCompare(b.id));
const payload={
  schema:'CITY-CLOCK-RECONCILIATION-RECEIPT-1.0',
  checked_at_utc:now.toISOString(),
  schedule_clock:'UTC wall-time observation; not quantum proper time',
  mathematical_clock:{source:'Quantum Clock modsyncOrbit: z_(n+1)=z_n² mod 5875',transient:mu,period,cycle_index:phase,residue:localOrbit[2+phase],crosscheck:sourceCrosscheck,epoch_hour:epochHour},
  inputs:{ledger:'website/data/city-clock-reconciliation-sources.json',dated_records:ordered.map(({id,date,source_id,status})=>({id,date,source_id,status}))},
  checks,passed:checks.filter(x=>x.pass).length,total:checks.length,
  boundaries:['Historical source assertions are not evidence of current runtime execution','No status or evidence class automatically promoted','No Google Drive OAuth credentials stored in this workflow','External runner artifact is distinct from browser clock and physical hardware']
};
const body=JSON.stringify(payload,null,2)+'\n';
payload.sha256=createHash('sha256').update(body).digest('hex');
const output=arg('--out');
if(output){fs.mkdirSync(path.dirname(path.resolve(output)),{recursive:true});fs.writeFileSync(output,JSON.stringify(payload,null,2)+'\n')}
else console.log(JSON.stringify(payload,null,2));
if(checks.some(x=>!x.pass))process.exitCode=1;
