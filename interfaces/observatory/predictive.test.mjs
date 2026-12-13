import {readFile,writeFile} from 'node:fs/promises';import assert from 'node:assert/strict';import {runTraining,rowsFromScorecard} from './predictive.mjs';
const snap=JSON.parse(await readFile(new URL('./grid-training-snapshot.json',import.meta.url),'utf8'));
const carrier=JSON.parse(await readFile(new URL('./qgnn-data.json',import.meta.url),'utf8'));
const r=runTraining(snap.scorecard,carrier,{mode:'committed snapshot',git_blob_sha:snap.git_blob_sha});
assert.equal(r.carrier_dimension,47);assert.equal(r.scored_count,42);assert.equal(Object.keys(r.metrics).length,10);assert.ok(r.folds.length>=8);assert.ok(r.max_quantum_norm_error<1e-9);
for(const f of r.folds){assert.ok(Date.parse(f.train_last_target)+3600000<=Date.parse(f.issued));assert.ok(Object.values(f.predictions).every(Number.isFinite));}
assert.deepEqual(r,runTraining(snap.scorecard,carrier,{mode:'committed snapshot',git_blob_sha:snap.git_blob_sha}));
const altered=structuredClone(snap.scorecard);const pending=altered.recent.find(x=>x.status==='pending');pending.actual='123456';assert.equal(rowsFromScorecard(altered).find(x=>x.target===pending.target).actual,null);assert.deepEqual(r,runTraining(altered,carrier,{mode:'committed snapshot',git_blob_sha:snap.git_blob_sha}));

const shared=r.shared_memory;
assert.equal(shared.schema,'CITY-E47-SHARED-MEMORY-REPLAY-1');
assert.equal(shared.dimension,78);
assert.equal(shared.protected_dimension,47);
assert.equal(shared.spectral_radius,15/17);
assert.deepEqual(shared.publishers,['candidate','temporal_linear','e47_memory','persistence']);
for(const [key,model] of Object.entries(shared.learners)){assert.equal(model.weights_78.length,78,key);assert.ok(model.weights_78.every(Number.isFinite),key);assert.ok(Number.isFinite(model.intercept_1000));}
for(const f of shared.folds){assert.ok(Date.parse(f.train_last_target)+3600000<=Date.parse(f.issued));assert.ok(Object.values(f.predictions).every(Number.isFinite));}
for(const f of shared.folds)assert.ok(Object.values(f.own_only_predictions).every(Number.isFinite));
for(const m of Object.values(shared.metrics))assert.ok(Number.isFinite(m.own_only_mae));
const tampered=structuredClone(snap.scorecard);
tampered.recent.filter(x=>x.status==='scored').sort((a,b)=>Date.parse(a.target)-Date.parse(b.target)).at(-1).actual='999999';
assert.deepEqual(runTraining(tampered,carrier,{mode:'committed snapshot',git_blob_sha:snap.git_blob_sha}).shared_memory.folds[0],shared.folds[0],'later label must not affect earlier prediction');

console.log(JSON.stringify(r,null,2));if(process.argv.includes('--write'))await writeFile(new URL('./grid-training-receipt.json',import.meta.url),JSON.stringify(r,null,2)+'\n');
