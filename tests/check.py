"""Offline integrity checks for all published variants. Run from the repository root."""
from pathlib import Path
import hashlib,sys
sys.path.insert(0,'scripts')
from glb import *
from pypdf import PdfReader
from skimage.metrics import structural_similarity
assert hashlib.sha256((A/'models/high.glb').read_bytes()).hexdigest()==HASHES[CASE]
stats=json.loads((A/'metrics/results.json').read_text())
base=read('low')
for name in ('high','low','nlm','adaptive'):
    model=read(name)
    v,u,n,f,maps=model
    s=stats[name]
    assert s['coverage']>0 and s['glb_bytes']==(A/f'models/{name}.glb').stat().st_size
    assert np.array_equal(np.asarray(maps[0]),np.asarray(Image.open(A/f'textures/{name}.png')))
    assert len(f)==s['triangles'] and len(v)==s['vertices']
    assert s['rgb_bytes']==sum(m.width*m.height*len(m.mode) for m in maps)
    assert f.max()<len(v) and np.isfinite(v).all() and np.isfinite(u).all()
    if name=='high':
        count,sides={'seashell':(535010,[2048]*4),'electrician':(4699,[2048]*3),
                     'sunscreen':(890278,[4096,2048,4096])}[CASE]
        assert len(f)==count and [m.size for m in maps]==[(s,s) for s in sides]
        continue
    assert len(f)==224 and maps[0].size==(64,64) and maps[0].mode=='RGB'
    assert all(np.array_equal(x,y) for x,y in zip(base[:4],model[:4]))
    for i,row in enumerate(s['views']):
        a,b=[np.asarray(Image.open(A/f'figures/{k}-{i}.png')) for k in ('high',name)]
        assert a.shape==b.shape==(512,512,3)
        assert np.isclose(10*np.log10(255**2/np.mean((a.astype(float)-b)**2)),row['psnr'])
        assert np.isclose(structural_similarity(a,b,data_range=255,channel_axis=2),row['ssim'])
    for key in ('psnr','ssim','mae'):
        assert np.isclose(np.mean([view[key] for view in s['views']]),s[key])
    assert (A/f'n64/{name}.ci4.sprite').stat().st_size>2048
for n in [32,64,128,256]:
    g=np.fromfile(A/f'uv/field-{n}.bin',dtype='<f4').reshape(n*n,11)
    assert (g[g[:,10].astype(int),0]>0).all() and np.isfinite(g).all()
    assert np.min(g[:,7:10])>=0 and np.max(g[:,7:10])<=1
for p in A.rglob('*.png'):
    with Image.open(p) as im: im.verify()
pdf=PdfReader(ROOT/'docs/paper/Studio64_short_paper.pdf')
assert len(pdf.pages)==12 and 'Preliminary results' in pdf.pages[2].extract_text()
assert 'Electrician' in pdf.pages[4].extract_text() and 'sunscreen' in pdf.pages[5].extract_text()
assert 'Patch width' in pdf.pages[6].extract_text() and 'Geometry' in pdf.pages[7].extract_text()
print('Source, shared attributes, memory, scores, fields, PNGs, sprites and paper passed.')
