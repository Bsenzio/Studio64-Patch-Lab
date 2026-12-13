"""CPU study. One source per role in each rotation, one model per seed."""
import json, time, psutil, sys
import numpy as np
import torch
from torch import nn
import glb, render
from glb import ROOT, HASHES, Image
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
clock=time.perf_counter
cases=list(HASHES)
out=ROOT/'docs/neural'
ck=ROOT/'research/weights'
seeds=[64,2026]
def dump(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',newline='\n')

def select(case):
    glb.A=ROOT/'docs'/('' if case==cases[0] else case)/'assets'
    render.SCALE=2 if case=='electrician' else 1
    return glb.A

def field(A,n):
    return np.fromfile(A/f'uv/field-{n}.bin','<f4').reshape(n*n,11)

def coords(f):
    n=int(len(f)**.5)
    i=np.flatnonzero(f[:,0])
    # Same-island convolution, replicate the center at invalid offsets.
    y,x=divmod(i,n)
    j=np.stack([np.clip(y+a,0,n-1)*n+np.clip(x+b,0,n-1)
                for a in (-1,0,1) for b in (-1,0,1)],1)
    j=np.where(f[j,0]==f[i,None,0],j,i[:,None])
    return n,i,j

class Atlas:
    def __init__(self,f,m):
        self.n,i,j=coords(f)
        rev=np.empty(len(f),np.int64)
        rev[i]=np.arange(len(i))
        self.pad=torch.from_numpy(rev[f[:,10].astype(int)])
        self.rgb=torch.from_numpy(f[i,1:4]/255)
        self.patch=torch.from_numpy(f[j,1:4].reshape(len(i),27)/255) if m in (3,6) else self.rgb
        self.i=i
        if m==3:return
        self.chart=torch.from_numpy(f[i,0])
        # Pool within 8 x 8 spatial bins, split by UV component.
        y,x=divmod(i,self.n)
        cells,key=np.unique(f[i,0].astype(int)*64+(y*8//self.n)*8+x*8//self.n,return_inverse=True)
        self.group=torch.from_numpy(key.astype('int64'))
        self.size=torch.bincount(self.group)[:,None].float()
        self.other=self.chart[:,None]!=torch.from_numpy(cells//64)
        if m==4:return
        self.geo=torch.from_numpy(f[i,4:10])
        # Aggregated geometric compatibility. Gap is a correspondence proxy.
        self.penalty=self.cost(self.geo)

    def pool(self,x):
        return x.new_zeros(len(self.size),x.size(1)).index_add_(0,self.group,x)/self.size

    def cost(self,g):
        a=g*g.new_tensor([1.,1.,1.,1.5,1.,2.])
        b=self.pool(a)
        return ((a*a).sum(1,True)+(b*b).sum(1)-2*a@b.T).clamp_min(0)

class Net(nn.Module):
    def __init__(self,m):
        super().__init__()
        self.m=m
        self.local=nn.Sequential(nn.Linear(27 if m in (3,6) else 3,12),nn.SiLU())
        if m>=5:self.geom=nn.Linear(6,12,bias=False)
        if m>=4:self.qkv=nn.Linear(12,24)
        self.head=nn.Sequential(nn.Linear(12 if m==3 else 20,12),nn.SiLU(),nn.Linear(12,3))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)

    def forward(self,a,ablate=''):
        x=self.local(a.patch)
        if self.m>=5:
            geo=a.geo
            if ablate in ('normal','bend'):
                geo=geo.clone()
                geo[:,slice(0,3) if ablate=='normal' else 3]=0
            x=x+self.geom(geo)
        if self.m>=4:
            q,k,v=self.qkv(x).chunk(3,1)
            scores=q@a.pool(k).T/(8**.5)
            if self.m>=5:
                scores=scores-(a.cost(geo) if geo is not a.geo else a.penalty)
                if ablate!='mask':scores=scores.masked_fill(a.other,-torch.inf)
            self.weights=scores.softmax(1)
            x=torch.cat((x,self.weights@a.pool(v)),1)
        return (a.rgb+.2*self.head(x).tanh()).clamp(0,1)

def samples(case):
    # Render UV and Lambert factor at the actual visibility samples.
    A=select(case)
    V,U,N,F,_=glb.read('low')
    ctx=render.ctx
    p=ctx.program(vertex_shader="""#version 330
    in vec3 point,normal; in vec2 tex;uniform mat3 rot;out vec2 uv;out vec3 norm;
    void main(){vec3 v=rot*point;gl_Position=vec4(v.xy/1.14,-v.z/3.,1.);
    uv=tex;norm=rot*normal;}""",fragment_shader="""#version 330
    in vec2 uv;in vec3 norm;out vec4 color;
    void main(){color=vec4(uv,.54+.46*max(0.,dot(normalize(norm),normalize(vec3(-.45,.72,1.)))),1.);}""")
    ctx.enable(render.gl.DEPTH_TEST)
    fb=ctx.simple_framebuffer((512,512),dtype='f4')
    buf=ctx.buffer(np.hstack((V*render.SCALE,N,U)).astype('f').tobytes())
    ib=ctx.buffer(F.tobytes())
    vao=ctx.vertex_array(p,[(buf,'3f 3f 2f','point','normal','tex')],ib)
    rng=np.random.default_rng(224)
    rows=[]
    for h in range(8):
        c,s=np.cos(h*np.pi/4),np.sin(h*np.pi/4)
        p['rot'].write(np.array([[c,0,-s],[0,1,0],[s,0,c]],'f').T.tobytes())
        fb.use();fb.clear();vao.render()
        uv=np.frombuffer(fb.read(components=4,dtype='f4'),'f').reshape(512,512,4)[::-1]
        common=np.asarray(Image.open(A/f'sweep/common-{h}.png'))>0
        y,x=np.unravel_index(rng.choice(np.flatnonzero(common&(uv[:,:,3]>0)),2048,replace=False),common.shape)
        target=np.asarray(Image.open(A/f'figures/high-{h}.png'))[y,x]/255.
        rows.append(np.column_stack([uv[y,x,:3],target]))
    for obj in (vao,ib,buf,fb,p):obj.release()
    u,v,light,*rgb=np.vstack(rows).T
    x,y=np.clip(u*64-.5,0,63),np.clip(v*64-.5,0,63)
    i,j=x.astype(int),y.astype(int)
    idx=[];wt=[]
    for r in (0,1):
        for t in (0,1):
            idx.append(np.minimum(j+r,63)*64+np.minimum(i+t,63))
            wt.append((1-abs(x-i-t))*(1-abs(y-j-r))*light)
    return (torch.tensor(np.array(idx).T),torch.tensor(np.array(wt).T,dtype=torch.float32)[:,:,None],
            torch.tensor(np.array(rgb).T,dtype=torch.float32))

def loss(y,a,s,batch):
    j,w,t=(x[batch] for x in s)
    err=(y[a.pad[j]]*w).sum(1)-t
    return err.square().mean()+.05*err.abs().mean()+.02*(y-a.rgb).square().mean()

def train():
    ck.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    data={k:samples(k) for k in cases}
    info=[]
    for h,test in enumerate(cases):
        train,val=cases[(h+1)%3],cases[(h+2)%3]
        for m in range(3,7):
            a,b=[Atlas(field(select(k),64),m) for k in (train,val)]
            for seed in seeds:
                torch.manual_seed(seed)
                model=Net(m)
                optim=torch.optim.Adam(model.parameters(),lr=.008,foreach=False)
                best=float('inf');hist=[]
                path=ck/f'{test}-m{m}-{seed}.pt'
                start=clock()
                for step in range(1,61):
                    optim.zero_grad()
                    batch=torch.randint(16384,(3072,))
                    l=loss(model(a),a,data[train],batch)
                    l.backward();optim.step()
                    if step%5==0:
                        with torch.no_grad():v=float(loss(model(b),b,data[val],slice(None)))
                        hist.append([step,l.item(),v])
                        if v<best:
                            best=v;epoch=step
                            torch.save(model.state_dict(),path)
                elapsed=clock()-start
                info.append(dict(train=train,val=val,test=test,m=m,seed=seed,seconds=elapsed,
                    peak_process_bytes=psutil.Process().memory_info().peak_wset,
                    parameters=sum(p.numel() for p in model.parameters()),bytes=path.stat().st_size,
                    step=epoch,validation=best,curve=hist))
                dump(out/'training.json',info)
                print(test,m,seed,epoch,best,elapsed,flush=True)
if __name__=='__main__': train()
