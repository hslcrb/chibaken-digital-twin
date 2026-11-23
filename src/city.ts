import { AmbientLight, Color, DirectionalLight, Mesh, OrthographicCamera, Scene, Vector3, WebGLRenderer } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export async function mountCity(host:HTMLElement, overview:HTMLButtonElement, detail:HTMLButtonElement,status:HTMLElement) {
 const renderer=new WebGLRenderer({antialias:true,powerPreference:'low-power'});
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));
 const scene=new Scene();scene.background=new Color(0x263c48);
 scene.add(new AmbientLight(0xeaf3ff,1.25));
 const sun=new DirectionalLight(0xfff3db,2.75);sun.position.set(-750,1100,600);scene.add(sun);
 const camera=new OrthographicCamera(-1400,1400,1400,-1400,.5,14000);
 const canvas=renderer.domElement;
 host.append(canvas);
 const controls=new OrbitControls(camera,canvas);
 controls.minZoom=.55;controls.maxZoom=10;controls.maxPolarAngle=Math.PI*.485;
 let half=1250, frame=0;
 const render=()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;renderer.render(scene,camera)})};
 const size=()=>{
   const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
   const aspect=w/h,vertical=Math.max(half,half*.75/aspect);
   camera.left=-vertical*aspect;camera.right=vertical*aspect;camera.bottom=-vertical;camera.top=vertical;
   camera.updateProjectionMatrix();renderer.setSize(w,h,false);render();
 };
 const observer=new ResizeObserver(size);
 observer.observe(host);controls.addEventListener('change',render);
 const keys=(event:KeyboardEvent)=>{
   const scale=event.key==='+'?1.18:event.key==='-'?1/1.18:0;
   if(!scale)return;
   event.preventDefault();camera.zoom=Math.max(.55,Math.min(10,scale*camera.zoom));camera.updateProjectionMatrix();render();
 };
 const dispose=()=>{
   observer.disconnect();controls.dispose();
   if(frame)cancelAnimationFrame(frame);host.removeEventListener('keydown',keys);
   scene.traverse(mesh=>{if(mesh instanceof Mesh){mesh.geometry.dispose();for(const m of [mesh.material].flat())m.dispose();}});
   renderer.dispose();canvas.remove();
 };
 try{
   const path=import.meta.env.BASE_URL+'assets/city/chiba-centre.glb';
   const gltf=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(path,e=>{if(e.total)status.textContent='도시 모델 '+Math.floor(e.loaded/e.total*100)+'%'});
   if(!gltf.scene.getObjectByName('GSI_terrain_metres') && !gltf.scene.children.some(o=>o.name.startsWith('GSI')))throw Error('Missing CityGML terrain');
   if(!gltf.scene.children.some(o=>o.name.startsWith('PLATEAU_LoD2')))throw Error('Missing building geometry');
   scene.add(gltf.scene);
 }catch(error){dispose();throw error;}
 const focus=(close:boolean)=>{
   half=close?420:1260;
   controls.target.set(close?660:390,close?32:12,close?-220:85);
   camera.position.copy(controls.target).add(close?new Vector3(-650,520,590):new Vector3(-1250,1648,1565));
   camera.zoom=1;controls.update();size();
 };
 overview.addEventListener('click',()=>focus(false));detail.addEventListener('click',()=>focus(true));
 canvas.addEventListener('webglcontextlost',event=>{event.preventDefault();status.textContent='그래픽 연결이 끊겼습니다. 다시 열어 주세요.'});
 canvas.addEventListener('webglcontextrestored',()=>{status.textContent='';render();});
 host.addEventListener('keydown',keys);
 focus(false);overview.disabled=detail.disabled=false;status.textContent='';host.dataset.ready='true';
 return dispose;
}
