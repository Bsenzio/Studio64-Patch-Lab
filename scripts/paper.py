"""Rebuild the short paper from the frozen results and matched views."""
from glb import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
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
    text(494,810,'0%d   /   04'%num,9,'Courier-Bold',teal)
def strip(y,paths,labels):
    w=(507-9*(len(paths)-1))/len(paths)
    for i,(file,label) in enumerate(zip(paths,labels)):
        x=44+i*(w+9)
        c.drawImage(str(A/(file+'.png')),x,H-y-w,w,w)
        text(x,y+w+14,label,9,'Helvetica-Bold',teal)
def caption(y,s):
    return para(y,s,9.4,12)
keys=list(D)
names=['A   Reference','B   Reprojection','C   Standard NLM','D   Adaptive NLM']
page(1,'01   /   RESEARCH QUESTION')
title(91,'Geometry-Guided Adaptive Patch',26)
title(122,'Reconstruction for Low-Polygon',26)
title(153,'Texture Remapping',26)
text(44,178,'A controlled comparison on one spiral seashell',13,'Helvetica',teal)
title(215,'Abstract',14)
para(236,'Can a texture filter preserve the stripes of a shell after reducing 535,010 triangles to 224? We compare an unfiltered 64 × 64 reprojection with two Non-Local Means (NLM) filters. In eight matched views, unfiltered reprojection has the highest mean PSNR and SSIM and the lowest mean absolute error. Geometry guidance recovers a small part of the loss relative to standard NLM. This single example does not establish a general advantage.')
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
title(87,'What the measurements support',23)
title(121,'6   /   Filtering and storage costs',15)
para(144,f"Mesh preparation took {P['mesh_s']:.2f} s and baking took {P['bake_s']:.2f} s. Median Node.js filter time over five runs after two warm-ups was {F['nlm']['median_ms']:.1f} ms for C and {F['adaptive']['median_ms']:.1f} ms for D. Timings varied substantially. The adaptive pass chose 3, 5, 7 and 9 pixel widths for {', '.join(str(i) for i in F['adaptive']['hist'])} texels respectively. The 1,993 covered footprints include partial coverage. Center occupancy is 66.64% for A and 41.36% for B through D. Area-weighted absolute log2 relative area change is 0.155 and 0.096 respectively.")
para(252,'The original four 2048 × 2048 RGB maps decode to 48 MiB without mipmaps. Each reduced RGB8 texture needs 12 KiB. At 64 × 64 the SDK reports 8 KiB for RGBA16 and 6 KiB for CI8 with palette reservation. CI4 uses the lower 2 KiB for indices and fits with its palette in the 4 KiB TMEM budget [5]. The converted sprites were not used for the image scores.')
title(344,'7   /   Interpretation and limits',15)
para(367,'Compared with C, D gains 0.063 dB and 0.00224 SSIM on average. Compared with B, D loses 0.211 dB. Smoothing plausible neighbors can erase real markings. At this resolution the remaining texture contains little redundancy, and the filter never sees the original stripes. The comparison also combines two changes, adaptive support and geometry weights. We cannot attribute the difference to either change alone.')
para(459,'Only one shell, one unwrap and one parameter setting were tested. Closest points can cross thin walls. Normal dispersion is a bend proxy. Full-frame scores include background and geometry error. Emission, normal maps, palette loss, hardware filtering and perceptual LPIPS scores are outside this evaluation. No hardware or emulator test establishes native Fast3D compatibility.')
title(543,'8   /   Next experiment',15)
para(566,'Test more objects and camera elevations. Separate the guide terms from patch size, compare with no filtering after CI4 conversion and evaluate reconstruction before downsampling. Report paired view errors and independent object-level uncertainty before claiming a general improvement.')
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
c.save()
