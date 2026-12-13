import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js';

const $=id=>document.getElementById(id);
const panels=[],loader=new GLTFLoader();
let synced=true, changing=false;
function draw(p){
  if(p.mesh) p.renderer.render(p.scene,p.camera);
}
function style(p){
  if(!p.mesh)return;
  const sample=$('filter').value==='Linear'?T.LinearFilter:T.NearestFilter;
  for(const map of Object.values(p.native).filter(x=>x?.isTexture)){
    map.minFilter=map.magFilter=sample;
    map.needsUpdate=true;
  }
  p.mesh.material=p.materials[$('mode').selectedIndex];
  draw(p);
}
function update(p){
  if(changing)return;
  changing=true;
  draw(p);
  if(synced)for(const q of panels)if(q!==p){
    q.camera.position.copy(p.camera.position);
    q.orbit.target.copy(p.orbit.target);
    q.orbit.update();draw(q);
  }
  changing=false;
}
function mount(el){
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(38,1,.01,50);
  const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  el.append(renderer.domElement);
  camera.position.set(0,0,3.28);
  const orbit=new OrbitControls(camera,renderer.domElement);
  orbit.minDistance=1.18;orbit.maxDistance=14;
  orbit.update();orbit.saveState();
  const p={scene,camera,renderer,orbit};
  panels.push(p);
  orbit.addEventListener('change',()=>update(p));
  el.ondblclick=()=>orbit.reset();
  const key=new T.DirectionalLight(0xfff9f3,2.25);
  key.position.set(-3,5,6);
  camera.add(key);
  scene.add(camera,new T.HemisphereLight(0xf8fcff,0xd2e2f2,1.52));
  new ResizeObserver(()=>{
    camera.aspect=el.clientWidth/el.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(el.clientWidth,el.clientHeight,false);
    draw(p);
  }).observe(el);
  const status=el.querySelector('output');
  loader.load(el.dataset.src || 'assets/models/'+el.id+'.glb',g=>{
    g.scene.scale.setScalar(Number(document.body.dataset.scale||1));
    const mesh=g.scene.children[0];
    p.mesh=mesh;
    p.native=mesh.material;
    p.materials=[new T.MeshLambertMaterial({map:p.native.map,side:T.DoubleSide}),
      new T.MeshBasicMaterial({color:0x78f5dc,wireframe:true,side:T.DoubleSide}),
      new T.MeshStandardMaterial({color:0xc0d2da,roughness:.78,side:T.DoubleSide}),p.native];
    scene.add(g.scene);style(p);
    status.textContent='';
    el.dataset.triangles=mesh.geometry.index.count/3;
  },e=>{
    // Decoded fetch bytes can exceed the transfer's compressed Content-Length.
    status.textContent='Loading · '+(e.loaded/1048576).toFixed(2)+' MiB';
  },err=>{
    status.textContent='Model unavailable. Reload to retry.';console.error(err);
  });
}
for(const el of document.querySelectorAll('.stage')){
  try{mount(el)}catch(e){el.querySelector('output').textContent='Enable WebGL 2 to view this mesh.';console.error(e)}
}
$('sync').onclick=()=>{
  synced=!synced;$('sync').setAttribute('aria-pressed',synced);
  if(synced && panels.length)update(panels[0]);
};
$('reset').onclick=()=>panels.forEach(p=>p.orbit.reset());
$('mode').onchange=$('filter').onchange=()=>panels.forEach(style);
