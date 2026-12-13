"""Generate and time the full comparison, then score the GLBs. Run after neural.py."""
from neural import *
from native_nlm import filt,area
from sweep import evaluate
from statistics import median
import csv, gc, platform, numba
from scipy.ndimage import maximum_filter,minimum_filter
def save(x,path):
    Image.fromarray(np.asarray(x).astype('uint8')).save(path)

def timed(fn,count=11):
    fn()
    vals=[]
    for _ in range(count):
        t=clock()
        res=fn()
        vals.append((clock()-t)*1000)
    return res,vals

def packed(f,n):
    return f[f[:,10].astype(int),1:4].astype('uint8').reshape(n,n,3)

def q555(x):
    v=np.rint(x.astype(float)*31/255)
    return np.rint(v*255/31).astype('uint8')

def palette(x,k):
    return q555(np.array(Image.fromarray(x).quantize(colors=k,dither=Image.Dither.NONE).convert('RGB')))

@torch.inference_mode()
def generate():
    history=json.loads((out/'training.json').read_text())
    rows=[]
    for case in cases:
        A=select(case)
        base=glb.read('low')
        for d in ['models/neural','textures/neural','neural']:
            (A/d).mkdir(exist_ok=True)
        for n in [64,32]:
            f=field(A,n)
            pad=f[:,10].astype(int)
            ref=packed(f,n)
            if n==64:assert np.array_equal(ref,base[4][0])
            tdir=A/'textures/neural'
            def add(key,x,times,**kw):
                name=f'{key}-{n}'
                save(x,tdir/(name+'.png'))
                if key in [f'm{m}' for m in range(7)]:
                    glb.write('neural/'+name,*base[:4])
                    back=glb.read('neural/'+name)
                    for p,q in zip(base[:4],back[:4]):assert np.array_equal(p,q)
                    assert np.array_equal(x,back[4][0])
                    save(np.clip(abs(x.astype(int)-ref)*8,0,255),tdir/(name+'-diff.png'))
                    kw['glb_bytes']=(A/f'models/neural/{name}.glb').stat().st_size
                rows.append(dict(case=case,n=n,key=key,ms=median(times),runs=times,**kw))
            _,times=timed(lambda:packed(f,n))
            add('m0',ref,times)
            chart=f[:,0].reshape(n,n)
            border=(maximum_filter(chart,3)!=minimum_filter(chart,3))&(chart>0)
            save(border*255,tdir/f'border-{n}.png')
            for k,z in [('normal',.5+.5*f[:,4:7]),('bend',f[:,7]),('confidence',1-f[:,9]),('stretch',f[:,8])]:
                z=z.copy();z[f[:,0]==0]=0
                save(np.clip(z.reshape((n,n)+z.shape[1:])*255,0,255),tdir/f'{k}-{n}.png')
            configs=[('m1',3,21,18,0),('m2',9,21,18,2)]
            if n==64:configs += [('legacy',9,21,18,1),('small',3,7,18,0),('weak',3,21,9,0),('strong',3,21,36,0),('wide',9,21,18,0)]
            for key,p,s,h,mode in configs:
                (x,patch),times=timed(lambda:filt(f.astype(float),n,p,s,h,mode))
                if n==64 and key in ['m1','legacy','wide']:
                    pre='adaptive-9' if mode else 'nlm-'+str(p)
                    assert np.array_equal(x,Image.open(A/f'textures/w21-{pre}.png')),key
                if key=='m2':save(patch*28,tdir/f'patch-{n}.png')
                add(key,x,times)
            if n==64:
                high=field(A,256)
                def before():
                    g=high.astype(float)
                    g[:,1:4]=filt(g,256,3,21,18,0)[0].reshape(-1,3)
                    return area(g,n)[pad].reshape(n,n,3)
                def after():
                    g=f.astype(float)
                    g[:,1:4]=area(high,n)
                    return filt(g,n,3,21,18,0)[0]
                for k,fn in [('pre256',before),('post64',after)]:
                    x,times=timed(fn,5)
                    add(k,x,times)
            for m in range(3,7):
                for seed in seeds if n==64 else seeds[:1]:
                    meta=next(r for r in history if (r['test'],r['m'],r['seed'])==(case,m,seed))
                    model=Net(m)
                    model.load_state_dict(torch.load(ck/f'{case}-m{m}-{seed}.pt',map_location='cpu',weights_only=True))
                    model.eval()
                    def run():
                        a=Atlas(f,m)
                        return (model(a)[a.pad]*255).round().byte().numpy().reshape(n,n,3)
                    x,times=timed(run)
                    a=Atlas(f,m)
                    def infer(ab=''):
                        return (model(a,ab)[a.pad]*255).round().byte().numpy().reshape(n,n,3)
                    check,its=timed(infer)
                    assert np.array_equal(check,x)
                    kw=dict(core_ms=median(its),core_runs=its,seed=seed,step=meta['step'],train_s=meta['seconds'])
                    if m>3:
                        w=model.weights
                        kw['cross']=float((w*a.other).sum(1).mean())
                        if m>=5:assert kw['cross']==0
                        if seed==64:
                            y,u=divmod(a.i,n)
                            q=np.argmin((u-n/2)**2+(y-n/2)**2)
                            z=(w[q]/a.size[:,0])[a.group].numpy()
                            assert np.isclose(z.sum(),1)
                            heat=np.zeros(n*n)
                            heat[a.i]=z
                            kw.update(query=[int(u[q]),int(y[q])],max_weight=float(z.max()))
                            save(255*heat.reshape(n,n)/z.max(),tdir/f'heat{m}-{n}.png')
                            np.save(tdir/f'heat{m}-{n}.npy',heat.reshape(n,n).astype('<f4'))
                    add('m'+str(m)+('b' if seed!=64 else ''),x,times,**kw)
                    if m==5 and seed==64 and n==64:
                        for ab in ('mask','normal','bend'):
                            v,tt=timed(lambda:infer(ab))
                            add('drop-'+ab,v,tt,cross=float((model.weights*a.other).sum(1).mean()))
            if n==64:
                for m in (0,1,2,3,4,5,6):
                    x=np.array(Image.open(tdir/f'm{m}-64.png'))
                    for key,k in [('ci4',16),('ci8',256),('rgba16',0)]:
                        v,tt=timed(lambda:palette(x,k) if k else q555(x))
                        add(f'{key}-m{m}',v,tt)
                g=f.astype(float)
                g[:,1:4]=q555(g[:,1:4])
                v,tt=timed(lambda:q555(filt(g,64,3,21,18,0)[0]))
                add('qfirst',v,tt)
            dump(out/'timings.json',rows)
            print(case,n,len(rows),[round(r['ms'],3) for r in rows if r['n']==n and r['case']==case and r['key'].startswith('m')],flush=True)
    dump(out/'device.json',dict(cpu='AMD Ryzen 5 PRO 2400GE',torch=str(torch.__version__),python=platform.python_version(),
        numba=numba.__version__,numpy=np.__version__,threads=torch.get_num_threads(),peak_benchmark_bytes=psutil.Process().memory_info().peak_wset))

def score():
    rows=json.loads((out/'timings.json').read_text())
    angles=[]
    for case in cases:
        A=select(case)
        base=glb.read('low')
        high=glb.read('high')
        ref=render.renders(*high[:4],high[4][0])
        for i,x in enumerate(ref):assert np.array_equal(x[:,:,:3],Image.open(A/f'figures/high-{i}.png'))
        for row in [r for r in rows if r['case']==case]:
            n,key=row['n'],row['key']
            fn=f'{key}-{n}'
            img=Image.open(A/f'textures/neural/{fn}.png')
            views=render.renders(*base[:4],img)
            primary=key in [f'm{i}' for i in range(7)]
            scores=[]
            for h,(x,y) in enumerate(zip(ref,views)):
                if primary:save(y[:,:,:3],A/f'neural/{fn}-{h}.png')
                union=(x[:,:,3]>0)|(y[:,:,3]>0)
                common=(x[:,:,3]>0)&(y[:,:,3]>0)
                assert np.array_equal(common,np.array(Image.open(A/f'sweep/common-{h}.png'))>0)
                stats=evaluate(x,y)
                stats.update(iou=float(common.sum()/union.sum()),interior=float(abs(x[:,:,:3].astype(float)-y[:,:,:3])[common].mean()))
                scores.append(stats)
                angles.append(dict(case=case,key=key,n=n,yaw=h*45,**stats))
            row.update({k:float(np.mean([s[k] for s in scores])) for k in scores[0]})
            print(case,n,key,round(row['psnr'],5),flush=True)
        dump(out/'partial.json',rows)
    dump(out/'results.json',rows)
    (out/'partial.json').unlink()
    csvout('angles',angles)
    csvout('summary',rows)

def csvout(name,data):
    with (out/(name+'.csv')).open('w',newline='') as f:
        fields=list(dict.fromkeys(k for r in data for k in r if not isinstance(r[k],list)))
        w=csv.DictWriter(f,fields,extrasaction='ignore',lineterminator='\n')
        w.writeheader();w.writerows(data)

if __name__=='__main__':
    if '--score' not in sys.argv:generate()
    if '--time' not in sys.argv:score()
