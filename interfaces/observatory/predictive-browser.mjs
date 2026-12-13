import {runTraining,SOURCE} from './predictive.mjs';
import {loadCarrier} from './qgnn.mjs';
const snapshot=new URL('./grid-training-snapshot.json',import.meta.url);
async function read(url){const r=await fetch(url,{cache:'no-cache'});if(!r.ok)throw Error('HTTP '+r.status);return r.text();}
let last=null, busy=null;
export async function refreshPredictive(){
 if(busy)return busy;
 busy=(async()=>{let card,source;try{const raw=await read(SOURCE);card=JSON.parse(raw);source={mode:'live public scorecard'};if(card.schema!=='GRID-E5-scorecard-v1')throw Error('schema');}catch(e){const x=JSON.parse(await read(snapshot));card=x.scorecard;source={mode:'committed snapshot',git_blob_sha:x.git_blob_sha};}
 const out=runTraining(card,await loadCarrier(),source);last=out;
 void import('https://nicholaskouns-create.github.io/latent/circuit.mjs').then(m=>{m.mountCircuit(document.getElementById('predictive-fabric'),'GRID');m.publish('GRID',out);}).catch(()=>{});
 if(typeof window!=='undefined')window.dispatchEvent(new CustomEvent('city:predictive-receipt',{detail:structuredClone(out)}));return structuredClone(out);
 })().finally(()=>{busy=null;});return busy;
}
const names={candidate:'Harmonic / weather',temporal_linear:'E4 trend',e47_memory:'E47 memory',persistence:'Persistence',candidate_calibrated:'Harmonic + residual',temporal_linear_calibrated:'Trend + residual',e47_memory_calibrated:'Memory + residual',persistence_calibrated:'Persistence + residual',neural:'Neural residual',qgnn_neural:'QGNN + neural residual'};
export function mountPredictive(root){
 if(!root)return;const $=id=>root.querySelector('[data-predictive="'+id+'"]');
 const status=$('status'),body=$('rows'),input=$('input'),output=$('output');
 const td=(tr,v)=>{let e=document.createElement('td');e.textContent=v;tr.append(e);};
 function show(r){status.textContent=r.scored_count+' scored cases · '+r.folds.length+' chronological test cases · '+r.source.mode+' · '+r.source.as_of_utc;body.replaceChildren();for(const [k,m] of Object.entries(r.metrics)){let tr=document.createElement('tr');td(tr,names[k]??k);td(tr,m.mae.toFixed(1));td(tr,m.rmse.toFixed(1));body.append(tr);}for(const [k,m] of Object.entries(r.shared_memory?.metrics??{})){let own=document.createElement('tr');td(own,'Own-memory · '+(names[k]??k)+' (control)');td(own,m.own_only_mae.toFixed(1));td(own,'—');body.append(own);let tr=document.createElement('tr');td(tr,'Shared Q78 · '+(names[k]??k)+' (historical replay)');td(tr,m.shared78_mae.toFixed(1));td(tr,m.shared78_rmse.toFixed(1));body.append(tr);}
 input.value=r.current?JSON.stringify({issued:r.current.issued,target:r.current.target,tick:r.current.tick,...r.current.inputs},null,2):'No pending target at scorecard time.';
 output.value=JSON.stringify(r.current??{status:'No pending target available'},null,2);
 $('download').disabled=false;$('norm').textContent='47D simulation · max norm error '+r.max_quantum_norm_error.toExponential(2);
 }
 async function run(){status.textContent='Loading scored observations and training locally…';$('run').disabled=true;try{show(await refreshPredictive());}catch(e){status.textContent='Training unavailable: '+e.message;}finally{$('run').disabled=false;}}
 $('run').addEventListener('click',run);$('download').addEventListener('click',()=>{if(!last)return;const u=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='city-predictive-receipt.json';a.click();URL.revokeObjectURL(u);});
 // Read-only task-local API; callers receive a copy, never runtime credentials or dispatch authority.
 window.cityPredictive=Object.freeze({schema:'CITY-LOCAL-PREDICTIVE-1',train:refreshPredictive,getReceipt:()=>last?structuredClone(last):null});
 let start=()=>{if(document.visibilityState==='visible')run();};start();
 const timer=setInterval(()=>{if(document.visibilityState==='visible'&&!busy)run();},300000);
 window.addEventListener('pagehide',()=>clearInterval(timer),{once:true});
}
mountPredictive(document.getElementById('predictive-fabric'));
