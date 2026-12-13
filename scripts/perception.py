"""LPIPS and paired seams. Run after benchmark.py."""
from benchmark import *
import lpips
from collections import defaultdict
from scipy.ndimage import map_coordinates
def seams(base):
    v,uv,_,faces=base[:4]
    pairs=defaultdict(list)
    for face in faces:
        for i,j in zip(face,np.roll(face,-1)):
            if tuple(v[i])>tuple(v[j]):i,j=j,i
            pairs[(tuple(v[i]),tuple(v[j]))].append(uv[[i,j]])
    cuts=np.array([p for p in pairs.values() if len(p)==2 and not np.array_equal(*p)])
    return np.einsum('peij,ki->pekj',cuts,np.column_stack([np.arange(.05,1,.1),np.arange(.95,0,-.1)]))

def seam_error(img,xy):
    c=(xy*img.width-.5)[...,::-1].transpose(3,0,1,2)
    rgb=np.asarray(img).astype(float)
    v=np.array([map_coordinates(a,c,order=1,mode='nearest') for a in rgb.transpose(2,0,1)])
    return float(abs(v[:,:,0]-v[:,:,1]).mean())

def load(path):
    return torch.from_numpy(np.array(Image.open(path))).permute(2,0,1)[None].float()/127.5-1

@torch.inference_mode()
def score_perception():
    metric=lpips.LPIPS(net='squeeze').eval()
    rows=json.loads((out/'results.json').read_text())
    byview=[]
    for case in cases:
        A=select(case)
        base=glb.read('low')
        cuts=seams(base)
        ref=[load(A/f'figures/high-{h}.png') for h in range(8)]
        for row in [r for r in rows if r['case']==case]:
            n,key=row['n'],row['key']
            row.update(seam_edges=len(cuts),seam=seam_error(Image.open(A/f'textures/neural/{key}-{n}.png'),cuts))
            if key not in [f'm{i}' for i in range(7)]:continue
            vals=[float(metric(x,load(A/f'neural/{key}-{n}-{h}.png'))) for h,x in enumerate(ref)]
            row['lpips']=float(np.mean(vals))
            for h,val in enumerate(vals):byview.append(dict(case=case,n=n,key=key,yaw=h*45,lpips=val))
            print(case,n,key,row['lpips'],flush=True)
    csvout('lpips',byview)
    dump(out/'results.json',rows)
    csvout('summary',rows)
if __name__=='__main__':score_perception()
