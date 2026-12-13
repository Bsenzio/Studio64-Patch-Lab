import {readFileSync,readdirSync} from 'node:fs';
import validator from 'gltf-validator';
import assert from 'node:assert/strict';
import {filter,samples} from '../docs/js/nlm.mjs';
for(const dir of ['docs/','docs/electrician/','docs/sunscreen/']) for(const name of ['high','low','nlm','adaptive','repaired',...readdirSync(dir+'assets/models/neural').map(n=>'neural/'+n.slice(0,-4)),...readdirSync(dir+'assets/models').filter(n=>n.startsWith('w21-')).map(n=>n.slice(0,-4))]){
  if(name==='repaired' && dir!=='docs/electrician/')continue;
  const report=await validator.validateBytes(new Uint8Array(readFileSync(dir+'assets/models/'+name+'.glb')));
  console.log(dir,name,report.issues.numErrors,'errors',report.issues.numWarnings,'warnings',report.issues.messages.filter(m=>m.severity<2).map(m=>m.code));
  if(name==='high' && dir==='docs/electrician/'){
    // Source SHA is pinned by tests/check.py. Only the two documented errors are expected.
    assert.equal(report.issues.numErrors,2);
    assert.deepEqual(report.issues.messages.filter(m=>m.severity===0).map(m=>m.code),
      ['ACCESSOR_VECTOR3_NON_UNIT','ACCESSOR_VECTOR3_NON_UNIT']);
  }else assert.equal(report.issues.numErrors,0);
  if(!['high','repaired'].includes(name))assert.equal(report.issues.numWarnings,0);
}
// Even extremely strong filtering may not mix neighboring chart colors.
const g=new Float32Array(4*11);
for(let i=0;i<4;i++)g.set([1+i%2,255*(i%2),90,60,0,0,1,0,0,0,i],11*i);
const data=samples(2,g);
for(const adaptive of [false,true])
  assert.deepEqual(filter(data,2,g,{patch:9,search:25,h:255},adaptive).out,data);
console.log('Cross-island isolation passed');
