// Fixed search window, common h and immutable field. Interleave configurations.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {filter,samples} from '../docs/js/nlm.mjs';
import assert from 'node:assert/strict';
const jobs=[];
for(const id of ['seashell','electrician','sunscreen']){
  const base=id==='seashell'?'docs/assets':'docs/'+id+'/assets';
  const field=new Float32Array(Uint8Array.from(readFileSync(base+'/uv/field-64.bin')).buffer);
  const src=samples(64,field);
  const dir=base+'/sweep';
  mkdirSync(dir,{recursive:true});
  for(const patch of [3,5,7,9])for(const method of ['nlm','adaptive','guided']){
    // At a cap of 3 the adaptive choice and the fixed guided patch coincide.
    if(method==='guided' && patch===3)continue;
    jobs.push({id,dir,field,src,method,patch,runs:[]});
  }
}
for(let round=0;round<7;round++){
  for(let j=0;j<jobs.length;j++){
    const job=jobs[(j*13+round*7)%jobs.length];
    const {src,field,method,patch,dir}=job;
    const params={search:21,h:18,patch,fixedGuide:method==='guided'};
    const start=performance.now();
    const {out,hist}=filter(src,64,field,params,method!=='nlm');
    const ms=performance.now()-start;
    if(round===0)job.first=out;
    else assert.deepEqual(out,job.first);
    if(round>=2)job.runs.push(ms);
    if(round===6){
      const path=dir+'/'+method+'-'+patch;
      writeFileSync(path+'.rgba',out);
      writeFileSync(path+'.json',JSON.stringify({method,patch,search:21,h:18,hist,runs:job.runs,median_ms:[...job.runs].sort((a,b)=>a-b)[2]},null,2));
    }
  }
  console.log('Completed round',round+1,'of 7');
}
