from pathlib import Path
import sys,hashlib,csv,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import glb
import numpy as np
from PIL import Image
D=glb.ROOT/'docs/neural'
def read(k):return json.loads((D/(k+'.json')).read_text())
records=read('results')
times=read('interleaved')
training=read('training')
assert len(training)==24 and len(times)==42
for row in training:
    assert {row[k] for k in ('train','val','test')}==set(glb.HASHES)
    assert row['validation']==min(x[2] for x in row['curve'])
    assert (glb.ROOT/f"research/weights/{row['test']}-m{row['m']}-{row['seed']}.pt").stat().st_size==row['bytes']
assert len(read('sdk'))==126
for case in glb.HASHES:
    A=glb.A=glb.ROOT/'docs'/('' if case=='seashell' else case)/'assets'
    base=glb.read('low')
    for row in [r for r in read('workshop/imports') if r['case']==case]:
        path={'input':'high','area':'low','nlm':'neural/m2-64','hybrid':'neural/m6-64'}[row['stage']]
        assert row['sha256']==hashlib.sha256((A/f'models/{path}.glb').read_bytes()).hexdigest()
        Image.open(D/f"workshop/{case}-{row['stage']}.png").verify()
    for row in [r for r in times if r['case']==case]:
        n,m=row['n'],row['key']
        assert len(row['runs'])==21 and row['ms']==np.median(row['runs'])
        v=next(r for r in records if (r['case'],r['n'],r['key'])==(case,n,m))
        assert np.isfinite([v[k] for k in ['psnr','ssim','mae','edge_mae','lpips','seam']]).all()
        if m=='m0' and n==64:
            baseline=json.loads((A/'metrics/results.json').read_text())['low']
            for k in ['psnr','ssim','mae']:assert np.isclose(v[k],baseline[k])
        if m in ('m4','m5','m6'):
            w=np.load(A/f'textures/neural/heat{m[1]}-{n}.npy')
            assert w.shape==(n,n) and np.isclose(w.sum(),1)
            if m!='m4':assert v['cross']==0
        model=glb.read(f'neural/{m}-{n}')
        for x,y in zip(model[:4],base[:4]):assert np.array_equal(x,y)
        assert model[4][0].size==(n,n) and np.array_equal(model[4][0],Image.open(A/f'textures/neural/{m}-{n}.png'))
        for h in range(8):Image.open(A/f'neural/{m}-{n}-{h}.png').verify()
        for fmt in (['ci4'] if n==64 else ['ci4','ci8','rgba16']):
            assert (A/f'n64/neural/{m}-{n}.{fmt}.sprite').is_file()
    print(case,'verified')
assert len(list(csv.DictReader((D/'angles.csv').open())))==8*len(records)
print(len(records),'trials, 42 models, 24 checkpoints, 12 Workshop captures')
