const $=id=>document.getElementById(id);
const icons={
 code:'M8 6 2 12l6 6M16 6l6 6-6 6M14 3l-4 18',arrow:'M5 19 19 5M6 5h13v13',
 file:'M14 2H5v20h14V7l-5-5v5h5M12 10v8m-3-3 3 3 3-3',
 down:'M12 3v12m-5-5 5 5 5-5M3 16v5h18v-5',book:'M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15',
 cube:'M12 2 2.5 7.5v10L12 23l9.5-5.5v-10L12 2Zm0 21V13L2.5 7.5M12 13l9.5-5.5',
 link:'M10 14l4-4M7 11l-3 3a4 4 0 0 0 6 6l3-3M17 13l3-3a4 4 0 0 0-6-6l-3 3',
 mouse:'M12 2a7 7 0 0 0-7 7v6a7 7 0 1 0 14 0V9a7 7 0 0 0-7-7zm0 4v5',
 reset:'M3 4v6h6M3 10a9 9 0 1 1 1 6',layers:'M12 2 1 8l11 6 11-6-11-6ZM2 13l10 5 10-5M2 17l10 5 10-5',
 sliders:'M3 5h5m4 0h9M3 12h10m4 0h4M3 19h3m4 0h11M8 3v4h4V3zM13 10v4h4v-4zM6 17v4h4v-4z',
 upload:'M12 16V3m-5 5 5-5 5 5M3 16v5h18v-5',play:'M6 3v18l15-9z',chart:'M3 3v18h18M8 16v-5m5 5V5m5 11V8'};
const meta=document.body.dataset;
const keys=['high','low','nlm','adaptive'],titles=['Original','Reprojected','Conventional NLM','Adaptive NLM'];
const label=i=>'ABCD'[i]+' · '+titles[i];
$('models').innerHTML=keys.map((key,i)=>`<article><div class="modeltop"><span class="letter">${'ABCD'[i]}</span>${titles[i]}${i===3?'<span class="tag">Experimental</span>':''}</div>
<div class="stage" id="${key}"><output>Loading…</output></div>
<div class="modelbottom">${i?'224 tris · 64 × 64':meta.count+' tris · '+meta.side+'²'}<a class="download" download="${meta.case}-${key}.glb" href="assets/models/${key}.glb" title="Download ${titles[i]} GLB" aria-label="Download ${titles[i]} GLB"><i data-icon="down"></i></a></div></article>`).join('');
document.querySelectorAll('i[data-icon]').forEach(i=>i.innerHTML=`<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.75"><path d="${icons[i.dataset.icon]}"/></svg>`);
$('about').onclick=()=>$('method').showModal();
function current(){
  const links=[...document.querySelectorAll('nav a')];
  const active=links.filter(l=>document.querySelector(l.hash).getBoundingClientRect().top<140).pop()||links[0];
  links.forEach(l=>l.classList.toggle('active',l===active));
}
window.addEventListener('scroll',current,{passive:true});current();
const maps={
 'UV layout':['Drag the scrollbars after zooming to inspect triangle edges. The source and reduced meshes use different coordinates.',['uv/high-layout','Original · '+meta.count+' triangles'],['uv/low-layout','Reduced · 224 triangles']],
 'Textures':['Base color in each model. Only B, C and D share an atlas. Magnification uses nearest-neighbor sampling.',...keys.map((k,i)=>['textures/'+k,label(i)])],
 'Islands & masks':['Colors separate connected UV regions. White shows coverage. The bake mask counts partial footprints, including texels whose centers miss the mesh.',['uv/high-islands','Source islands'],['uv/high-mask','Source center mask'],['uv/low-islands','Reduced islands'],['uv/mask','64² bake mask']],
 'Distortion':['Blue means proportional area. Orange marks larger changes, reaching full intensity at an eightfold expansion or contraction.',['uv/high-stretch','Original area distortion'],['uv/low-stretch','Reduced area distortion']],
 'Bleeding':['A 3 × 3 box filter pulls black into unpadded edges. Compare the same filter after extending the nearest covered colors.',['uv/unpadded','Unpadded input'],['uv/bleed','Black edge bleed'],['textures/low','Padded input'],['uv/guard','Guarded edges']]
};
let zoom=1;
function magnify(f){
  zoom=f;
  for(const im of $('maps').querySelectorAll('img')) im.style.width=f===0?im.naturalWidth+'px':100*f+'%';
  $('fit').textContent=f===0?'Fit':f===1?'Fit':'Fit · '+f+'×';
}
$('fit').onclick=()=>magnify(1);$('pixel').onclick=()=>magnify(0);
$('plus').onclick=()=>magnify(Math.min(16,(zoom||1)*2));
$('minus').onclick=()=>magnify(Math.max(1,(zoom||1)/2));
for(const [key,[note,...images]] of Object.entries(maps)){
  const b=document.createElement('button');b.textContent=key;$('tabs').append(b);
  b.onclick=()=>{
    Array.from($('tabs').children).forEach(x=>x.classList.toggle('selected',x===b));
    $('uvnote').textContent=note;
    $('maps').style.setProperty('--cols',images.length);
    $('maps').innerHTML=images.map(([path,title])=>`<figure><div class="map"><img alt="${title}" src="assets/${path}.png"></div><figcaption>${title}</figcaption></figure>`).join('');
    for(const im of $('maps').querySelectorAll('img'))im.onload=()=>{if(!zoom)im.style.width=im.naturalWidth+'px'};
    magnify(1);
  }
}
$('tabs').firstChild.click();
function options(id,values,initial){
  $(id).innerHTML=values.map(x=>`<option value="${x}">${id==='angle'?x*45+'°':x+' × '+x}</option>`).join('');
  $(id).value=initial;
}
options('res',[32,64,128,256],64);options('patch',[3,5,7,9],9);options('search',[7,11,15,21,25],11);
options('angle',[0,1,2,3,4,5,6,7],0);
$('angle').onchange=()=>$('views').innerHTML=keys.map((k,i)=>`<figure><img src="assets/figures/${k}-${$('angle').value}.png" alt="${titles[i]} render"><figcaption>${label(i)}</figcaption></figure>`).join('');
$('angle').onchange();
$('h').oninput=()=>$('strength').textContent=$('h').value;
let worker,source,custom=false;
function stop(){
  worker?.terminate();worker=null;$('run').textContent='Run NLM';
}
function show(title){
  const fig=document.createElement('figure'),cap=document.createElement('figcaption'),c=document.createElement('canvas');
  cap.textContent=title;fig.append(c,cap);$('sim').append(fig);return c;
}
function run(){
  stop();$('sim').replaceChildren();
  const n=+$('res').value,params={patch:+$('patch').value,search:+$('search').value,h:+$('h').value};
  const input=show('Input · '+source.width+' × '+source.height);
  input.width=source.width;input.height=source.height;
  input.getContext('2d').drawImage(source,0,0);
  let pixels=null;
  if(custom){
    const c=document.createElement('canvas');c.width=c.height=n;
    const ctx=c.getContext('2d');ctx.imageSmoothingQuality='high';ctx.fillStyle='white';ctx.fillRect(0,0,n,n);
    ctx.drawImage(source,0,0,n,n);pixels=ctx.getImageData(0,0,n,n).data;
  }
  worker=new Worker(new URL('worker.js',import.meta.url),{type:'module'});
  $('run').textContent='Cancel';
  let summary=n+'² · patch '+params.patch+' · search '+params.search+' · h '+params.h+(custom?' · Image only, scaled to square':' · Island mask on');
  $('status').textContent=summary+' · Loading…';
  worker.onerror=()=>{stop();$('status').textContent='Worker failed. Reload and try again.'};
  worker.onmessage=({data:d})=>{
    if(d.done||d.error){stop();$('status').textContent=d.error||summary;return}
    if(d.stage){$('status').textContent=summary+' · Running '+d.stage+'…';return}
    if(d.ms!=null)summary+=' · '+d.label+' '+d.ms.toFixed(1)+' ms';
    const c=show(d.label);c.width=c.height=n;c.getContext('2d').putImageData(new ImageData(d.img,n,n),0,0);
  };
  worker.postMessage({field:new URL('assets/uv/field-'+n+'.bin',document.baseURI).href,n,params,pixels,choice:$('methodChoice').selectedIndex});
}
$('run').onclick=()=>{if(worker){stop();$('status').textContent='Cancelled'}else if(source)run()};
let loadId=0;
async function use(file,choice=0){
  const id=++loadId;stop();
  const img=new Image();const url=file?URL.createObjectURL(file):'assets/textures/bake.png';
  img.src=url;
  try{
    await img.decode();if(id!==loadId)return;
    source=img;custom=!!file;
    $('methodChoice').selectedIndex=custom?1:choice;$('methodChoice').disabled=custom;
    run();
  }catch(e){$('status').textContent='Cannot read this image. Try a PNG or JPEG.'}
  finally{if(file)URL.revokeObjectURL(url)}
}
$('upload').onchange=e=>{if(e.target.files[0])use(e.target.files[0])};
$('shell').onclick=()=>{$('upload').value='';use()};use();
import {study} from './study.js';
study((patch,choice)=>{
  $('upload').value=''; $('res').value=64; $('patch').value=patch;
  $('search').value=21; $('strength').textContent=$('h').value=18;
  location.hash='simulator';
  use(null,choice);
});
const get=name=>fetch('assets/metrics/'+name+'.json').then(r=>r.json());
Promise.all(['results','filters','preparation'].map(get)).then(([data,f,b])=>{
  const fmt=n=>n.toLocaleString('en-US');
  $('numbers').innerHTML=keys.map((key,i)=>{
    const d=data[key];
    return '<tr>'+[label(i),fmt(d.triangles),fmt(d.vertices),i ? '1 × 64²' : meta.maps,fmt(d.rgb_bytes),fmt(d.glb_bytes),d.psnr?.toFixed(3),d.ssim?.toFixed(5),d.mae?.toFixed(2)].map(v=>'<td>'+(v??'—')+'</td>').join('')+'</tr>';
  }).join('');
  const uv=d=>(100*d.coverage).toFixed(2)+'%';
  $('timing').textContent=`Texel centers cover ${uv(data.high)} of the source atlas and ${uv(data.low)} of the reduced atlas. Mean absolute log₂ area distortion is ${data.high.area_error_bits.toFixed(3)} and ${data.low.area_error_bits.toFixed(3)} respectively. Mesh preparation took ${b.mesh_s.toFixed(2)} s and baking ${b.bake_s.toFixed(2)} s. Median filter times over five runs were ${f.nlm.median_ms.toFixed(1)} ms for conventional and ${f.adaptive.median_ms.toFixed(1)} ms for adaptive NLM (9 × 9 maximum, 11 × 11 search, h = 18).`;
});
