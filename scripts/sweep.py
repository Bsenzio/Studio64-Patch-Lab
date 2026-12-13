"""Score the 21x21 study. Run after node scripts/sweep.mjs, from the project root."""
from render import *
import csv, subprocess, sys
from hashlib import sha256
import os
from statistics import median

def evaluate(x,y):
    # Mean absolute disagreement of signed RGB first differences. Use only edges
    # whose two endpoints are foreground in both views to isolate interior detail.
    common=(x[:,:,3]>0)&(y[:,:,3]>0)
    e=x[:,:,:3].astype(np.int16)-y[:,:,:3]
    dx=np.abs(np.diff(e,axis=1))[common[:,1:]&common[:,:-1]]
    dy=np.abs(np.diff(e,axis=0))[common[1:]&common[:-1]]
    return dict(**scores(x,y),edge_mae=float((dx.sum()+dy.sum())/(dx.size+dy.size)))

def run():
    base=read('low')
    ref=renders(*read('high')[:4],read('high')[4][0])
    prior=json.loads((A/'metrics/results.json').read_text())
    dest=A/'sweep'
    rows=[]
    for i,v in enumerate(ref):
        assert np.array_equal(v[:,:,:3],np.array(Image.open(A/f'figures/high-{i}.png')))
    for key in ['low']+[m+'-'+str(p) for m in ['nlm','adaptive','guided'] for p in [3,5,7,9] if m!='guided' or p>3]:
        if key=='low':
            model=base
            info=dict(method='low',patch=None,h=None,search=None,hist=None,runs=[],median_ms=None)
        else:
            b=(dest/(key+'.rgba')).read_bytes()
            info=json.loads((dest/(key+'.json')).read_text())
            assert info['median_ms']==median(info['runs']) and len(info['runs'])==5
            img=Image.frombytes('RGBA',(64,64),b).convert('RGB')
            img.save(A/f'textures/w21-{key}.png')
            write('w21-'+key,*base[:4])
            model=read('w21-'+key)
            assert all(np.array_equal(x,y) for x,y in zip(base[:4],model[:4]))
            assert np.array_equal(img,model[4][0])
        views=renders(*model[:4],model[4][0])
        per_view=[]
        for i,(x,y) in enumerate(zip(ref,views)):
            if key=='low':
                assert np.array_equal(y[:,:,:3],np.array(Image.open(A/f'figures/low-{i}.png')))
                Image.fromarray(((x[:,:,3]>0)|(y[:,:,3]>0)).astype('uint8')*255).save(dest/f'union-{i}.png')
                Image.fromarray(((x[:,:,3]>0)&(y[:,:,3]>0)).astype('uint8')*255).save(dest/f'common-{i}.png')
            else: Image.fromarray(y[:,:,:3]).save(dest/f'{key}-{i}.png')
            per_view.append(dict(yaw=i*45,**evaluate(x,y)))
        means={k:float(np.mean([v[k] for v in per_view])) for k in per_view[0] if k!='yaw'}
        if key=='low':
            for k in ['psnr','ssim','mae']: assert np.isclose(means[k],prior['low'][k],atol=1e-9)
        rec=dict(model=CASE,key=key,**info,**means,views=per_view)
        rows.append(rec)
        print(CASE,key,*(round(s,6) for s in means.values()),flush=True)
    out=dict(input_sha256=sha256((A/'uv/field-64.bin').read_bytes()).hexdigest(),rows=rows)
    (dest/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False),newline='\n')

if __name__=='__main__':
    if '--one' in sys.argv: run()
    else:
        allrows=[]
        for case in HASHES:
            subprocess.run([sys.executable,__file__,'--one'],env=dict(os.environ,STUDIO64_CASE=case),check=True)
            folder=ROOT/'docs'/('' if case=='seashell' else case)
            allrows+=json.loads((folder/'assets/sweep/results.json').read_text())['rows']
        for level in ['means','views']:
            fields=['model','method','patch','search','h','median_ms','psnr','ssim','mae','edge_mae']
            if level=='views': fields.insert(5,'yaw')
            with (ROOT/f'docs/paper/window21-{level}.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore',lineterminator='\n')
                w.writeheader()
                for row in allrows:
                    if level=='means':w.writerow(row)
                    else:
                        for v in row['views']: w.writerow({**row,**v})
