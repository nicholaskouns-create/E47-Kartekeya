import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const dir=path.dirname(fileURLToPath(import.meta.url));
const html=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const scripts=[...html.matchAll(/<script type="module">([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length,1,'single ES module script');
const js=scripts[0][1];
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'city-world-smoke-'));
try {
  const filepath=path.join(temp,'app.mjs');
  fs.writeFileSync(filepath,js);
  const run=spawnSync(process.execPath,['--check',filepath],{encoding:'utf8'});
  assert.equal(run.status,0,run.stderr);
} finally {fs.rmSync(temp,{recursive:true,force:true})}
for(const [,local] of js.matchAll(/\bfrom\s+['"]([^'"]+)['"]/g)) {
  if(local.startsWith('.'))assert.ok(fs.existsSync(path.resolve(dir,local)),'module exists: '+local);
}
assert.ok(html.includes('installWorldBinding'),'existing bus used');
assert.ok(html.includes('decompose'),'spectral module used');
assert.ok(js.includes("o.procedural===true"),'synthetic data not silently treated as measured');
const template=JSON.parse(fs.readFileSync(path.join(dir,'measured-heightfield-example.json'),'utf8'));
assert.equal(template.procedural,true,'example is visibly synthetic');

const failurePage=fs.readFileSync(path.join(dir,'failures/index.html'),'utf8');
const failureJS=[...failurePage.matchAll(/<script type="module">([\\s\\S]*?)<\\/script>/g)];
assert.equal(failureJS.length,1,'single failure observatory module');
{
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'city-failure-smoke-'));
 try{
  const filepath=path.join(temp,'archive.mjs');
  fs.writeFileSync(filepath,failureJS[0][1]);
  const check=spawnSync(process.execPath,['--check',filepath],{encoding:'utf8'});
  assert.equal(check.status,0,check.stderr);
 }finally{fs.rmSync(temp,{recursive:true,force:true})}
}
const failures=JSON.parse(fs.readFileSync(path.join(dir,'../../data/city-failure-negative-controls.json'),'utf8'));
const dated=JSON.parse(fs.readFileSync(path.join(dir,'../../data/city-clock-reconciliation-sources.json'),'utf8'));
assert.equal(failures.failure_records.length,12,'twelve preserved historical failures');
assert.ok(failures.failure_records.every(x=>x.negative_example_label&&x.verification_status&&x.preserve_original===true));
assert.ok(dated.records.length>=9&&dated.records.every(x=>x.date&&x.source_id&&x.old&&x.replacement),'Drive corrections remain dated and typed');
console.log('PASS CITY-FAILURE-OBSERVATORY: module syntax, archival family completeness, dated provenance');

console.log('PASS CITY-WORLD-BROWSER: ES module syntax, dependencies, bus, DEM provenance');
