import {readFileSync} from 'node:fs';
import validator from 'gltf-validator';
import assert from 'node:assert/strict';
import {filter,samples} from '../docs/js/nlm.mjs';
for(const name of ['high','low','nlm','adaptive']){
  const report=await validator.validateBytes(new Uint8Array(readFileSync('docs/assets/models/'+name+'.glb')));
  console.log(name,report.issues.numErrors,'errors',report.issues.numWarnings,'warnings');
  assert.equal(report.issues.numErrors,0);
  if(name!=='high')assert.equal(report.issues.numWarnings,0);
}
// Even extremely strong filtering may not mix neighboring chart colors.
const g=new Float32Array(4*11);
for(let i=0;i<4;i++)g.set([1+i%2,255*(i%2),90,60,0,0,1,0,0,0,i],11*i);
const data=samples(2,g);
for(const adaptive of [false,true])
  assert.deepEqual(filter(data,2,g,{patch:9,search:25,h:255},adaptive).out,data);
console.log('Cross-island isolation passed');
