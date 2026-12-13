import {readFileSync,writeFileSync} from 'node:fs';
import {filter,samples} from '../docs/js/nlm.mjs';
const model=process.env.STUDIO64_CASE||'seashell';
if(!['seashell','electrician','sunscreen'].includes(model)) throw Error(model);
const dir=model==='seashell'?'docs/assets/':'docs/'+model+'/assets/';
const g=new Float32Array(new Uint8Array(readFileSync(dir+'uv/field-64.bin')).buffer);
const src=samples(64,g), params={patch:9,search:11,h:18}, results={params};
for(const key of ['nlm','adaptive']){
  const runs=[];
  for(let k=0;k<7;k++){
    const t=performance.now();
    const {out,hist}=filter(src,64,g,params,key==='adaptive');
    const ms=performance.now()-t;
    if(k>1)runs.push(ms);
    if(k===6){
      writeFileSync(dir+'metrics/'+key+'.rgba',out);
      results[key]={hist,runs,median_ms:[...runs].sort((a,b)=>a-b)[2]};
    }
  }
}
console.log(results);
writeFileSync(dir+'metrics/filters.json',JSON.stringify(results,null,2));
