import { Mesh } from 'three';
import type { Scene, Object3D } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
type Mode = 'surface'|'bed';
type Point = { label:string; lon:number; lat:number; zoom:number };
export const coastViews: Readonly<Record<string,Point>> = {
  sanbanze:{label:'산반제 · 三番瀬', lon:139.977, lat:35.658, zoom:4.1},
  futtsu:{label:'후쓰곶과 우라가 수로 · 富津岬', lon:139.780, lat:35.293, zoom:3.7},
  inubosaki:{label:'이누보사키 · 犬吠埼', lon:140.850, lat:35.701, zoom:4},
  kujukuri:{label:'구주쿠리 해안 · 九十九里浜', lon:140.455, lat:35.525, zoom:2.5},
  tateyama:{label:'다테야마만 · 館山湾', lon:139.828, lat:34.996, zoom:4.4},
};
export function coastTarget(view: Point): [number,number,number] {
  const kmPerDegree = Math.PI * 6371.0088 / 180;
  return [(view.lon-140.3)*kmPerDegree*Math.cos(35.5*Math.PI/180),0,-(view.lat-35.5)*kmPerDegree];
}
export function depthReadout(worldY: number, exaggeration: number): string {
  // Native depth is not the scene's artistically exaggerated Y value.
  const roundedDepth=Math.max(1,Math.round(-(worldY+.07)*1000/exaggeration));
  return '격자 보간 수심 약 '+new Intl.NumberFormat('ko-KR').format(roundedDepth)+' m · 항해용 아님';
}
interface Options {
  scene: Scene; base: string; fallback: Object3D|undefined; select: HTMLSelectElement;
  status: HTMLElement; invalidate: () => void; loaded?: (marineRoot:Object3D) => void;
}
export function initMarine({scene,base,fallback,select,status,invalidate,loaded}: Options) {
  let water: Mesh | null=null, bed: Mesh | null=null, context: Mesh | null=null;
  let load: Promise<void>|null=null;
  let depthScale=0;
  const apply = () => {
    if(!water||!bed||!context)return;
    const ocean=select.value as Mode;
    water.visible=ocean==='surface';bed.visible=ocean==='bed';
    if(fallback)fallback.visible=ocean==='surface';
    status.textContent=ocean==='bed'?'해저 지형 · 세로 2.5배 · 바다를 눌러 근사 수심 보기':'';
    invalidate();
  };
  const ensure = () => {
    if(water){apply();return;}
    if(load)return;
    status.textContent='도쿄만과 태평양 수심 자료를 불러오는 중…';
    load=new GLTFLoader().loadAsync(base+'assets/chiba-marine.glb').then(({scene:ocean})=>{
      const byLayer=(role:string)=>ocean.children.find(o=>o instanceof Mesh && o.userData.marine_layer===role);
      const nextWater=byLayer('water'),nextBed=byLayer('bed'),nextContext=byLayer('context');
      if(!(nextWater instanceof Mesh)||!(nextBed instanceof Mesh)||!(nextContext instanceof Mesh))
        throw new Error('Incomplete marine assets');
      depthScale=Number(nextBed.userData.vertical_exaggeration);
      if(!(depthScale>0))throw new Error('Invalid ETOPO display scale');
      water=nextWater;bed=nextBed;context=nextContext;scene.add(ocean);loaded?.(ocean);
      select.dataset.loaded='true';apply();
    }).catch(error=>{
      select.value='surface';
      status.textContent='해양 자료를 열지 못했습니다. 해저 지형을 다시 선택해 주세요.';
      console.error('Chiba marine layer failed:',error);
    }).finally(()=>{load=null});
  };
  select.disabled=false;
  select.addEventListener('change',ensure);
  // Load after the already-interactive terrain, never before the base geometry.
  requestAnimationFrame(()=>requestAnimationFrame(ensure));
  return { get bed(){return bed?.visible?bed:null}, readDepth:(y:number)=>depthReadout(y,depthScale) };
}
