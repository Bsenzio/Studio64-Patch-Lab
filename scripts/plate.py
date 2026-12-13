"""Front reference and depth-tested simplified edges for the site title plate."""
from render import *
for name in ['high','low']:
    v,u,n,f,images=read(name)
    ctx.enable(gl.DEPTH_TEST)
    fb=ctx.simple_framebuffer((1024,1024),samples=4)
    out=ctx.simple_framebuffer((1024,1024))
    fb.use();fb.clear(0,0,0,0)
    buf=ctx.buffer(np.hstack((v*SCALE,n,u)).astype('f').tobytes())
    ib=ctx.buffer(f.tobytes())
    vao=ctx.vertex_array(program,[(buf,'3f 3f 2f','point','normal','tex')],ib)
    def bind(img):
        t=ctx.texture(img.size,3,img.tobytes());t.use()
        return t
    tex=bind(images[0] if name=='high' else Image.new('RGB',(2,2),(22,81,94)))
    program['rot'].write(np.eye(3,dtype='f').tobytes())
    ctx.polygon_offset=2,2
    vao.render()
    if name=='low':
        ctx.polygon_offset=0,0
        ctx.wireframe=True;ctx.line_width=3
        edge=bind(Image.new('RGB',(2,2),(126,255,242)))
        vao.render()
    ctx.copy_framebuffer(out,fb)
    im=Image.frombytes('RGBA',(1024,1024),out.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    assert im.getbbox()
    im.save(A/f'figures/plate-{name}.webp',quality=94)
