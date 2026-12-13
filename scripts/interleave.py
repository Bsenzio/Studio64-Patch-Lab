"""Independent, shuffled timing block. Keep first pass for sensitivity checks."""
from benchmark import *
import random

@torch.inference_mode()
def main():
    results=[]
    rng=random.Random(64)
    for case in cases:
        for n in [64,32]:
            A=select(case)
            f=field(A,n)
            models={}
            for m in range(3,7):
                model=Net(m)
                model.load_state_dict(torch.load(ck/f'{case}-m{m}-64.pt',map_location='cpu',weights_only=True))
                models[m]=model.eval()
            def run(m):
                if m==0:return packed(f,n)
                if m in (1,2):return filt(f.astype(float),n,3 if m==1 else 9,21,18,0 if m==1 else 2)[0]
                a=Atlas(f,m)
                return (models[m](a)[a.pad]*255).round().byte().numpy().reshape(n,n,3)
            order=list(range(7))
            runs=[[] for m in order]
            for m in order:
                assert np.array_equal(run(m),Image.open(A/f'textures/neural/m{m}-{n}.png'))
            for repeat in range(21):
                rng.shuffle(order)
                for m in order:
                    start=clock()
                    run(m)
                    runs[m].append(1000*(clock()-start))
            for m,t in enumerate(runs):
                results.append(dict(case=case,n=n,key=f'm{m}',ms=median(t),runs=t,
                    p25=float(np.percentile(t,25)),p75=float(np.percentile(t,75))))
            print(case,n,[round(median(v),3) for v in runs],flush=True)
            dump(out/'interleaved.json',results)
    assert len(results)==42
if __name__=='__main__':main()
