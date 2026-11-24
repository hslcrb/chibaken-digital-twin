import {Box3, Mesh, Plane, Texture, Vector2, Vector3} from 'three';
import type {Group,Material,Object3D,Scene} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import sites from '../tooling/coast_sites.json';
import {findMeasuredTerrain,repairStrataNormals} from './coast-geometry';
import {atlasPosition,localScales} from './unified-geometry';

export interface DetailPlace {
 id:string; name:string; longitude:number; latitude:number; radius:number; span:number;
 asset:string; caption:string; kind:'coast'|'city'|'town'; localR?:number;
 target?:readonly [number,number,number];
}
export const detailPlaces:readonly DetailPlace[]=[
 {id:'chiba-city',name:'치바 도심·항만',longitude:140.10625,latitude:35.6125,radius:3.7,span:2.85,
  localR:6378137,asset:'assets/city/chiba-centre.glb',kind:'city',target:[560,20,410],
  caption:'치바시 PLATEAU 2024 외부 건물 4,903개 · LoD1 4,511 / LoD2 392 · 제공된 세 타일만'},
 {id:'tako-town',name:'다코마치 · 多古町',longitude:140.4678,latitude:35.7356,radius:1.22,span:1.48,
  asset:'assets/towns/tako-town.glb',kind:'town',target:[0,15,0],
  caption:'국토지리원 건물 윤곽 2,159개와 도로·하천 · 높이와 지붕은 근사'},
 {id:'otaki-town',name:'오타키마치 · 大多喜町',longitude:140.24555556,latitude:35.285,radius:1.22,span:1.48,
  asset:'assets/towns/otaki-town.glb',kind:'town',target:[0,26,0],
  caption:'국토지리원 건물 윤곽 1,047개와 도로·하천 · 높이와 지붕은 근사'},
 ...sites.map((v):DetailPlace=>({...v,radius:.96,
  span:v.id==='tateyama'?1.25:v.id==='porttower'?1.06:1.38,kind:'coast',asset:'assets/coast/'+v.id+'.glb',
  caption:(v.heightM===null?'국토지리원 실측 표고 · 지도 기반 외곽 · 수면과 재질은 근사':'국토지리원 실측 표고 · 랜드마크 제원 참고 · 외관 일부 근사')
 })),
];
function dispose(group:Object3D){
 const mats=new Set<Material>(),tex=new Set<Texture>();
 group.traverse(o=>{if(o instanceof Mesh){o.geometry.dispose();for(const m of [o.material].flat())mats.add(m);}});
 for(const m of mats){for(const v of Object.values(m))if(v instanceof Texture)tex.add(v);m.dispose();}
 for(const t of tex)t.dispose();
}
function makeCutout(bounds:Box3, inset:number):Plane[]{
 return [
  new Plane(new Vector3(-1,0,0),bounds.min.x+inset),
  new Plane(new Vector3(1,0,0),-bounds.max.x+inset),
  new Plane(new Vector3(0,0,-1),bounds.min.z+inset),
  new Plane(new Vector3(0,0,1),-bounds.max.z+inset),
 ];
}
// Keep coarse ground under the outer transition, so an edge is a change in
// survey resolution rather than a rectangular void. Fade only land here; buildings
// and mapped waterways are kept opaque. Coast layers still use exact patch limits.
function featherGround(group:Group,bounds:Box3,inset:number){
 const terrain=group.children.find(o=>o instanceof Mesh && /^GSI[ _]/.test(o.name));
 if(!(terrain instanceof Mesh))return;
 for(const mat of [terrain.material].flat()){
  mat.transparent=true;
  mat.customProgramCacheKey=()=>'regional-ground-transition-v1';
  mat.onBeforeCompile=(shader:{uniforms:Record<string,{value:unknown}>;vertexShader:string;fragmentShader:string})=>{
    shader.uniforms.patchLow={value:new Vector2(bounds.min.x,bounds.min.z)};
    shader.uniforms.patchHigh={value:new Vector2(bounds.max.x,bounds.max.z)};
    shader.uniforms.patchFade={value:inset};
    shader.vertexShader=shader.vertexShader
      .replace('#include <common>','#include <common>\nvarying vec2 vAtlasPatch;')
      .replace('#include <begin_vertex>','#include <begin_vertex>\nvAtlasPatch = (modelMatrix * vec4(transformed, 1.0)).xz;');
    shader.fragmentShader=shader.fragmentShader
      .replace('#include <common>','#include <common>\nvarying vec2 vAtlasPatch;\nuniform vec2 patchLow;\nuniform vec2 patchHigh;\nuniform float patchFade;')
      .replace('#include <alphatest_fragment>','vec2 patchEdge = min(vAtlasPatch - patchLow, patchHigh - vAtlasPatch);\ndiffuseColor.a *= smoothstep(0.0, patchFade, min(patchEdge.x, patchEdge.y));\n#include <alphatest_fragment>');
  };
 }
}
function extent(place:DetailPlace,group:Group):Box3{
 if(place.kind==='coast'){
  const terrain=findMeasuredTerrain(group);
  if(!terrain)throw new Error('Missing measured coastline');
  if(place.id==='byobugaura')repairStrataNormals(terrain);
 }
 if(place.kind==='town'&&!group.children.some(o=>Number(o.userData.footprint_count)>100))throw new Error('Missing mapped town geometry');
 if(place.kind==='city'){
  if(!group.children.some(o=>o.name.startsWith('PLATEAU_LoD2')))throw new Error('Missing CityGML LoD2');
  // The regional Tokyo Bay surface stays continuous beyond the CityGML area.
  const localSea=group.children.find(o=>o.name.startsWith('Harbor_water'));
  if(localSea){localSea.removeFromParent();dispose(localSea);}
 }
 const [x,z]=atlasPosition(place.longitude,place.latitude);
 group.scale.set(...localScales(place.latitude,place.localR));
 group.position.set(x,0,z);
 group.updateMatrixWorld(true);
 const bounds=new Box3().setFromObject(group);
 if(bounds.isEmpty() || bounds.max.x-bounds.min.x>12 || bounds.max.z-bounds.min.z>12)throw new Error('Detail outside regional bounds');
 return bounds;
}
export function initAtlasDetails({scene,base,changed}:{scene:Scene;base:string;changed:(active:DetailPlace|undefined,planes:Plane[]|null,state:string)=>void}){
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 let desired:DetailPlace|undefined, active:DetailPlace|undefined, request:AbortController|undefined;
 const cache=new Map<string,{group:Group; planes:Plane[]}>();
 function show(place:DetailPlace|undefined,state:string){
  active=place;
  for(const [id,asset] of cache)asset.group.visible=id===place?.id;
  changed(place,place?cache.get(place.id)?.planes??null:null,state);
 }
 async function set(place?:DetailPlace,retry=false){
  if(desired?.id===place?.id&&!retry)return;
  desired=place;request?.abort();request=undefined;
  if(!place){show(undefined,'');return;}
  if(cache.has(place.id)){show(place,place.caption);return;}
  const current=new AbortController();request=current;
  show(undefined,place.name+' 상세 지형을 불러오는 중…');
  // Do not allow a slow optional patch to hold the atlas hostage.
  const timer=setTimeout(()=>current.abort(),18000);
  let group:Group|undefined;
  try{
   const response=await fetch(base+place.asset,{signal:current.signal});
   if(response.status!==200)throw new Error('Detail response '+response.status);
   const bytes=await response.arrayBuffer();
   if(bytes.byteLength>8_000_000 || bytes.byteLength<20)throw new Error('Invalid detail size');
   const view=new DataView(bytes);
   if(view.getUint32(0,true)!==0x46546C67 || view.getUint32(8,true)!==bytes.byteLength)throw new Error('Detail is not a complete GLB');
   if(request!==current)return;
   group=(await loader.parseAsync(bytes,'')).scene;
   if(request!==current || current.signal.aborted){dispose(group);if(request!==current)return;group=undefined;throw new Error('Detail timed out');}
   const bounds=extent(place,group);
   const inset=place.kind==='city'?.28:place.kind==='town'?.13:0;
   if(inset)featherGround(group,bounds,inset);
   cache.set(place.id,{group,planes:makeCutout(bounds,inset)});scene.add(group);
   if(cache.size>3){
    const first=cache.keys().next().value!;
    const old=cache.get(first)!;old.group.removeFromParent();dispose(old.group);cache.delete(first);
   }
   show(place,place.caption);
  }catch(error){
   if(group && !cache.has(place.id))dispose(group);
   if(request!==current)return;
   show(undefined,place.name+' 상세를 열지 못했어요. 같은 장소를 다시 선택해 주세요.');
   console.warn('Optional Chiba atlas detail failed',error);
  } finally {
   clearTimeout(timer);
   if(request===current)request=undefined;
  }
 }
 return {set,get active(){return active;}};
}
