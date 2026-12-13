"""Rebuild the short paper from the frozen results and matched views."""
import os
os.environ['STUDIO64_CASE']='seashell'
from glb import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit, ImageReader
from reportlab.lib.pagesizes import A4
D=json.loads((A/'metrics/results.json').read_text())
F=json.loads((A/'metrics/filters.json').read_text())
P=json.loads((A/'metrics/preparation.json').read_text())
W,H=A4
c=Canvas(str(ROOT/'docs/paper/Studio64_short_paper.pdf'),pagesize=A4,invariant=1)
c.setTitle('Geometry-Guided Adaptive Patch Reconstruction for Low-Polygon Texture Remapping')
c.setAuthor('RetroArcDo Studio64')
ink='#102335'; teal='#006f69';gray='#435568';white='#ffffff'
def text(x,y,t,size=10,font='Helvetica',color=ink):
    c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,H-y,t)
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def para(y,t,size=11,leading=15,x=44,w=507):
    lines=simpleSplit(t,'Helvetica',size,w)
    for line in lines:
        text(x,y,line,size,'Helvetica',gray);y+=leading
    return y
def title(y,t,size=17):
    text(44,y,t,size,'Helvetica-Bold')
def page(num,section):
    rect(44,30,17,4,teal)
    text(69,36,'STUDIO64    /    PATCH LAB',10,'Helvetica-Bold',teal)
    text(380,36,section,9,'Courier-Bold',teal)
    rect(44,50,507,.7,'#b6c9c9');rect(44,790,507,.7,'#b6c9c9')
    text(44,810,'RetroArcDo   /   Technical note 01     •     December 2026',9,'Helvetica',gray)
    text(494,810,'0%d   /   08'%num,9,'Courier-Bold',teal)
def strip(y,paths,labels):
    w=(507-9*(len(paths)-1))/len(paths)
    for i,(file,label) in enumerate(zip(paths,labels)):
        x=44+i*(w+9)
        im=Image.open(A/(file+'.png'))
        if im.width>768: im.thumbnail((768,768),Image.Resampling.LANCZOS)
        c.drawImage(ImageReader(im),x,H-y-w,w,w)
        text(x,y+w+14,label,9,'Helvetica-Bold',teal)
def caption(y,s):
    return para(y,s,9.4,12)
keys=list(D)
names=['A   Reference','B   Reprojection','C   Standard NLM','D   Adaptive NLM']
page(1,'01   /   RESEARCH QUESTION')
title(91,'Geometry-Guided Adaptive Patch',26)
title(122,'Reconstruction for Low-Polygon',26)
title(153,'Texture Remapping',26)
text(44,178,'Three matched trials with a shell, an electrician and a sunscreen bottle',13,'Helvetica',teal)
title(215,'Abstract',14)
para(236,'We compare unfiltered reprojection, conventional Non-Local Means (NLM) and a geometry-guided filter at 224 triangles and 64 × 64 texels. Plain reprojection leads on mean PSNR, SSIM and foreground error for all three objects. Pages 1 to 6 report the original 11 × 11 search. Pages 7 and 8 test a 21 × 21 window. Among conventional filters, 3 × 3 patches lead on the shell and electrician, while 9 × 9 patches lead on the sunscreen bottle.')
strip(318,['figures/high-0','figures/low-0'],['A   Original mesh and base color','B   New mesh and reprojected base color'])
caption(604,'Figure 1. Front view at identical scale. Thin bands fade and the outline becomes angular. A filter on the new atlas cannot move the silhouette or undo a wrong surface match.')
title(662,'1   /   Engineering problem',16)
para(687,'An N64-class graphics pipeline must budget for geometry, UV coordinates, texture storage and sampling. Simplification changes where a texel lands. Downsampling can then average neighboring stripes, while a UV cut can put distant surfaces next to each other. These errors are structured. They do not follow the independent additive noise model often used to study image denoising. We test a postfilter under a fixed asset budget and perform all reconstruction offline.')
c.showPage()
page(2,'02   /   RECONSTRUCTION')
title(87,'Surface correspondence and filtering',23)
title(120,'2   /   From geometry to an atlas',15)
para(142,'We retain the source GLB byte for byte. On a working copy we weld coincident positions, repair non-manifold regions, close small holes and use topology-preserving quadric decimation [1]. The reduced mesh has 114 positions before UV splits. xatlas creates 18 charts and 216 export vertices. A nearest-point query on the original triangles supplies barycentric UVs for bilinear sampling of the original base color at each covered 256 × 256 texel center.')
for i,(top,bot) in enumerate([('GLB','535,010 tris'),('Decimate','224 tris'),('Unwrap','18 charts'),('Reproject','256 × 256'),('Box filter','64 × 64'),('Compare','B / C / D')]):
    x=44+i*86
    rect(x,225,77,40,'#e2f3f1')
    text(x+6,241,top,10,'Helvetica-Bold',teal);text(x+6,256,bot,9)
    if i<5:text(x+78,248,'>',9,'Helvetica-Bold',teal)
caption(283,'Figure 2. B retains the box average. C and D filter that same input. Palette conversion is a separate check.')
strip(305,['uv/high-layout','uv/low-layout','uv/low-islands','uv/low-stretch'],['Original UVs','Reduced UVs','Chart membership','Area distortion'])
caption(464,'Figure 3. UV layouts, reduced chart IDs and absolute log area change. Orange indicates at least a factor of eight. Source wire density exceeds print resolution. The interactive atlas supports pixel-level inspection.')
title(520,'3   /   Conventional and experimental NLM',15)
para(543,'For each 4 × 4 footprint, we average only samples from the most frequent covered chart. Empty texels copy the closest covered color after each pass. Both filters reject candidate centers on other charts and use only patch offsets valid in both neighborhoods. The baseline uses uniform patch MSE on RGB scaled to [0, 1], a 9 × 9 patch, 11 × 11 search and h = 18/255 [2, 3].')
rect(44,607,507,55,'#102b39')
text(55,628,'w(i,j) = exp(-D(i,j) / h²)       x(i) = sum(w y) / sum(w)',11,'Courier-Bold',white)
text(55,648,'D = MSE + 0.12 N + 0.03 C + 0.02 U + 0.04 E',11,'Courier-Bold','#7fe8d6')
para(684,'Only D, the experimental variant, adds the four guide terms. N is half the cosine distance of interpolated normals. C, U and E are squared differences of normalized bend, absolute UV area change and reprojection gap. The larger of bend and distortion selects a patch of 9, 7, 5 or 3 pixels by quartile, with smaller supports at higher values. These thresholds and weights are hypotheses. The repository gives the full normalization and sampling rules.')
c.showPage()
page(3,'03   /   RESULTS')
title(87,'Rendered appearance at a fixed budget',22)
title(119,'4   /   Matched-view protocol',15)
para(142,'Eight orthographic cameras rotate around the vertical axis in 45° steps. Each 512 × 512 render uses a common origin, 2.28-unit frame, bilinear base color and the same diffuse shading. We average per-view RGB PSNR and SSIM [4] over the full frame. MAE uses the union of the two silhouettes. We never score unrelated atlases against one another.')
strip(211,['textures/'+k for k in keys],names)
caption(370,'Figure 4. Base colors at equal print size. A uses the original UV layout. B through D use identical 64 × 64 coordinates, chart masks and RGB8 storage. Empty regions contain padding.')
strip(409,['figures/'+k+'-1' for k in keys],names)
caption(567,'Figure 5. The 45° view exposes a silhouette error common to all three reductions. The filtered surfaces lose contrast. More views and machine-readable measurements are available online.')
title(620,'5   /   Preliminary results',15)
cols=[52,181,247,307,368,427,487]
for i,row in enumerate([['Method','GLB (B)','Tris','Vertices','dB','SSIM','MAE']]+[[names[j],f"{d['glb_bytes']:,}",f"{d['triangles']:,}",f"{d['vertices']:,}"]+([f"{d['psnr']:.3f}",f"{d['ssim']:.5f}",f"{d['mae']:.2f}"] if j else ['Ref.']*3) for j,d in enumerate(D.values())]):
    rect(44,635+i*21,507,21,[ink,'#f1f5f6','#d8f4ec','#f1f5f6','#eaf0f3'][i])
    for x,v in zip(cols,row):text(x,649+i*21,v,9.5,'Helvetica-Bold' if i==0 else 'Helvetica',white if not i else ink)
caption(757,'Table 1. Higher PSNR (dB) and SSIM are better. Lower MAE in 8-bit levels is better. The highlighted row has the best mean on each metric among reduced models. GLB size includes container and compressed images.')
c.showPage()
page(4,'04   /   INTERPRETATION')
title(87,'Interpreting the seashell trial',23)
title(121,'6   /   Filtering and storage costs',15)
para(144,f"Mesh preparation took {P['mesh_s']:.2f} s and baking took {P['bake_s']:.2f} s. Median Node.js filter time over five runs after two warm-ups was {F['nlm']['median_ms']:.1f} ms for C and {F['adaptive']['median_ms']:.1f} ms for D. Timings varied substantially. The adaptive pass chose 3, 5, 7 and 9 pixel widths for {', '.join(str(i) for i in F['adaptive']['hist'])} texels respectively. The 1,993 covered footprints include partial coverage. Center occupancy is 66.64% for A and 41.36% for B through D. Area-weighted absolute log2 relative area change is 0.155 and 0.096 respectively.")
para(252,'The original four 2048 × 2048 RGB maps decode to 48 MiB without mipmaps. Each reduced RGB8 texture needs 12 KiB. At 64 × 64 the SDK reports 8 KiB for RGBA16 and 6 KiB for CI8 with palette reservation. CI4 uses the lower 2 KiB for indices and fits with its palette in the 4 KiB TMEM budget [5]. The converted sprites were not used for the image scores.')
title(344,'7   /   Interpretation and limits',15)
para(367,'Compared with C, D gains 0.063 dB and 0.00224 SSIM on average. Compared with B, D loses 0.211 dB. Smoothing plausible neighbors can erase real markings. At this resolution the remaining texture contains little redundancy, and the filter never sees the original stripes. The comparison also combines two changes, adaptive support and geometry weights. We cannot attribute the difference to either change alone.')
para(459,'The first experiment uses one unwrap and one filter setting per object. Closest points can cross thin walls. Normal dispersion is a bend proxy. Full-frame scores include background and geometry error. Emission, normal maps, palette loss, hardware filtering and perceptual LPIPS scores are outside this evaluation. No hardware or emulator test establishes native Fast3D compatibility.')
title(543,'8   /   Next experiment',15)
para(566,'Test additional models and camera elevations. Separate the guide terms from patch size, compare with no filtering after CI4 conversion and evaluate reconstruction before downsampling. Report paired view errors and independent object-level uncertainty before claiming a general improvement.')
title(638,'References',15)
for i,line in enumerate(['[1]  Garland & Heckbert. Surface Simplification Using Quadric Error Metrics. SIGGRAPH, 1997.',
'[2]  Buades, Coll & Morel. A Non-Local Algorithm for Image Denoising. CVPR, 2005.',
'[3]  M. R. Asharif. Non-Local Mean De-Noising for Image. Teaching note, 23 November 2026.',
'[4]  Wang et al. Image Quality Assessment: From Error Visibility to Structural Similarity. IEEE TIP, 2004.',
'[5]  Nintendo. N64 Programming Manual, sections 11.4 and 12.4. Vertex buffers and texture memory.']):
    text(44,660+i*16,line,9.3,'Helvetica',gray)
url='https://bsenzio.github.io/Studio64-Patch-Lab/'
text(44,763,'Interactive experiment    /    '+url,10,'Helvetica-Bold',teal)
c.linkURL(url,(44,H-767,450,H-749))
for page_no,model,heading,opening,interpretation in [
    (5,'electrician','Electrician in a T-pose',
     'The 4,699-triangle source has 3,802 vertices and three 2048 × 2048 maps. We removed detached components with a bounding-box diagonal below 0.065 source units on the reduction copy and closed small holes. All variants use a common 2× display scale. Two zero normals remain in the original. A separate repair is available for import and was excluded from scoring.',
     'The helmet and dark clothing remain recognizable. Facial features and seams lose definition. Plain reprojection led all three metrics in every view. Adaptive NLM improved mean PSNR by 0.099 dB relative to conventional NLM. The dark silhouette and large background help explain why the absolute full-frame scores look high despite visible detail loss.'),
    (6,'sunscreen','Surreal sunscreen bottle',
     'The source has 890,278 triangles and 466,523 vertices. Its base color and normal maps are 4096 × 4096. The metallic-roughness map is 2048 × 2048. All four renders use a common scale. The reduction retains the umbrella and body outline, but the text on the bottle becomes unreadable. The eight-view protocol and filter parameters match the shell trial.',
     'Adaptive NLM beat plain reprojection on SSIM in five views, yet its mean SSIM was 0.000014 lower. Plain reprojection led on PSNR and foreground MAE in all eight views. Across all three objects, the direction of the mean differences is consistent. The small margins and correlated views do not support a general claim about other textures or meshes.')]:
    c.showPage()
    A=ROOT/'docs'/model/'assets'
    def record(key):return json.loads((A/f'metrics/{key}.json').read_text())
    stats=record('results')
    prep=record('preparation')
    filters=record('filters')
    page(page_no,f'0{page_no}   /   EXTENSION')
    title(86,heading,23)
    para(110,opening,10.6,14)
    strip(175,['figures/'+k+'-0' for k in keys],names)
    strip(324,['uv/high-layout','uv/low-layout','textures/low','textures/adaptive'],
          ['Original UVs','Reduced UVs','B   Plain bake','D   Adaptive'])
    caption(478,f"Figure {page_no+1}. Matched front views and atlas detail. The reduced mesh has {stats['low']['vertices']} exported vertices across {prep['charts']} charts. Center coverage changes from {stats['high']['coverage']:.2%} to {stats['low']['coverage']:.2%}. All reductions share one 64 × 64 RGB8 budget.")
    cols=[52,177,252,328,412,476]
    for i,k in enumerate(['header','low','nlm','adaptive']):
        if not i: row=['Method','GLB (B)','PSNR (dB)','SSIM','MAE','Filter ms']
        else:
            d=stats[k]
            row=[names[i],f"{d['glb_bytes']:,}",f"{d['psnr']:.4f}",f"{d['ssim']:.6f}",f"{d['mae']:.3f}",
                 f"{filters[k]['median_ms']:.1f}" if k in filters else '-']
        rect(44,513+i*20,507,20,[ink,'#d8f4ec','#f1f5f6','#eaf0f3'][i])
        for x,v in zip(cols,row):text(x,527+i*20,v,9.3,'Helvetica-Bold' if i==0 else 'Helvetica',white if not i else ink)
    caption(610,f"Table {page_no-3}. Means over eight views. Filter times are medians of five runs after two warm-ups. Mesh preparation took {prep['mesh_s']:.2f} s and baking took {prep['bake_s']:.2f} s. Timing varies with machine load.")
    title(658,'What changed at 224 triangles?',15)
    para(680,interpretation,10.7,14)
    link=url+model+'/'
    text(44,766,'Inspect the models    /    '+link,10,'Helvetica-Bold',teal)
    c.linkURL(link,(44,H-771,520,H-753))
# Page 15 replication and matched ablation.
studies={}
for case in HASHES:
    folder=ROOT/'docs'/('' if case=='seashell' else case)
    records=json.loads((folder/'assets/sweep/results.json').read_text())['rows']
    studies[case]={r['key']:r for r in records}
    studies[case]['guided-3']=studies[case]['adaptive-3']
def table(y,head,body,xs,step=19):
    for i,row in enumerate([head]+body):
        rect(44,y+i*step,507,step,ink if not i else ('#e0f2ee' if row[1]=='Plain' else ['#ecf2f5','#f7f9fa'][i%2]))
        for x,value in zip(xs,row):
            text(x,y+i*step+13,value,9.1,'Helvetica-Bold' if i==0 or x==51 else 'Helvetica',white if not i else ink)
c.showPage()
page(7,'07   /   PATCH STUDY')
title(87,'Patch width with a fixed 21 × 21 search',22)
para(116,'Asharif [3, p. 15] proposes changing the patch size while holding the search region fixed. We used the same three 64 × 64 bakes, 224-triangle meshes and eight angles as before. For each texel, we tested up to 441 centers. Boundaries and island masks limit both candidate centers and valid patch offsets. Strength stayed at 18/255. No synthetic noise was added.',10.8,14)
title(196,'9   /   Conventional NLM',15)
body=[]
for model,rows in studies.items():
    for key in ['low','nlm-3','nlm-5','nlm-7','nlm-9']:
        r=rows[key]
        w=r['patch']
        body.append([model.title() if not w else '',f'{w} × {w}' if w else 'Plain',f"{r['psnr']:.4f}",f"{r['ssim']:.6f}",f"{r['mae']:.4f}",f"{r['edge_mae']:.4f}",f"{r['median_ms']:.1f}" if w else '-'])
table(213,['Object','Patch','PSNR (dB)','SSIM','MAE','Edge error','Time (ms)'],body,[51,132,190,269,347,409,490],18)
caption(520,'Table 4. Each score averages the eight rendered views. Plain is the unfiltered reprojection. Lower MAE and edge error are better. Filter time is the median of five interleaved Node.js runs after two warm-ups. Machine load varied. Individual times and view scores accompany the study.')
title(587,'10   /   What the width changed',15)
para(610,'Increasing width from 3 to 9 reduced mean PSNR by 0.0854 dB for the shell and 0.1187 dB for the electrician. On the bottle it raised PSNR by 0.0205 dB. SSIM and foreground MAE favored the same conventional widths as PSNR on each object. Plain reprojection still led those three metrics on every object when averaged across angles.',10.7,14)
para(686,'Edge error measures the mean absolute difference between signed RGB gradients of two views. We use horizontal and vertical pixel pairs inside both silhouettes. Every conventional filter lowered this error relative to plain reprojection. Smoothing can reduce a gradient mismatch even when fine markings disappear. A lower score alone does not establish better legibility.',10.7,14)
text(44,766,'Inspect patches and rerun the filter    /    '+url+'#patches',9.8,'Helvetica-Bold',teal)
c.linkURL(url+'#patches',(44,H-771,510,H-753))
c.showPage()
page(8,'08   /   GEOMETRY TEST')
title(87,'Geometry weights and patch selection',22)
para(116,'The adaptive method uses each tested width as a maximum. To isolate patch selection, we also held width fixed while applying exactly the same geometric penalties. At width 3, both methods always use 3 × 3 and share a single measured run. NLM and adaptive contribute 192 rendered comparisons, plus 72 distinct fixed-geometry controls and 24 plain comparisons.',10.7,14)
title(198,'11   /   Comparing matched settings',15)
body=[]
for model,rows in studies.items():
    for p in [3,5,7,9]:
        n,a,g=[rows[f'{m}-{p}'] for m in ['nlm','adaptive','guided']]
        body.append([model.title() if p==3 else '',str(p),f"{n['psnr']:.4f}",f"{g['psnr']:.4f}",f"{a['psnr']:.4f}",f"{a['ssim']:.6f}",f"{a['mae']:.4f}"])
table(214,['Object','Width','NLM dB','Fixed + geo','Adaptive dB','Adapt. SSIM','Adapt. MAE'],body,[51,127,180,242,323,405,484],18)
caption(466,'Table 5. Width is the side length in texels or the adaptive cap. Fixed + geo reports PSNR in dB. The last two columns show adaptive SSIM and foreground error. The downloadable tables contain the full set of scores.')
title(522,'12   /   What geometry contributed',15)
para(544,'Geometry weights raised mean PSNR over conventional NLM in all 12 matched settings. At width 9, letting patches shrink added 0.0136 dB for the shell and 0.0675 dB for the electrician relative to fixed geometry weights. It cost 0.0052 dB on the bottle. There, fixed guided 9 × 9 came within 0.0026 dB of plain reprojection.',10.7,14)
para(620,'At the 9 × 9 cap, the electrician used 3 × 3 patches on 1,466 of 1,874 covered texels. The shell used them on 264 of 1,993. This difference helps explain why a common cap can produce very different workloads. The views are correlated. These three examples cannot establish a universal patch size or a statistically reliable advantage.',10.7,14)
para(697,'The next test should vary strength on separate validation objects and measure the effect of filtering before reduction. The present study only changes a postfilter after texture detail has already been lost.',10.7,14)
for i,kind in enumerate(['means','views']):
    x=44+i*200
    text(x,766,['Download all means (CSV)','Download all views (CSV)'][i],10,'Helvetica-Bold',teal)
    c.linkURL(url+'paper/window21-'+kind+'.csv',(x,H-771,x+175,H-753))
c.save()
