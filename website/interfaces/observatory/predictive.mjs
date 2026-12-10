import {evolveCarrier,validateCarrier} from './qgnn.mjs';
export const SOURCE='https://nicholaskouns-create.github.io/Identity/grid/lab/forecast-e5/scorecard.json';
export const MODELS=['candidate','temporal_linear','e47_memory','persistence'];
const finite=v=>v!==null&&v!==''&&Number.isFinite(Number(v));
const time=v=>typeof v==='string'?Date.parse(v):NaN;
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const clip=(v,l,h)=>Math.min(h,Math.max(l,v));
export function rowsFromScorecard(card){
 if(card?.schema!=='GRID-E5-scorecard-v1'||!Array.isArray(card.recent))throw Error('Unexpected GRID E5 scorecard schema');
 const asOf=time(card.as_of_utc);if(!Number.isFinite(asOf))throw Error('Invalid scorecard as-of');
 const rows=[],seen=new Set();
 for(const r of card.recent){
  const issued=time(r.issued),target=time(r.target);
  if(!Number.isFinite(issued)||!Number.isFinite(target)||issued>=target||issued>asOf||!MODELS.every(k=>finite(r[k])&&Number(r[k])>0)||!/^([a-f0-9]{64})$/.test(r.tick??''))continue;
  if(!['scored','pending'].includes(r.status)||seen.has(r.target))continue;
  const actual=r.status==='scored'&&target<=asOf&&finite(r.actual)&&Number(r.actual)>0?Number(r.actual):null;
  if(r.status==='scored'&&actual===null)continue;
  seen.add(r.target);rows.push({...Object.fromEntries(MODELS.map(k=>[k,Number(r[k])])),issued:r.issued,target:r.target,tick:r.tick,status:r.status,actual});
 }
 return rows.sort((a,b)=>time(a.target)-time(b.target)).slice(-512);
}
function features(row,carrier){
 const p=row.persistence, h=new Date(row.target).getUTCHours()+new Date(row.target).getUTCMinutes()/60;
 const raw=[(row.candidate-p)/5000,(row.temporal_linear-p)/5000,(row.e47_memory-p)/5000,(p-25000)/10000,Math.sin(h*Math.PI/12),Math.cos(h*Math.PI/12)];
 const angles=raw.slice(0,4).map(v=>Math.PI*Math.tanh(v));
 const q=evolveCarrier(carrier,angles);
 return {raw,hybrid:[...raw,q.expectation],angles,expectation:q.expectation,normError:q.error};
}
function seeded(seed){let x=seed>>>0;return()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296;};}
function fit(rows,key,seed=47){
 const x=rows.map(r=>r.f[key]),n=x[0].length;
 const mu=Array.from({length:n},(_,j)=>mean(x.map(v=>v[j])));
 const sd=mu.map((m,j)=>Math.max(0.05,Math.sqrt(mean(x.map(v=>(v[j]-m)**2)))));
 const norm=v=>v.map((z,j)=>clip((z-mu[j])/sd[j],-4,4));
 const xx=x.map(norm),yy=rows.map(r=>(r.actual-r.candidate)/1000);
 const rng=seeded(seed),H=4, W=Array.from({length:H},()=>Array.from({length:n},()=>0.3*(rng()-.5))),b=Array(H).fill(0),w=Array.from({length:H},()=>0.3*(rng()-.5));let c=mean(yy);
 for(let it=0;it<500;it++){
  const dw=Array(H).fill(0),db=Array(H).fill(0),dW=W.map(v=>v.map(()=>0));let dc=0;
  for(let i=0;i<xx.length;i++){
   const a=xx[i],h=W.map((v,j)=>Math.tanh(b[j]+v.reduce((s,z,k)=>s+z*a[k],0))),pred=c+mean(h.map((z,j)=>z*w[j]))*H,e=pred-yy[i];dc+=e;
   for(let j=0;j<H;j++){dw[j]+=e*h[j];const g=e*w[j]*(1-h[j]**2);db[j]+=g;for(let k=0;k<n;k++)dW[j][k]+=g*a[k];}
  }
  const rate=.035,reg=.06;c-=rate*dc/xx.length;
  for(let j=0;j<H;j++){w[j]-=rate*(dw[j]/xx.length+reg*w[j]);b[j]-=rate*db[j]/xx.length;for(let k=0;k<n;k++)W[j][k]-=rate*(dW[j][k]/xx.length+reg*W[j][k]);}
 }
 return {mu,sd,W,b,w,c,hidden:H,epochs:500};
}
function infer(model,raw){const a=raw.map((z,j)=>clip((z-model.mu[j])/model.sd[j],-4,4));return model.c+model.W.reduce((s,v,j)=>s+model.w[j]*Math.tanh(model.b[j]+v.reduce((t,z,k)=>t+z*a[k],0)),0);}
function fitFor(rows){return {bias:Object.fromEntries(MODELS.map(k=>[k,mean(rows.map(r=>r.actual-r[k]))])),classical:fit(rows,'raw'),hybrid:fit(rows,'hybrid')};}
function predictFor(m,r){return {...Object.fromEntries(MODELS.map(k=>[k,r[k]])),...Object.fromEntries(MODELS.map(k=>[k+'_calibrated',Math.max(0,r[k]+m.bias[k])])),neural:Math.max(0,r.candidate+1000*infer(m.classical,r.f.raw)),qgnn_neural:Math.max(0,r.candidate+1000*infer(m.hybrid,r.f.hybrid))};}
export function runTraining(card,carrier,source={}){
 validateCarrier(carrier);
 const all=rowsFromScorecard(card).map(r=>({...r,f:features(r,carrier)}));
 const scored=all.filter(r=>r.actual!==null), pending=all.filter(r=>r.status==='pending');
 if(scored.length<12)throw Error('At least 12 scored forecast cases are needed; no synthetic labels substituted.');
 const test=scored.slice(Math.floor(scored.length*.8));
 // One-hour embargo after target is a conservative proxy, not proof of publication-time availability.
 const history=r=>scored.filter(q=>time(q.target)+3600000<=time(r.issued));
 const folds=[];
 for(const r of test){const train=history(r);if(train.length<8)continue;const model=fitFor(train);folds.push({target:r.target,issued:r.issued,tick:r.tick,actual:r.actual,train_count:train.length,train_last_target:train.at(-1).target,predictions:predictFor(model,r)});}
 if(!folds.length)throw Error('No chronological held-out fold with enough prior cases');
 const keys=Object.keys(folds[0].predictions), metrics=Object.fromEntries(keys.map(k=>{const e=folds.map(f=>f.predictions[k]-f.actual);return [k,{cases:e.length,mae:mean(e.map(Math.abs)),rmse:Math.sqrt(mean(e.map(v=>v*v)))}];}));
 const next=pending.filter(r=>time(r.target)>time(card.as_of_utc)).at(-1);
 let current=null;
 if(next){const train=history(next);if(train.length>=8)current={target:next.target,issued:next.issued,tick:next.tick,train_count:train.length,train_last_target:train.at(-1).target,inputs:Object.fromEntries(MODELS.map(k=>[k,next[k]])),angles:next.f.angles,expectation:next.f.expectation,predictions:predictFor(fitFor(train),next),status:'research replay; not a precommitted new forecast'};}
 return {schema:'CITY-LOCAL-PREDICTIVE-1',source:{url:SOURCE,as_of_utc:card.as_of_utc,...source},scope:'CAISO aggregate demand MW; four sealed predictors unchanged; local residual calibration and fixed QGNN simulator feature with classical neural readout; no grid actuation or agent policy training',carrier_dimension:47,carrier_source_sha256:carrier.source.sha256,scored_count:scored.length,pending_count:pending.length,train_protocol:{holdout:'last 20% of scored records; expanding prior-target training for each fold',embargo_ms:3600000,qualification:'historical scorecard replay; target-time embargo does not prove when labels became available',hidden:4,epochs:500,seed:47},max_quantum_norm_error:Math.max(...all.map(r=>r.f.normError)),metrics,folds,current};
}
