import {difference} from './nlm.mjs';

const el=id=>document.getElementById(id);
const label=['Seashell','Electrician','Sunscreen'];
async function pixels(url){
  const image=new Image();
  image.src=url;
  await image.decode();
  const c=document.createElement('canvas');c.width=c.height=512;
  const ctx=c.getContext('2d');ctx.drawImage(image,0,0);
  return ctx.getImageData(0,0,512,512).data;
}

export async function study(rerun){
  const id=document.body.dataset.case;
  const title=label.find(n=>n.toLowerCase()===id);
  for(const a of el('study-models').children)if(a.textContent===title)a.setAttribute('aria-current','page');
  for(let i=0;i<8;i++)el('yaw').add(new Option((45*i)+'°',i));
  const names=['nlm','adaptive','guided'];
  let rows;
  try{
    const res=await fetch('assets/sweep/results.json');
    if(!res.ok)throw Error('Study unavailable');
    rows=(await res.json()).rows;
  }catch{
    el('takeaway').textContent='The measurements could not load. Refresh to retry.';
    return;
  }
  function update(){
    const arm=el('arm').value,adaptive=arm==='adaptive',mode=el('look').selectedIndex;
    const view=el('yaw').selectedIndex,grid=el('patch-grid');
    const plain=rows[0];
    const candidates=[3,5,7,9].map(p=>rows.find(r=>r.patch===p&&r.method===(arm==='guided'&&p===3?'adaptive':arm)));
    const best=candidates.reduce((a,b)=>a.psnr>b.psnr?a:b);
    el('yaw').disabled=mode===1;
    el('patch-heading').textContent=adaptive?'Patch cap':'Patch';
    el('rule').textContent=adaptive?'Each width caps the adaptive patch. Bend and UV distortion can shrink it locally.':
      arm==='guided'?'Width stays fixed. We add geometric penalties to the color distance.':
      'Only the patch width changes. We compare RGB patches within the same UV island.';
    el('takeaway').textContent=title+' · '+best.patch+' × '+best.patch+(adaptive?' maximum':'')+
      ' gave the highest mean PSNR in this series. It scored '+Math.abs(best.psnr-plain.psnr).toFixed(4)+
      ' dB '+(best.psnr>plain.psnr?'above':'below')+' plain reprojection.';
    grid.replaceChildren();
    const table=el('study-data');table.replaceChildren();
    const low='assets/figures/low-'+view+'.png';
    const baseline=mode===2?pixels(low):null;
    for(const r of [plain,...candidates]){
      const width=r.patch?r.patch+' × '+r.patch:'Plain';
      const file=r.patch?'w21-'+r.key:'low';
      const png='assets/textures/'+file+'.png';
      const img=r.patch?'assets/sweep/'+r.key+'-'+view+'.png':low;
      const fig=document.createElement('figure');
      const cap=document.createElement('figcaption');
      cap.innerHTML='<strong>'+width+'</strong><span>'+r.psnr.toFixed(4)+' dB</span>';
      if(r===best)fig.className='leader';
      if(mode===2){
        const c=document.createElement('canvas');c.width=c.height=512;fig.append(c);
        c.setAttribute('aria-label',width+' absolute change from the unfiltered render times eight');
        Promise.all([baseline,pixels(img)]).then(([src,dst])=>{
          c.getContext('2d').putImageData(new ImageData(difference(src,dst),512,512),0,0);
        }).catch(()=>c.replaceWith('Image unavailable'));
      }else{
        const im=new Image();im.alt=width+' '+(mode?'atlas':'matched render');
        im.src=mode?png:img;
        if(mode)im.style.imageRendering='pixelated';
        fig.append(im);
      }
      fig.append(cap);
      const links=document.createElement('div');
      function fileLink(path,text,name){
        const a=document.createElement('a');a.textContent=text;a.href=path;
        a.download=id+'-'+name;a.setAttribute('aria-label',width+' '+text);links.append(a);
      }
      fileLink('assets/models/'+file+'.glb','GLB',file+'.glb');
      fileLink(png,'Texture',file+'.png');
      fileLink(img,'View',file+'-'+view*45+'.png');
      fig.append(links);grid.append(fig);
      const tr=table.insertRow();
      for(const text of [width,r.psnr.toFixed(4),r.ssim.toFixed(6),r.mae.toFixed(4),r.edge_mae.toFixed(5),r.median_ms?.toFixed(1)??'—']){
        tr.insertCell().textContent=text;
      }
      const cell=tr.insertCell();
      if(r.patch){
        const button=document.createElement('button');button.textContent='Run '+r.patch+' × '+r.patch;
        button.onclick=()=>rerun(r.patch,names.indexOf(arm)+1);
        cell.append(button);
      }else cell.textContent='Control';
      if(r===best)tr.className='leader';
    }
    el('supports').innerHTML=adaptive?'<h3>Actual widths by texel</h3><p>Covered texels assigned to each width before clipping at UV boundaries.</p>'+
      candidates.map(r=>'<div class="dist"><b>Cap '+r.patch+'</b>'+r.hist.map((n,i)=>'<span>'+ (3+2*i)+'² · '+n+'</span>').join('')+'</div>').join(''):'';
  }
  for(const id of ['arm','look','yaw'])el(id).onchange=update;
  update();
}
