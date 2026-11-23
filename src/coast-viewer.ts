import './style.css';
import './coast.css';
import {AmbientLight, Color, DirectionalLight, Mesh, OrthographicCamera, Scene, Vector3, WebGLRenderer} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import sites from '../tooling/coast_sites.json';
import {findMeasuredTerrain, repairStrataNormals} from './coast-geometry';

const e = <T extends HTMLElement>(id:string)=>document.getElementById(id) as T;
const key = new URLSearchParams(location.search).get('site');
const site = sites.find(s=>s.id===key) ?? sites[0];
const title=e<HTMLHeadingElement>('title');
const observatory=site.id==='futtsu';
const port=site.id==='porttower';
const beach=site.id==='katakai';
const cliff=site.id==='byobugaura';
const island=site.id==='niemonjima';
const bay=site.id==='tateyama';
const geoscene=beach||cliff||island||bay;
const text=document.createElement('span');text.textContent=site.name;
title.replaceChildren(document.createTextNode(site.ja+' '),text);
document.title=site.name+' | 치바현 디지털 트윈';
document.querySelector('a[data-site="'+site.id+'"]')?.setAttribute('aria-current','page');
e('tower-height').textContent=geoscene?'1.44km':site.heightM+'m';
e('position').textContent=(observatory?'북측 기둥 기준 · ':'')+site.latitude.toFixed(6)+'°N · '+site.longitude.toFixed(6)+'°E';
if(observatory)e('height-label').textContent='최상층 바닥 높이';
if(port){
  e('height-label').textContent='건물 높이 · 안테나 제외';
  e('coast-intro').textContent='도쿄만 치바항 공원에 선 125.15m 건물과 137.25m 안테나 끝을 실제 크기로 재현했습니다. 광장과 유리의 반사는 외관 연구입니다.';
}
const authority=e<HTMLAnchorElement>('authority');
authority.href=site.source;
if(beach){
  e('height-label').textContent='연구 구역 한 변';
  e('coast-intro').textContent='구주쿠리 해안의 넓은 모래톱이 태평양과 만나는 구간입니다. 표고는 12m 간격 실측 자료, 조간대 색과 파도는 사진을 참고한 시각적 재현입니다.';
  authority.textContent='구주쿠리마치 관광협회 사진과 설명';
  e('position').prepend('장면 기준점 · ');
  e('coast-legend').textContent='GSI 표고·지도 기반 · 파도와 지면 색은 연출';
}
if(cliff){
  e('height-label').textContent='연구 구역 한 변';
  e('dem-spacing').textContent='8m';
  e('coast-intro').textContent='조시 마리나 서쪽에서 태평양을 마주하는 뵤부가우라입니다. 표고로 절벽의 높이와 형태를 잡고, 사진에서 보이는 지층의 색과 결을 재현했습니다.';
  authority.textContent='조시 지오파크 지층 해설과 사진';
  e('position').prepend('장면 기준점 · ');
  e('coast-legend').textContent='GSI 표고·정사사진 기반 · 지층 선과 파도는 연출';
}
if(island){
  e('height-label').textContent='연구 구역 한 변';
  e('dem-spacing').textContent='8m';
  e('coast-intro').textContent='치바 남쪽 가모가와 연안의 니에몬지마와 후토미 해안입니다. 섬과 본토의 실제 표고 위에 지도에서 읽어낸 암반 지형과 항구 윤곽을 더했습니다.';
  authority.textContent='가모가와시 공식 안내와 사진';
  e('position').prepend('장면 기준점 · ');
  e('coast-legend').textContent='GSI 표고·지도 기반 · 수면, 암반 높이, 수목은 연출';
}
if(bay){
  e('height-label').textContent='연구 구역 한 변';
  e('dem-spacing').textContent='8m';
  e('coast-intro').textContent='보소반도 남서쪽, 다테야마만으로 뻗은 유히 잔교와 해안입니다. 지도와 항공사진으로 잔교의 T자 윤곽을 읽고, 주변 육지에 일본 국토지리원 표고를 적용했습니다.';
  authority.textContent='다테야마시 공식 잔교 안내';
  e('position').prepend('장면 기준점 · ');
  e('coast-legend').textContent='GSI 표고·정사사진 기반 · 시설 높이와 수면은 근사';
}
const status=e('status'), host=e('viewport');
if(bay)status.textContent='다테야마만과 유히 잔교 모델을 준비하는 중…';
if(island)status.textContent='니에몬지마와 후토미 해안 모델을 준비하는 중…';
if(cliff)status.textContent='뵤부가우라 절벽 모델을 준비하는 중…';
if(beach)status.textContent='가타카이 중앙해안 모델을 준비하는 중…';
if(port)status.textContent='포트타워 모델을 준비하는 중…';
const tower=e<HTMLButtonElement>('tower-focus'),headland=e<HTMLButtonElement>('headland-focus');
if(observatory||port)tower.textContent='전망탑 가까이';
if(port)headland.textContent='항만 공원 조감';
if(beach){tower.textContent='물가 가까이';headland.textContent='해변 조감';}
if(cliff){tower.textContent='지층 가까이';headland.textContent='해안 조감';}
if(island){tower.textContent='섬과 암반 가까이';headland.textContent='섬·후토미 조감';}
if(bay){tower.textContent='유히 잔교 가까이';headland.textContent='해안 조감';}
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
  let viewHalf=54,horizontalFloor=0,frame=0;
  const invalidate=()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;renderer.render(scene,camera)})};
  controls.addEventListener('change',invalidate);
  const resize=()=>{
    const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
    // Keep both tips of the long Tateyama pier within narrow touch viewports.
    const minHorizontalHalf=Math.max(horizontalFloor,viewHalf*.71);
    const half=Math.max(viewHalf,minHorizontalHalf/(w/h));
    camera.left=-half*w/h;camera.right=half*w/h;camera.top=half;camera.bottom=-half;
    camera.updateProjectionMatrix();renderer.setSize(w,h,false);invalidate();
  };
  const observer=new ResizeObserver(resize);observer.observe(host);
  dispose=()=>{observer.disconnect();controls.dispose();renderer.dispose();if(frame)cancelAnimationFrame(frame);renderer.domElement.remove()};
  const {scene:object}=await new GLTFLoader().loadAsync(asset+'.glb');
  const terrain=findMeasuredTerrain(object);
  if(!terrain)throw Error('Missing DEM site geometry');
  if(cliff)repairStrataNormals(terrain);
  let maxY=-Infinity;
  for(const item of object.children){
    if(item instanceof Mesh&&item.userData.tower_height_m===site.heightM){
      item.geometry.computeBoundingBox();
      maxY=Math.max(maxY,item.geometry.boundingBox?.max.y??-Infinity);
    }
  }
  if(!geoscene && !Number.isFinite(maxY))throw Error('Missing landmark geometry');
  scene.add(object);
  const south=site.id==='inubosaki';
  const closeDirection=port?new Vector3(-180,100,235):south?new Vector3(145,78,143):new Vector3(-124,60,102);
  const farDirection=port?new Vector3(-420,370,535):south?new Vector3(400,395,355):new Vector3(-415,345,380);
  function focus(wide:boolean) {
    if(bay){
      viewHalf=wide?320:282;horizontalFloor=wide?394:370;
      controls.target.set(wide?-130:-144,wide?4:2,wide?-88:-135);
      camera.position.copy(controls.target).add(wide?new Vector3(-635,581,-730):new Vector3(-583,287,595));
      camera.zoom=1;controls.update();resize();return;
    }
    if(island){
      viewHalf=wide?320:177;
      controls.target.set(wide?-146:-8,9,wide?-108:-28);
      camera.position.copy(controls.target).add(wide?new Vector3(587,363,648):new Vector3(307,196,411));
      camera.zoom=1;controls.update();resize();return;
    }
    if(cliff){
      viewHalf=wide?325:125;
      controls.target.set(wide?-8:-245,wide?16:22,wide?50:18);
      camera.position.copy(controls.target).add(wide?new Vector3(369,414,560):new Vector3(-286,153,305));
      camera.zoom=1;controls.update();resize();return;
    }
    if(beach){
      viewHalf=wide?370:225;
      controls.target.set(wide?105:118,0,wide?112:204);
      camera.position.copy(controls.target).add(wide?new Vector3(660,575,680):new Vector3(450,282,270));
      camera.zoom=1;controls.update();resize();return;
    }
    viewHalf=wide?260:(port?88:south?42:observatory?53:32);
    if(port)controls.target.set(wide?35:0,maxY-(wide?109:67),wide?-25:0);
    else controls.target.set(wide?(observatory?100:-85):0,maxY-(wide?42:(site.heightM??0)*.52),wide?-25:observatory?11:0);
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
