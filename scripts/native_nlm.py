"""Single-thread CPU companion to docs/js/nlm.mjs. No chart mixing."""
from numba import njit
import numpy as np, math
from PIL import Image
from time import perf_counter
@njit(cache=True)
def filt(f,n,p=3,s=21,h=18,mode=0):
    rmax=p//2
    out=np.empty((n*n,3),np.uint8)
    radii=np.zeros(n*n,np.uint8)
    gradient=np.zeros(n*n)
    if mode==2:
        for i in range(n*n):
            if not f[i,0]:continue
            for j in (i-n,i+n,i-1,i+1):
                if 0<=j<n*n and abs(i%n-j%n)<=1 and f[j,0]==f[i,0]:
                    gradient[i]=max(gradient[i],sum3(f,i,j)**.5/(255*3**.5))
    for i in range(n*n):
        chart=f[i,0]
        if not chart:continue
        r=rmax
        if mode:
            risk=max(f[i,7],f[i,8],gradient[i])
            r=min(rmax,4-min(3,int(4*risk)))
        radii[i]=r*2+1
        x,y=i%n,i//n
        red=green=blue=total=0.
        for v in range(max(0,y-s//2),min(n,y+s//2+1)):
            for u in range(max(0,x-s//2),min(n,x+s//2+1)):
                j=v*n+u
                if f[j,0]!=chart:continue
                d=0.;count=0
                for a in range(max(-r,-y,-v),min(r,n-1-y,n-1-v)+1):
                    for b in range(max(-r,-x,-u),min(r,n-1-x,n-1-u)+1):
                        t=a*n+b
                        if f[i+t,0]!=chart or f[j+t,0]!=chart:continue
                        d+=sum3(f,i+t,j+t)
                        count+=1
                d/=3*count*255**2
                if mode:
                    d+=.06*max(0.,1.-f[i,4]*f[j,4]-f[i,5]*f[j,5]-f[i,6]*f[j,6])
                    d+=.03*(f[i,7]-f[j,7])**2+.02*(f[i,8]-f[j,8])**2+.04*(f[i,9]-f[j,9])**2
                    if mode==2:d+=.04*(gradient[i]-gradient[j])**2
                w=math.exp(-d/(h/255)**2)
                total+=w;red+=w*f[j,1];green+=w*f[j,2];blue+=w*f[j,3]
        out[i,0]=round(red/total);out[i,1]=round(green/total);out[i,2]=round(blue/total)
    for i in range(n*n):
        if not f[i,0]:out[i]=out[int(f[i,10])]
    return out.reshape(n,n,3),radii.reshape(n,n)

@njit(inline='always')
def sum3(f,i,j):
    return (f[i,1]-f[j,1])**2+(f[i,2]-f[j,2])**2+(f[i,3]-f[j,3])**2

def area(f,n):
    # Input is the archived, rounded 256-square projection.
    s=256//n
    blocks=f.reshape(n,s,n,s,11).transpose(0,2,1,3,4).reshape(n*n,s*s,11)
    ids=blocks[:,:,0]
    cnt=np.array([(ids==i).sum(1) for i in range(1,int(ids.max())+1)])
    keep=ids==(cnt.argmax(0)+1)[:,None]
    return np.rint((blocks[:,:,1:4]*keep[:,:,None]).sum(1)/np.maximum(1,keep.sum(1))[:,None]).astype('uint8')

if __name__=='__main__':
    from glb import A
    f=np.fromfile(A/'uv/field-64.bin','<f4').reshape(-1,11).astype(float)
    for mode,key in [(0,'nlm-3'),(1,'adaptive-9'),(2,None)]:
        start=perf_counter()
        x,_=filt(f,64,9 if mode else 3,21,18,mode)
        print(mode,perf_counter()-start)
        if key:print(np.count_nonzero(x!=np.array(Image.open(A/f'textures/w21-{key}.png'))))
