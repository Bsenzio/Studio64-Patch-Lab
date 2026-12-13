"""Optional interoperability copy. Evaluation and viewer both use the original."""
import os
os.environ['STUDIO64_CASE']='electrician'
from glb import *
import hashlib

source=A/'models/high.glb'
data=bytearray(source.read_bytes())
assert hashlib.sha256(data).hexdigest()==HASHES[CASE]
end=20+struct.unpack_from('<I',data,12)[0]
j=json.loads(data[20:end])
v,u,n,f,_=read('high')
access=j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['NORMAL']]
view=j['bufferViews'][access['bufferView']]
start=end+8+view.get('byteOffset',0)+access.get('byteOffset',0)
assert 'byteStride' not in view and access['componentType']==5126
indices=np.flatnonzero(np.linalg.norm(n,axis=1)==0)
assert indices.tolist()==[3470,3706]
for i in indices:
    face,=f[(f==i).any(axis=1)]
    a,b,c=v[face].astype(float)
    normal=np.cross(b-a,c-a)
    assert np.linalg.norm(normal)>0
    struct.pack_into('<3f',data,start+int(i)*12,*(normal/np.linalg.norm(normal)))
(A/'models/repaired.glb').write_bytes(data)
v2,u2,n2,f2,_=read('repaired')
assert all(np.array_equal(a,b) for a,b in [(v,v2),(u,u2),(f,f2)])
assert np.allclose(np.linalg.norm(n2,axis=1),1,atol=1e-5)
print('Replaced two zero normals in repaired.glb only.')
