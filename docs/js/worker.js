import {filter,samples,difference} from './nlm.mjs';
self.onmessage=async ({data:{n,params,pixels,choice,field}})=>{
  try{
    let g=null;
    if(!pixels){
      const res=await fetch(field);
      if(!res.ok)throw Error('Geometry data unavailable');
      g=new Float32Array(await res.arrayBuffer());
      if(g.length!==n*n*11)throw Error('Incomplete geometry data');
    }
    const src=samples(n,g,pixels);
    postMessage({label:'Downsample · '+n+'²',img:src});
    params.fixedGuide=choice===3;
    for(const adaptive of (choice===0 ? [false,true] : [choice>=2])){
      const name=params.fixedGuide?'Fixed + geometry':adaptive?'Adaptive':'Conventional';
      postMessage({stage:name});
      const t=performance.now();
      const {out}=filter(src,n,g,params,adaptive);
      const ms=performance.now()-t;
      postMessage({label:name+' NLM',img:out,ms});
      postMessage({label:name+' Δ ×8',img:difference(src,out)});
    }
    postMessage({done:true});
  }catch(e){postMessage({error:e.message})}
};
