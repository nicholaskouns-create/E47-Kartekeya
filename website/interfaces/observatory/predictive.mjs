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
 return {schema:'CITY-LOCAL-PREDICTIVE-1',shared_memory:runSharedMemoryReplay(card),source:{url:SOURCE,as_of_utc:card.as_of_utc,...source},scope:'CAISO aggregate demand MW; four sealed predictors unchanged; local residual calibration and fixed QGNN simulator feature with classical neural readout; no grid actuation or agent policy training',carrier_dimension:47,carrier_source_sha256:carrier.source.sha256,scored_count:scored.length,pending_count:pending.length,train_protocol:{holdout:'last 20% of scored records; expanding prior-target training for each fold',embargo_ms:3600000,qualification:'historical scorecard replay; target-time embargo does not prove when labels became available',hidden:4,epochs:500,seed:47},max_quantum_norm_error:Math.max(...all.map(r=>r.f.normError)),metrics,folds,current};
}


// Historical research replay: independently learned residual readouts in a
// diagonal 78D Casimir-complement eigenbasis. NOT sealed E5 forecasts.
// Target + 1h is a label-availability PROXY, not publication proof.
const SHARED_SHELLS=[[32400,1],[12544,9],[11664,28],[19600,27],[186624,13]];
const SHARED_DECAY=SHARED_SHELLS.flatMap(([v,n])=>Array(n).fill(1-v/99144));
const SHARED_COUNT=[20,20,19,19],SHARED_EMBARGO=3600000;
const sharedDot=(a,b)=>a.reduce((sum,v,j)=>sum+v*b[j],0);
function sharedSolve(matrix,rhs){
 const n=rhs.length,m=matrix.map((r,i)=>[...r,rhs[i]]);
 for(let j=0;j<n;j++){
  let p=j;for(let i=j+1;i<n;i++)if(Math.abs(m[i][j])>Math.abs(m[p][j]))p=i;
  [m[j],m[p]]=[m[p],m[j]];
  const d=m[j][j];if(!Number.isFinite(d)||Math.abs(d)<1e-12)throw Error('Ill-conditioned shared-memory ridge solve');
  for(let k=j;k<=n;k++)m[j][k]/=d;
  for(let i=0;i<n;i++)if(i!==j){const f=m[i][j];for(let k=j;k<=n;k++)m[i][k]-=f*m[j][k];}
 }
 return m.map(r=>r[n]);
}
function sharedState(scored,issued){
 const z=Array(78).fill(0);
 for(const r of scored){
  if(time(r.target)+SHARED_EMBARGO>issued)continue;
  for(let j=0;j<78;j++){const p=j%4;z[j]=SHARED_DECAY[j]*z[j]+(r.actual-r[MODELS[p]])/1000/Math.sqrt(SHARED_COUNT[p]);}
 }
 return z;
}
function sharedFit(scored,features,indices,key){
 const yy=indices.map(i=>(scored[i].actual-scored[i][key])/1000),avg=mean(yy);
 const mu=Array.from({length:78},(_,j)=>mean(indices.map(i=>features[i][j])));
 const x=indices.map(i=>features[i].map((v,j)=>v-mu[j]));
 const gram=x.map((v,i)=>x.map((w,j)=>sharedDot(v,w)+(i===j?3:0)));
 const alpha=sharedSolve(gram,yy.map(v=>v-avg));
 const weights=Array.from({length:78},(_,j)=>alpha.reduce((s,a,i)=>s+a*x[i][j],0));
 return {weights_78:weights,intercept_1000:avg-sharedDot(weights,mu),
         train_count:indices.length,train_last_target:scored[indices.at(-1)].target};
}
const sharedPredict=(fit,z,raw)=>Math.max(0,raw+1000*(fit.intercept_1000+sharedDot(fit.weights_78,z)));
export function runSharedMemoryReplay(card){
 const all=rowsFromScorecard(card),scored=all.filter(r=>r.actual!==null),pending=all.filter(r=>r.actual===null);
 if(scored.length<12)throw Error('At least 12 scored cases required for shared-memory replay');
 const features=scored.map(r=>sharedState(scored,time(r.issued)));
 const ownFeatures=Object.fromEntries(MODELS.map((key,p)=>[key,features.map(z=>z.map((v,j)=>j%4===p?v:0))]));
 const eligible=issued=>scored.map((_,i)=>i).filter(i=>time(scored[i].target)+SHARED_EMBARGO<=issued);
 const folds=[];
 for(const i of scored.map((_,j)=>j).slice(Math.floor(scored.length*.8))){
  const r=scored[i],train=eligible(time(r.issued));if(train.length<8)continue;
  const predictions=Object.fromEntries(MODELS.map(key=>[key,sharedPredict(sharedFit(scored,features,train,key),features[i],r[key])]));
  const own_only_predictions=Object.fromEntries(MODELS.map(key=>[key,sharedPredict(sharedFit(scored,ownFeatures[key],train,key),ownFeatures[key][i],r[key])]));
  folds.push({target:r.target,issued:r.issued,tick:r.tick,actual:r.actual,
              train_count:train.length,train_last_target:scored[train.at(-1)].target,predictions,own_only_predictions});
 }
 if(!folds.length)throw Error('No issue-time-eligible shared-memory evaluation folds');
 const metrics=Object.fromEntries(MODELS.map(key=>{
  const raw=folds.map(f=>scored.find(r=>r.target===f.target)[key]-f.actual);
  const trained=folds.map(f=>f.predictions[key]-f.actual);
  const own=folds.map(f=>f.own_only_predictions[key]-f.actual);
  return [key,{cases:folds.length,baseline_mae:mean(raw.map(Math.abs)),
               own_only_mae:mean(own.map(Math.abs)),
               shared78_mae:mean(trained.map(Math.abs)),
               shared78_rmse:Math.sqrt(mean(trained.map(v=>v*v)))}];
 }));
 const available=eligible(time(card.as_of_utc));
 const learners=available.length>=8?Object.fromEntries(MODELS.map(key=>[key,sharedFit(scored,features,available,key)])):{};
 const next=pending.filter(r=>time(r.target)>time(card.as_of_utc)).at(-1);
 let current=null;
 if(next){const train=eligible(time(next.issued));if(train.length>=8){
  const z=sharedState(scored,time(next.issued));
  current={issued:next.issued,target:next.target,tick:next.tick,train_count:train.length,
           train_last_target:scored[train.at(-1)].target,
           predictions:Object.fromEntries(MODELS.map(key=>[key,sharedPredict(sharedFit(scored,features,train,key),z,next[key])])),
           status:'historical research replay; not a precommitted E5 forecast'};
 }}
 return {schema:'CITY-E47-SHARED-MEMORY-REPLAY-1',dimension:78,protected_dimension:47,
         shell_multiplicities:[1,9,28,27,13],spectral_radius:15/17,publishers:[...MODELS],
         scored_window:scored.length,folds,metrics,learners,current,
         scope:'Read-only four-predictor historical research replay; diagonal 78D Casimir-complement memory; four independently fitted ridge readouts. No sealed predictor mutation, full-carrier quantum run, remote silo write, new agent or process-isolation guarantee.',
         qualification:'Target+1h is an assumed release proxy, not verified label publication time. Retrospective accuracy is not prospective validation.'};
}
