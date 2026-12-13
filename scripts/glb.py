"""Read this experiment's packed GLBs and write one indexed, opaque RGB mesh."""
import io, json, struct, os
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CASE = os.getenv('STUDIO64_CASE','seashell')
HASHES = {
    'seashell':'6487e8af223dd6286324a02b9b7ded6d2a60ee9a0e9cc9eb0d2a281a931793cc',
    'electrician':'7f9d36dd05e2f7af58c8d91dd529a7fa399dcf739085ae24cce6dd8d2c8e475b',
    'sunscreen':'0439e5e6491c4b8e62b031121b6630e40f54dcbf2810bb4efe3cfe1deeeb2889'
}
if CASE not in HASHES:
    raise ValueError(CASE)
A = ROOT/'docs'/('' if CASE=='seashell' else CASE)/'assets'
SCALE = 2 if CASE=='electrician' else 1
def read(name):
    data = (A/f'models/{name}.glb').read_bytes()
    assert data[:4]==b'glTF' and len(data)==struct.unpack_from('<I',data,8)[0]
    end = 20 + struct.unpack_from('<I',data,12)[0]
    j = json.loads(data[20:end])
    def view(i):
        v=j['bufferViews'][i]
        start=end+8+v.get('byteOffset',0)
        return data[start:start+v['byteLength']]
    def array(i):
        a=j['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    p=j['meshes'][0]['primitives'][0]
    imgs=[Image.open(io.BytesIO(view(i['bufferView']))) for i in j['images']]
    return (*[array(p['attributes'][k]) for k in ('POSITION','TEXCOORD_0','NORMAL')],
            array(p['indices']).reshape(-1,3), imgs)

def write(name,V,U,N,F):
    views=[]; access=[]; buf=bytearray()
    def append(data):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data); buf.extend(bytes(-len(data)%4))
    for i,(x,t) in enumerate(zip([V,U,N,F],['VEC3','VEC2','VEC3','SCALAR'])):
        x=x.astype('<u4' if i==3 else '<f4')
        append(x.tobytes())
        access.append(dict(bufferView=i,componentType=5125 if i==3 else 5126,
                           count=x.size if i==3 else len(x),type=t))
        if i==0: access[0].update(min=x.min(0).tolist(),max=x.max(0).tolist())
    append((A/f'textures/{name}.png').read_bytes())
    j=dict(asset=dict(version='2.0'),buffers=[dict(byteLength=len(buf))],bufferViews=views,accessors=access,
           images=[dict(mimeType='image/png',bufferView=4)],textures=[dict(source=0,sampler=0)],
           samplers=[dict(magFilter=9729,minFilter=9729,wrapS=33071,wrapT=33071)],
           materials=[dict(doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1,baseColorTexture=dict(index=0)))],
           meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,TEXCOORD_0=1,NORMAL=2),indices=3,material=0)])],
           nodes=[dict(mesh=0)],scenes=[dict(nodes=[0])],scene=0)
    header=json.dumps(j,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    (A/f'models/{name}.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(header)+len(buf)+28,len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

if __name__=='__main__':
    V,U,N,F,I=read('high')
    print(len(V),len(F),[(i.size,i.mode) for i in I])
    for i,m in enumerate(I):
        m.thumbnail((300,300));m.save(ROOT.parent/f'map{i}.png')
