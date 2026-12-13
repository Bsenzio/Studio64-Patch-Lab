const $=id=>document.getElementById(id)
const query=new URLSearchParams(location.search)
const cases=['seashell','electrician','sunscreen'],labels=['Seashell','Electrician','Sunscreen']
const k=Math.max(0,cases.indexOf(query.get('model'))),model=cases[k],n=query.get('n')==='32'?32:64
const root=k?'../'+model+'/':'../',a=root+'assets/',tex=a+'textures/neural/'
const names=['Reference','Area bake','Standard NLM','Adaptive NLM','Residual CNN','Self-attention','Geo attention','CNN + geo attention']
const ids=names.map((_,i)=>i?'m'+(i-1):'high')
const get=async url=>{const r=await fetch(url);if(!r.ok)throw Error(url);return r.json()}
const [all,stats,prep,imports,runs]=await Promise.all(['results.json',a+'metrics/results.json',a+'metrics/preparation.json','workshop/imports.json','interleaved.json'].map(get))
const imp=imports.filter(x=>x.case===model)
document.body.dataset.scale=k===1?2:1
const link=(m,j,title,active)=>`<a class="btn" href="?model=${m}&n=${j}" ${active?'aria-current="page"':''}>${title}</a>`
$('cases').innerHTML=cases.map((s,i)=>link(s,n,labels[i],s===model)).join('')
$('sizes').innerHTML=[32,64].map(j=>link(model,j,j+' × '+j,j===n)).join('')+'<small>RGB8 · '+n*n*3/1024+' KiB</small>'
$('back').href=root+'#patches'
const row=id=>{
 const match=r=>r.case===model&&r.n===n&&r.key===id
 return {...all.find(match),...runs.find(match)}
}
const opt=names.map((name,i)=>`<option value="${ids[i]}">${i?'M'+(i-1)+' · ':''}${name}</option>`).join('')
$('before').innerHTML=$('after').innerHTML=opt
$('after').value='m6'
$('yaw').innerHTML=Array.from({length:8},(_,i)=>`<option value="${i}">${i*45}°</option>`).join('')
function compare(){
  const view=id=>a+(id==='high'?'figures/high':'neural/'+id+'-'+n)+'-'+$('yaw').value+'.png'
  $('left').src=view($('before').value)
  $('right').src=view($('after').value)
}
$('before').onchange=$('after').onchange=$('yaw').onchange=compare
$('slide').oninput=()=>$('split').style.setProperty('--pos',$('slide').value+'%')
compare()
const rgb=id=>id==='high'?a+'textures/high.png':tex+id+'-'+n+'.png'
const fix=(v,d=3)=>v==null?"—":v.toFixed(d)
const number=x=>x.toLocaleString('en-US')
$('cards').innerHTML=ids.map((id,i)=>{
 const r=row(id),url=a+'models/'+(i?'neural/'+id+'-'+n:'high')+'.glb',uv=a+'uv/'+(i?'low':'high')+'-layout.png'
 return `<article><div class="modeltop"><span class="letter">${i?id.toUpperCase():'HD'}</span>${names[i]}</div>
 <div class="stage" id="${id}" data-src="${url}"><output>Loading…</output></div>
 <div class="meta"><div>${i?'224':number(stats.high.triangles)} tris · ${i?n:stats.high.side}² · ${i?n*n*3/1024+' KiB':stats.high.rgb_bytes/1048576+' MiB (all maps)'}</div>
 <div>${i?fix(r.ms)+' ms · '+fix(r.psnr)+' dB · '+fix(r.ssim,5):'Source · '+fix(imp[0].seconds,3)+' s import'}</div>
 <div>${i>3?'Trained · '+fix(r.train_s,2)+' s':i?'Offline · no training':'Fidelity reference'}</div>
 <div class="links"><a href="${url}" download>GLB ↓</a><a href="${rgb(id)}" download>Texture ↓</a><a href="${uv}">UV ↗</a></div>
 ${i?'<div class="links">'+(n===64?['ci4']:['ci4','ci8','rgba16']).map(fmt=>'<a download href="'+a+'n64/neural/'+id+'-'+n+'.'+fmt+'.sprite">'+fmt.toUpperCase()+' ↓</a>').join('')+'</div>':''}</div></article>`
}).join('')
const m1=row('m1'),m6=row('m6')
$('timing').textContent=`Mesh preparation and UVs took ${fix(prep.mesh_s)} s. Baking and downsampling took ${fix(prep.bake_s)} s. At ${n}², applying the trained hybrid took ${fix(m6.ms)} ms versus ${fix(m1.ms)} ms for standard NLM. Its PSNR changed by ${fix(m6.psnr-row('m0').psnr,4)} dB relative to the area bake. The bake is the fastest first preview.`
$('table').innerHTML='<table><thead><tr>'+['Method','CPU ms','Q1–Q3 ms','Train s','PSNR dB','SSIM','LPIPS','MAE','Gradient','Seam','GLB bytes'].map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+ids.slice(1).map((id,i)=>{
 const r=row(id)
 return '<tr>'+[id.toUpperCase()+' · '+names[i+1],fix(r.ms),fix(r.p25,2)+"–"+fix(r.p75,2),r.train_s?fix(r.train_s,2):'—',fix(r.psnr,4),fix(r.ssim,6),fix(r.lpips,5),fix(r.mae),fix(r.edge_mae),fix(r.seam),number(r.glb_bytes)].map(s=>'<td>'+s+'</td>').join('')+'</tr>'
}).join('')+'</tbody></table>'
const tile=(url,label,extra='')=>`<figure><a href="${url}"><img src="${url}" alt="${label}" loading="lazy"></a><figcaption>${label}${extra}</figcaption></figure>`
function layers(){
 const j=$('mapmode').selectedIndex
 $('maps').innerHTML=ids.map((id,i)=>tile(!i||!j?rgb(id):j===1?tex+id+'-'+n+'-diff.png':tex+['ci4','ci8','rgba16'][j-2]+'-'+id+'-64.png',(i?id.toUpperCase()+' · ':'')+names[i])).join('')
}
$('mapmode').onchange=layers
layers()
$('heat').textContent=`White marks larger values. Attention uses the covered query nearest the center at (x, y) = (${row('m4').query.join(', ')}), counted from the top left. Each map divides key weights among contributing texels and scales to its own maximum. M4 assigns ${fix(100*row('m4').cross,1)}% of attention to other UV islands on average. M5 and M6 block those links. Confidence approximates projection quality using distance to the source.`
$('guides').innerHTML=['border','normal','bend','stretch','confidence','patch','heat4','heat5','heat6'].map((s,i)=>tile(tex+s+'-'+n+'.png',['Island boundaries','Surface normals','Bend proxy','UV distortion','Projection confidence','Patch width · 3 to 9','M4 · attention','M5 · attention','M6 · attention'][i],i>=6?` · <a href="${tex+s}-${n}.npy" download>Weights ↓</a>`:'')).join('')
$('import').textContent=`${labels[k]} went from ${number(imp[0].triangles)} to 224 triangles, a ${fix(100*(1-224/imp[0].triangles),2)}% reduction. Open each capture to inspect the import and the 64 × 64 variants.`
$('photos').innerHTML=imp.map((r,i)=>tile('workshop/'+model+'-'+r.stage+'.png',['01 · Original import','02 · M0 reduced and baked','03 · M2 adaptive NLM','04 · M6 trained hybrid'][i]+' · '+number(r.triangles)+' tris')).join('')
await import('../vendor/viewer.js')
