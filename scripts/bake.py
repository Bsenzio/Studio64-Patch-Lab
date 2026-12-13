"""Build one charted mesh, then sample the closest reference triangle at 256²."""
from glb import *
from time import perf_counter as now
from scipy.ndimage import map_coordinates, distance_transform_edt
import pymeshlab as pm
import igl, xatlas, hashlib

def unit(x):
    return x/np.maximum(1e-15,np.linalg.norm(x,axis=-1,keepdims=True))

def factors(v,u,f):
    tri=v[f].astype(float)
    a=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    uv=u[f].astype(float)
    b=abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
    log=np.log2(np.maximum(1e-12,(b/b.sum())/np.maximum(1e-15,a/a.sum())))
    return log,float(np.average(abs(log),weights=a))

def simplify(V,F):
    ms=pm.MeshSet()
    ms.add_mesh(pm.Mesh(V.astype(float),F.astype('int32')))
    ms.meshing_remove_duplicate_vertices()
    ms.meshing_remove_duplicate_faces()
    if CASE=='electrician':
        # Keep the main silhouette and avoid spending the budget on tiny detached parts.
        ms.meshing_remove_connected_component_by_diameter(mincomponentdiag=pm.PureValue(0.065))
    for attempt in range(5):
        ms.meshing_repair_non_manifold_edges()
        ms.meshing_repair_non_manifold_vertices()
        ms.meshing_close_holes(maxholesize=24,selfintersection=CASE!='electrician')
        stats=ms.get_topological_measures()
        print(stats)
        if stats['is_mesh_two_manifold'] and stats['boundary_edges']==0: break
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=224,preservetopology=True,preservenormal=True)
    stats=ms.get_topological_measures()
    print(stats)
    assert stats['is_mesh_two_manifold'] and stats['boundary_edges']==0 and stats['faces_number']==224
    w=ms.current_mesh().vertex_matrix().astype('f')
    f=ms.current_mesh().face_matrix()
    n=unit(igl.per_vertex_normals(w.astype(float),f.astype('int64')))
    atlas=xatlas.Atlas()
    atlas.add_mesh(w,f.astype('uint32'))
    opt=xatlas.PackOptions()
    opt.padding=1; opt.resolution=64; opt.bruteForce=True
    atlas.generate(pack_options=opt)
    assert atlas.atlas_count==1
    m,t,u=atlas[0]
    charts=atlas.get_mesh_vertex_assignment(0)[1][t[:,0]]+1
    u=.02+.96*u
    print('atlas',len(m),len(t),charts.max(),atlas.width,atlas.height)
    return w[m],u,n[m],t,charts

def bake(V,U,F,I,v,u,n,f,charts):
    # Center tests in the glTF top-left UV convention.
    face=np.full((256,256),-1,int)
    bary=np.zeros((256,256,3))
    for i,tri in enumerate(u[f]*256):
        x,y=tri.min(0).astype(int)
        r,b=tri.max(0).astype(int)+1
        yy,xx=np.mgrid[y:b,x:r]
        z=np.stack((xx+.5,yy+.5,np.ones_like(xx)),2)@np.linalg.inv(np.c_[tri,np.ones(3)])
        valid=(z>=-1e-7).all(2)
        face[y:b,x:r][valid]=i
        bary[y:b,x:r][valid]=z[valid]
    inside=face>=0
    j=face[inside]; weights=bary[inside,:,None]
    pts=(v[f[j]]*weights).sum(1)
    d,index,nearest=igl.point_mesh_squared_distance(pts,V.astype(float),F.astype('int64'))
    src=V[F[index]].astype(float)
    b=igl.barycentric_coordinates(nearest,*[np.ascontiguousarray(src[:,k]) for k in range(3)])
    coords=(U[F[index]]*b[:,:,None]).sum(1)
    im=np.array(I[0])
    pixels=np.stack([map_coordinates(c,(coords[:,::-1]*im.shape[:2]-.5).T,order=1,mode='grid-wrap') for c in im.transpose(2,0,1)],1)
    normal=unit((n[f[j]]*weights).sum(1))
    # Within-face dispersion of smooth corner normals as a curvature proxy.
    bend=np.clip((1-np.linalg.norm(n[f].mean(1),axis=1))/.14,0,1)
    dist=factors(v,u,f)[0]
    gap=np.sqrt(d)/np.linalg.norm(np.ptp(V,axis=0))
    field=np.zeros((256,256,10))
    field[inside]=np.c_[charts[j],pixels,normal,bend[j],np.clip(abs(dist[j])/3,0,1),np.clip(gap/.03,0,1)]
    return field,float(gap.mean())

def reduce(field,size):
    # Choose the majority covered island per footprint. Never average two charts.
    s=256//size
    tiles=field.reshape(size,s,size,s,10).transpose(0,2,1,3,4).reshape(size*size,s*s,10)
    ids=tiles[:,:,0]
    counts=np.stack([(ids==i).sum(1) for i in range(1,int(ids.max())+1)],1)
    winner=np.where(counts.max(1)>0,counts.argmax(1)+1,0)
    keep=ids==winner[:,None]
    g=((tiles*keep[:,:,None]).sum(1)/keep.sum(1)[:,None]).reshape(size,size,10)
    g[:,:,4:7]=unit(g[:,:,4:7])
    valid=g[:,:,0]>0
    pad=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    idx=np.ravel_multi_index(tuple(pad),valid.shape)
    g[:,:,1:4]=np.rint(g[:,:,1:4])
    packed=np.dstack([g,idx]).astype('<f4')
    packed.tofile(A/f'uv/field-{size}.bin')
    img=g[:,:,1:4].astype('uint8')
    def save(path,a): Image.fromarray(a).save(A/(path+'.png'))
    if size==256: save('textures/bake',img[tuple(pad)])
    if size==64:
        save('textures/low',img[tuple(pad)])
        save('uv/unpadded',img)
        save('uv/mask',valid.astype('uint8')*255)
        # Equal 3x3 sampling footprint to show black background leakage.
        from scipy.ndimage import uniform_filter
        for key,rgb in [('bleed',img),('guard',img[tuple(pad)])]:
            blurred=uniform_filter(rgb.astype(float),(3,3,1))
            save('uv/'+key,(blurred*valid[:,:,None]).astype('uint8'))
        return int(valid.sum())

if __name__=='__main__':
    assert hashlib.sha256((A/'models/high.glb').read_bytes()).hexdigest()==HASHES[CASE]
    V,U,N,F,I=read('high')
    I[0].save(A/'textures/high.png')
    t=now()
    v,u,n,f,charts=simplify(V,F)
    split=now()
    field,gap=bake(V,U,F,I,v,u,n,f,charts)
    for size in [32,64,128,256]:
        count=reduce(field,size)
        if size==64: occupied=count
    end=now()
    write('low',v,u,n,f)
    info=dict(mesh_s=split-t,bake_s=end-split,occupied64=occupied,charts=int(charts.max()),mean_gap_fraction=gap)
    print(info)
    (A/'metrics/preparation.json').write_text(json.dumps(info,indent=2),newline='\n')
