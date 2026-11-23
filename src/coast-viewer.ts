import './style.css';
import './coast.css';
import {AmbientLight, Color, DirectionalLight, Mesh, OrthographicCamera, Scene, Vector3, WebGLRenderer} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import sites from '../tooling/coast_sites.json';

const e = <T extends HTMLElement>(id:string)=>document.getElementById(id) as T;
const key = new URLSearchParams(location.search).get('site');
const site = sites.find(s=>s.id===key) ?? sites[0];
const title=e<HTMLHeadingElement>('title');
const observatory=site.id==='futtsu';
const port=site.id==='porttower';
const text=document.createElement('span');text.textContent=site.name;
title.replaceChildren(document.createTextNode(site.ja+' '),text);
document.title=site.name+' | 치바현 디지털 트윈';
document.querySelector('a[data-site="'+site.id+'"]')?.setAttribute('aria-current','page');
e('tower-height').textContent=site.heightM+'m';
e('position').textContent=(observatory?'북측 기둥 기준 · ':'')+site.latitude.toFixed(6)+'°N · '+site.longitude.toFixed(6)+'°E';
if(observatory)e('height-label').textContent='최상층 바닥 높이';
if(port){
  e('height-label').textContent='건물 높이 · 안테나 제외';
  e('coast-intro').textContent='도쿄만 치바항 공원에 선 125.15m 건물과 137.25m 안테나 끝을 실제 크기로 재현했습니다. 광장과 유리의 반사는 외관 연구입니다.';
}
e<HTMLAnchorElement>('authority').href=site.source;
const status=e('status'), host=e('viewport');
if(port)status.textContent='포트타워 모델을 준비하는 중…';
const tower=e<HTMLButtonElement>('tower-focus'),headland=e<HTMLButtonElement>('headland-focus');
if(observatory||port)tower.textContent='전망탑 가까이';
if(port)headland.textContent='항만 공원 조감';
const asset=import.meta.env.BASE_URL+'assets/coast/'+site.id;
let dispose=()=>{};
async function start() {
  const renderer=new WebGLRenderer({antialias:true,powerPreference:'low-power'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.6));host.append(renderer.domElement);
  const scene=new Scene();scene.background=new Color(0x294c60);
  const ambient=new AmbientLight(0xe1f3ff,1.6);scene.add(ambient);
  const sun=new DirectionalLight(0xfff0d2,2.15);sun.position.set(-175,185,130);scene.add(sun);
  const camera=new OrthographicCamera(-65,65,55,-55,.1,1700);
  const controls=new OrbitControls(camera,renderer.domElement);
  controls.minZoom=.38;controls.maxZoom=5;
  controls.maxPolarAngle=Math.PI/2-.06;
  let viewHalf=54,frame=0;
  const invalidate=()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;renderer.render(scene,camera)})};
  controls.addEventListener('change',invalidate);
  const resize=()=>{
    const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
    const half=Math.max(viewHalf,viewHalf*.71/(w/h));
    camera.left=-half*w/h;camera.right=half*w/h;camera.top=half;camera.bottom=-half;
    camera.updateProjectionMatrix();renderer.setSize(w,h,false);invalidate();
  };
  const observer=new ResizeObserver(resize);observer.observe(host);
  dispose=()=>{observer.disconnect();controls.dispose();renderer.dispose();if(frame)cancelAnimationFrame(frame);renderer.domElement.remove()};
  const {scene:object}=await new GLTFLoader().loadAsync(asset+'.glb');
  const terrain=object.children.find(item=>item instanceof Mesh && Number(item.userData.sample_count)>100);
  if(!terrain)throw Error('Missing DEM site geometry');
  let maxY=-Infinity;
  for(const item of object.children){
    if(item instanceof Mesh&&item.userData.tower_height_m===site.heightM){
      item.geometry.computeBoundingBox();
      maxY=Math.max(maxY,item.geometry.boundingBox?.max.y??-Infinity);
    }
  }
  if(!Number.isFinite(maxY))throw Error('Missing landmark geometry');
  scene.add(object);
  const south=site.id==='inubosaki';
  const closeDirection=port?new Vector3(-180,100,235):south?new Vector3(145,78,143):new Vector3(-124,60,102);
  const farDirection=port?new Vector3(-420,370,535):south?new Vector3(400,395,355):new Vector3(-415,345,380);
  function focus(wide:boolean) {
    viewHalf=wide?260:(port?88:south?42:observatory?53:32);
    if(port)controls.target.set(wide?35:0,maxY-(wide?109:67),wide?-25:0);
    else controls.target.set(wide?(observatory?100:-85):0,maxY-(wide?42:site.heightM*.52),wide?-25:observatory?11:0);
    camera.position.copy(controls.target).add(wide?farDirection:closeDirection);
    camera.zoom=1;controls.update();resize();
  }
  tower.addEventListener('click',()=>focus(false));headland.addEventListener('click',()=>focus(true));
  host.addEventListener('keydown',event=>{
    const factor=event.key==='+'?1.2:event.key==='-'?.8333:0;
    if(!factor)return;
    event.preventDefault();camera.zoom=Math.max(.38,Math.min(5,camera.zoom*factor));camera.updateProjectionMatrix();invalidate();
  });
  focus(false);tower.disabled=headland.disabled=false;host.dataset.ready='true';status.textContent='';
}
start().catch(error=>{
  dispose();
  const preview=e<HTMLImageElement>('terrain-preview');preview.src=asset+'.jpg';preview.alt=site.name+' Blender 렌더';preview.hidden=false;
  status.textContent='3D 지도를 열지 못해 Blender 렌더를 표시합니다.';
  console.error(error);
});
