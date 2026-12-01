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
console.log('PASS CITY-WORLD-BROWSER: ES module syntax, dependencies, bus, DEM provenance');
