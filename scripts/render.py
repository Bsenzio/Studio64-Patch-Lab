"""Offscreen comparisons. Input and framebuffer use encoded RGB values."""
import moderngl as gl
from glb import *
from bake import factors
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.metrics import structural_similarity
ctx=gl.create_standalone_context()
program=ctx.program(vertex_shader="""#version 330
in vec3 point, normal; in vec2 tex;
uniform mat3 rot;
out vec2 uv; out vec3 norm;
void main(){
  vec3 p=rot*point;
  gl_Position=vec4(p.xy/1.14,-p.z/3.,1.);
  uv=tex; norm=rot*normal;
}""",fragment_shader="""#version 330
in vec2 uv; in vec3 norm; uniform sampler2D texmap; out vec4 color;
void main(){
 float key=max(0.,dot(normalize(norm),normalize(vec3(-.45,.72,1.))));
 color=vec4(texture(texmap,uv).rgb*(.54+.46*key),1.);
}""")
uvprog=ctx.program(vertex_shader="""#version 330
in vec2 tex; in vec3 rgb; out vec3 c;
void main(){gl_Position=vec4(2.*tex-1.,0.,1.);c=rgb;}
""",fragment_shader="""#version 330
in vec3 c;out vec4 color;
void main(){color=vec4(c,1.);}
""")

def charts(name,V,U,F,res):
    err,dist=factors(V,U,F)
    # Connectivity of exported UV-split vertex indices.
    count,labs=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(V),len(V))),directed=False)
    base=np.random.default_rng(64).uniform(.28,1,(count,3))
    heat=np.clip(abs(err)/3,0,1)[:,None]
    shades=heat*[1,.32,.18]+(1-heat)*[.05,.35,.54]
    ctx.disable(gl.DEPTH_TEST)
    def draw(size,col,wire=False):
        fb=ctx.simple_framebuffer((size,size),components=4);fb.use();fb.clear(.048,.09,.14,0)
        data=np.hstack((U[F.ravel()],np.repeat(col,3,axis=0))).astype('f')
        buf=ctx.buffer(data.tobytes());vao=ctx.vertex_array(uvprog,[(buf,'2f 3f','tex','rgb')])
        ctx.wireframe=wire
        for _ in range(3):
            fb.use();ctx.viewport=(0,0,size,size)
            vao.render(vertices=len(data))
            out=np.frombuffer(fb.read(components=4),np.uint8).reshape(size,size,4)
            if out[:,:,3].any():break
        assert out[:,:,3].any()
        ctx.wireframe=False
        vao.release();buf.release();fb.release()
        return out
    for tag,im in [('islands',draw(res,base[labs[F[:,0]]])),('layout',draw(2048 if name=='high' else 1024,np.tile([.36,.88,.85],(len(F),1)),True)),('stretch',draw(1024,shades))]:
        if tag=='islands':
            occupancy=float((im[:,:,3]>0).mean())
            if name=='high': Image.fromarray(im[:,:,3]).save(A/'uv/high-mask.png')
        if tag=='islands' and name=='low': im=draw(1024,base[labs[F[:,0]]])
        Image.fromarray(im[:,:,:3]).save(A/f'uv/{name}-{tag}.png')
    assert 0<occupancy<1
    return dict(area_error_bits=dist,coverage=occupancy,components=int(count))

def renders(V,U,N,F,img):
    ctx.enable(gl.DEPTH_TEST)
    fb=ctx.simple_framebuffer((512,512));fb.use()
    buf=ctx.buffer(np.hstack((V*SCALE,N,U)).astype('f').tobytes())
    ib=ctx.buffer(F.tobytes())
    vao=ctx.vertex_array(program,[(buf,'3f 3f 2f','point','normal','tex')],ib)
    tex=ctx.texture(img.size,3,img.tobytes());tex.use()
    tex.filter=gl.LINEAR,gl.LINEAR
    tex.repeat_x=tex.repeat_y=False
    views=[]
    for yaw in range(0,360,45):
        a=np.radians(yaw);c=np.cos(a);s=np.sin(a)
        rot=np.array([[c,0,-s],[0,1,0],[s,0,c]])
        program['rot'].write(rot.T.astype('f').tobytes())
        fb.clear(.075,.10,.14,0);vao.render()
        views.append(np.frombuffer(fb.read(components=4),np.uint8).reshape(512,512,4)[::-1].copy())
    for obj in (tex,vao,ib,buf,fb):obj.release()
    return views

def scores(x,y):
    a,b=x[:,:,:3],y[:,:,:3]
    delta=abs(a.astype(float)-b)
    return dict(psnr=float(10*np.log10(255**2/(delta**2).mean())),
                ssim=float(structural_similarity(a,b,channel_axis=2,data_range=255)),
                mae=float(delta[(x[:,:,3]>0)|(y[:,:,3]>0)].mean()))

if __name__=='__main__':
    models={}; metrics={}; uv={}
    for name in ('high','low','nlm','adaptive'):
        if name in ('nlm','adaptive'):
            raw=A/f'metrics/{name}.rgba'
            Image.frombytes('RGBA',(64,64),raw.read_bytes()).convert('RGB').save(A/f'textures/{name}.png')
            write(name,*models['low'][:4])
        V,U,N,F,I=models[name]=read(name)
        if name in ('high','low'):uv=charts(name,V,U,F,I[0].width)
        else:
            for x,y in zip(models['low'][:4],models[name][:4]):assert np.array_equal(x,y)
        views=renders(V,U,N,F,I[0])
        rec=metrics[name]=dict(vertices=len(V),triangles=len(F),side=I[0].width,maps=len(I),
            rgb_bytes=sum(m.width*m.height*3 for m in I),glb_bytes=(A/f'models/{name}.glb').stat().st_size,**uv)
        if name=='high':ref=views
        else:
            single=[scores(x,y) for x,y in zip(ref,views)]
            rec.update({key:float(np.mean([s[key] for s in single])) for key in single[0]})
            rec['views']=single
        for i,v in enumerate(views):
            Image.fromarray(v[:,:,:3]).save(A/f'figures/{name}-{i}.png')
        print(name,{k:v for k,v in rec.items() if k!='views'})
    (A/'metrics/results.json').write_text(json.dumps(metrics,indent=2),newline='\n')
