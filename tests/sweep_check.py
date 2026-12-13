"""Recompute all sweep metrics from exported PNGs without the renderer."""
import os,sys,csv,hashlib
sys.path.insert(0,'scripts')
import glb
from glb import *
from skimage.metrics import structural_similarity
from statistics import median
docs=ROOT/'docs'
def csvrows(name):
    with (docs/f'paper/window21-{name}.csv').open() as f:return list(csv.DictReader(f))
avg=csvrows('means')
raw=csvrows('views')
assert len(avg)==36 and len(raw)==288
def pix(path):
    return np.asarray(Image.open(path))
for case,sha in HASHES.items():
    a=glb.A=docs/('' if case=='seashell' else case)/'assets'
    assert hashlib.sha256((a/'models/high.glb').read_bytes()).hexdigest()==sha
    d=json.loads((a/'sweep/results.json').read_text())
    field=(a/'uv/field-64.bin').read_bytes()
    assert hashlib.sha256(field).hexdigest()==d['input_sha256']
    count=np.count_nonzero(np.frombuffer(field,'<f4').reshape(-1,11)[:,0])
    base=read('low')
    assert len(d['rows'])==12 and len(base[3])==224
    for rec in d['rows']:
        key=rec['key']
        if key!='low':
            assert rec['search']==21 and rec['h']==18 and rec['patch'] in (3,5,7,9)
            assert median(rec['runs'])==rec['median_ms'] and len(rec['runs'])==5
            assert sum(rec['hist'])==count
            if rec['method']!='adaptive':assert rec['hist'][(rec['patch']-3)//2]==count
            model=read('w21-'+key)
            assert all(np.array_equal(x,y) for x,y in zip(model[:4],base[:4]))
            assert np.array_equal(model[4][0],pix(a/f'textures/w21-{key}.png'))
        def match(row):
            return (row['model'],row['method'],row['patch'])==(case,rec['method'],str(rec['patch'] or ''))
        mean,=filter(match,avg)
        vs=list(filter(match,raw))
        assert len(vs)==len(rec['views'])==8
        for i,(v,row) in enumerate(zip(rec['views'],vs)):
            x=pix(a/f'figures/high-{i}.png')
            y=pix(a/(f'sweep/{key}-{i}.png' if key!='low' else f'figures/low-{i}.png'))
            mask=pix(a/f'sweep/union-{i}.png')>0
            common=pix(a/f'sweep/common-{i}.png')>0
            e=x.astype(float)-y
            gradients=np.concatenate([abs(e[1:]-e[:-1])[common[1:]&common[:-1]],abs(e[:,1:]-e[:,:-1])[common[:,1:]&common[:,:-1]]])
            actual=dict(psnr=-10*np.log10(np.mean((e/255)**2)),ssim=structural_similarity(x,y,channel_axis=2,data_range=255),mae=np.mean(abs(e[mask])),edge_mae=gradients.mean())
            assert v['yaw']==int(row['yaw'])==45*i
            for k,val in actual.items():assert abs(v[k]-val)<1e-9 and float(row[k])==v[k]
        for k in actual:assert abs(rec[k]-np.mean([v[k] for v in rec['views']]))<1e-9 and float(mean[k])==rec[k]
    print(case,'96 views verified')
