import {Box3, InstancedMesh, Mesh, Plane, Texture, Vector3} from 'three';
import type {BufferGeometry,Group,Material,Object3D,Scene} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import sites from '../tooling/coast_sites.json';
import {findMeasuredTerrain,repairStrataNormals} from './coast-geometry';
import {atlasPosition,localScales,osmCityId,osmMunicipalViews} from './unified-geometry';
import type {PatchFeather} from './unified-geometry';
import {groundTransition} from './ground-transition';
import {attachPortGlazing,isPortEnvironment} from './port-glazing';
import {loadOsmForest} from './osm-forest-layer';

export interface DetailPlace {
 id:string; name:string; longitude:number; latitude:number; radius:number; span:number;
 asset:string; caption:string; kind:'coast'|'city'|'town'|'landmark'|'square'|'castle'|'campus'|'samurai'|'hotta'|'osm'; localR?:number; explicit?:boolean; minZoom?:number;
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
 ...osmMunicipalViews.map(({slug,label,longitude,latitude,radius,span,minZoom,height,count}):DetailPlace=>({
  id:osmCityId(slug),name:label+' 전역 · OSM 건물',longitude,latitude,radius,span,minZoom,
  explicit:true,asset:'assets/osm/'+slug+'-city.glb',kind:'osm',target:[0,height,0],
  caption:'© OpenStreetMap contributors (ODbL) · '+label+' 스냅샷 건물 '+count.toLocaleString('ko-KR')+'개 · 높이와 지붕은 근사',
 })),
 {id:'yachiyo-shinkawa',name:'야치요시 · 신카와·무라카미와 가야다',longitude:140.1128,latitude:35.7305,radius:.8,span:1.6,
  explicit:true,asset:'assets/osm/yachiyo-shinkawa.glb',kind:'osm',target:[0,13,0],
  caption:'국토지리원 표고 10m 격자 · © OpenStreetMap contributors (ODbL) · 강의 실제 폭과 수심, 교량은 나타내지 않습니다.'},
 {id:'sakura-yatomi',name:'사쿠라시 남부 · 야토미·가시마강 상류',longitude:140.2268,latitude:35.65555,radius:.90,span:1.8,
  explicit:true,asset:'assets/osm/sakura-yatomi.glb',kind:'osm',target:[0,16,0],
  caption:'GSI 표고 10m 간격 · © OpenStreetMap contributors (ODbL) · 도로와 하천 중심선의 표시 폭은 근사'},
 {id:'sakura-osm-center',name:'사쿠라시 · 도심 OSM 건물',longitude:140.2249,latitude:35.7235,radius:.43,span:.68,
  explicit:true,asset:'assets/osm/sakura-center.glb',kind:'osm',target:[0,25,0],
  caption:'© OpenStreetMap contributors (ODbL) · 도심 표본의 지도 건물 윤곽과 GSI 표고 · 미기록 높이와 지붕은 근사'},
 {id:'sakura-furusato-square',name:'사쿠라시 · 후루사토 광장',longitude:140.201669,latitude:35.741339,radius:.23,span:.205,
  asset:'assets/sakura/furusato-square.glb',kind:'square',target:[41,4,53],
  caption:'2025년 시 자료 기준 재정비 전 외관. 리프데·사란카·수변을 둘러볼 수 있으며 현재 공사·개방 상황을 나타내지 않습니다.'},
 {id:'sakura-castle-park',name:'사쿠라시 · 사쿠라성터 공원',longitude:140.21725,latitude:35.7233,radius:.46,span:.50,
  asset:'assets/sakura/castle-park.glb',kind:'castle',target:[28,19,-4],
  caption:'현존하는 해자·토루와 국립역사민속박물관 외관. 5m 측정 표고를 사용하며 사라진 천수각은 재현하지 않았습니다.'},
 {id:'sakura-samurai-street',name:'사쿠라시 · 무가 저택 거리',longitude:140.22425,latitude:35.71718,radius:.175,span:.104,
  asset:'assets/sakura/samurai-street.glb',kind:'samurai',target:[42,29.5,61],
  caption:'옛 다케이·다지마·가와라 저택의 공개 외관. 다지마 지붕 보수 전 모습을 참고했으며 높이·문 위치는 근사입니다.'},
 {id:'sakura-hotta-residence',name:'사쿠라시 · 옛 호타 저택과 정원',longitude:140.23588,latitude:35.71405,radius:.19,span:.122,
  asset:'assets/sakura/hotta-residence.glb',kind:'hotta',target:[2,34,14],
  caption:'현관·접객·거실·서재·욕실 다섯 동의 외관과 사쿠라 정원. 건물 구분·높이·식생은 시 자료와 지도에서 근사했습니다.'},
 {id:'sakura-liefde',name:'사쿠라 후루사토 광장 · 리프데',longitude:140.201669,latitude:35.741339,radius:.15,span:.067,
  asset:'assets/sakura/liefde.glb',kind:'landmark',target:[0,12,0],
  caption:'사쿠라시 제원: 본체 15.6m · 날개 지름 27.5m. 공개 사진 기반 외관 연구이며 세부 치수와 방향은 근사.'},
 {id:'funabashi-campus',name:'후나바시 · 치바니혼대학제일 학교 외관',longitude:140.05912,latitude:35.71895,radius:.28,span:.26,
  asset:'assets/campus/funabashi-campus.glb',kind:'campus',target:[0,27,0],
  caption:'국토지리원 표고·건물 윤곽을 가공한 외관 연구. 초등학교와 중·고교 동을 구분했으며 층고·창호는 근사.'},
 ...sites.map((v):DetailPlace=>({...v,radius:.96,
  span:v.id==='tateyama'?1.25:v.id==='porttower'?.34:1.38,
  target:v.id==='porttower'?[0,64,0]:undefined,kind:'coast',asset:'assets/coast/'+v.id+'.glb',
  caption:(v.id==='porttower'?'운영사 반사유리 모듈 1,375×875mm · 각 유리 배치는 근사':v.heightM===null?'국토지리원 실측 표고 · 지도 기반 외곽 · 수면과 재질은 근사':'국토지리원 실측 표고 · 랜드마크 제원 참고 · 외관 일부 근사')
 })),
];
function dispose(group:Object3D){
 const mats=new Set<Material>(),tex=new Set<Texture>(),geometries=new Set<BufferGeometry>();
 group.traverse(o=>{
  if(o instanceof InstancedMesh)o.dispose();
  if(o instanceof Mesh){
   geometries.add(o.geometry);
   for(const m of [o.material].flat())mats.add(m);
  }
 });
 for(const geometry of geometries)geometry.dispose();
 for(const m of mats){for(const v of Object.values(m))if(v instanceof Texture&&!isPortEnvironment(v))tex.add(v);m.dispose();}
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
function featherGround(group:Group,bounds:Box3,inset:number,dither:boolean):PatchFeather|undefined{
 const terrainRoot=group.children.find(o=>/^GSI[ _]/.test(o.name));
 const terrain=terrainRoot?.getObjectByProperty('isMesh',true);
 if(!(terrain instanceof Mesh))return;
 // Use only land bounds. Buildings or waterways can protrude beyond a local survey.
 const water=dither?group.getObjectByName('GSI_Kashimagawa_water'):undefined;
 const land=new Box3().setFromObject(terrain);
 if(water instanceof Mesh)land.union(new Box3().setFromObject(water));
 if(land.isEmpty()||!bounds.containsBox(land))return;
 const patch={lowX:land.min.x,lowZ:land.min.z,highX:land.max.x,highZ:land.max.z,
  round:inset*.9,inset,dither};
 // Clip shore-facing road tails against the same rounded patch.
 const road=dither?group.children.find(o=>o instanceof Mesh&&/^GSI_.*_road_centerline$/.test(o.name)):undefined;
 for(const mesh of [terrain,water,road])if(mesh instanceof Mesh)
  for(const mat of [mesh.material].flat())groundTransition(mat,dither?'detail-dither':'detail',patch);
 return patch;
}
function extent(place:DetailPlace,group:Group,landmarkBase:(x:number,z:number)=>number):Box3{
 if(place.kind==='coast'){
  const terrain=findMeasuredTerrain(group);
  if(!terrain)throw new Error('Missing measured coastline');
  if(place.id==='byobugaura')repairStrataNormals(terrain);
  if(place.id==='porttower')attachPortGlazing(group);
 }
 if(place.kind==='osm'&&(!group.children.some(o=>/^GSI_measured_.+_OSM_terrain/.test(o.name)) ||
    group.children.reduce((n,o)=>n+(typeof o.userData.footprint_count==='number'?o.userData.footprint_count:0),0)<=5))throw new Error('Missing mapped OSM buildings');
 if(place.kind==='town'&&!group.children.some(o=>Number(o.userData.footprint_count)>100))throw new Error('Missing mapped town geometry');
 if(place.kind==='castle'){
  if(!['GSI_castle_ground','Castle_moat_water','Ubagai_surface_water','Rekihaku_masonry_exterior']
      .every(name=>group.getObjectByName(name) instanceof Mesh))throw new Error('Incomplete Sakura Castle Park GLB');
 }
 if(place.kind==='samurai'&&!['GSI_samurai_ground','Takei_hip_roof','Tajima_thatch','Kawahara_thatch','Street_earthen_banks']
   .every(name=>group.getObjectByName(name) instanceof Mesh))throw new Error('Incomplete Sakura Samurai Street GLB');
 if(place.kind==='hotta'&&!['GSI_hotta_ground','Hotta_Reception_tiled_roof','Hotta_Study_copper_eaves','Hotta_Living_upper_tiled_roof',
   'Hotta_Entrance_tiled_roof','Hotta_Bath_tiled_roof','Hotta_garden_lantern']
   .every(name=>group.getObjectByName(name) instanceof Mesh))throw new Error('Incomplete Sakura Garden GLB');
 if(place.kind==='square'){
  if(!['GSI_square_ground','GSI_Kashimagawa_water','Saranka_gabled_roof','Liefde_masonry']
      .every(name=>group.getObjectByName(name) instanceof Mesh))throw new Error('Incomplete Furusato Square GLB');
 }
 if(place.kind==='campus'){
  const hasGround=group.children.some(o=>o instanceof Mesh&&Number(o.userData.dem_points)>10_000);
  const buildings=new Set(group.children.map(o=>o.userData.school_id));
  if(!hasGround||!buildings.has('primary')||!buildings.has('middle-high'))throw new Error('Incomplete Funabashi exterior GLB');
 }
 if(place.kind==='city'){
  if(!group.children.some(o=>o.name.startsWith('PLATEAU_LoD2')))throw new Error('Missing CityGML LoD2');
  // The regional Tokyo Bay surface stays continuous beyond the CityGML area.
  const localSea=group.children.find(o=>o.name.startsWith('Harbor_water'));
  if(localSea){localSea.removeFromParent();dispose(localSea);}
 }
 const [x,z]=atlasPosition(place.longitude,place.latitude);
 group.scale.set(...localScales(place.latitude,place.localR));
 const ground=place.kind==='landmark'?landmarkBase(x,z):0;
 if(!Number.isFinite(ground))throw new Error('Missing landmark ground elevation');
 if(place.kind==='landmark'&&!group.children.some(o=>o instanceof Mesh&&o.name==='Liefde_masonry'))throw new Error('Missing landmark geometry');
 group.position.set(x,ground,z);
 group.updateMatrixWorld(true);
 const bounds=new Box3().setFromObject(group);
 const maxSpan=place.kind==='osm'?Math.max(12,place.span*1.13):12;
 if(bounds.isEmpty() || bounds.max.x-bounds.min.x>maxSpan || bounds.max.z-bounds.min.z>maxSpan)throw new Error('Detail outside regional bounds');
 return bounds;
}
export function initAtlasDetails({scene,base,landmarkBase,changed}:{scene:Scene;base:string;landmarkBase:(x:number,z:number)=>number;changed:(active:DetailPlace|undefined,planes:Plane[]|null,state:string,patch?:PatchFeather)=>void}){
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const addForest=loadOsmForest(loader,base,dispose);
 let desired:DetailPlace|undefined, active:DetailPlace|undefined, request:AbortController|undefined;
 const cache=new Map<string,{group:Group; planes:Plane[]|null;patch?:PatchFeather}>();
 let cityHallNear=false;
 const attempted=new WeakSet<Group>();
 const enrichedCaption=' · 치바 시청 남쪽 창호·루버 · 북동 고층부(기본설계 추정)';
 async function cityHall(group:Group){
  if(attempted.has(group))return;attempted.add(group);
  const load=new AbortController(), timeout=setTimeout(()=>load.abort(),7000);
  let model:Group|undefined;
  try{
   const response=await fetch(base+'assets/city/chiba-cityhall.glb',{signal:load.signal});
   if(!response.ok)throw new Error('Hall response '+response.status);
   const bytes=await response.arrayBuffer();
   if(bytes.byteLength>600000 || bytes.byteLength<20)throw new Error('Hall geometry exceeds budget');
   model=(await loader.parseAsync(bytes,'')).scene;
   if(!model.children.some(o=>o.name.includes('Warm_louvre'))||cache.get('chiba-city')?.group!==group){dispose(model);return;}
   group.add(model);group.userData.cityHall=true;
   if(active?.id==='chiba-city')show(active,active.caption+enrichedCaption);
  }catch(e){if(model&&!model.parent)dispose(model);console.warn('Optional City Hall facade could not load',e);}
  finally{clearTimeout(timeout);}
 }
 function show(place:DetailPlace|undefined,state:string){
  active=place;
  for(const [id,asset] of cache)asset.group.visible=id===place?.id;
  changed(place,place?cache.get(place.id)?.planes??null:null,state,place?cache.get(place.id)?.patch:undefined);
 }
 async function set(place?:DetailPlace,retry=false){
  if(desired?.id===place?.id&&!retry)return;
  desired=place;request?.abort();request=undefined;
  if(!place){show(undefined,'');return;}
  function populateForest(group:Group){
   void addForest(place!.id,group,()=>cache.get(place!.id)?.group===group,()=>{
    if(active?.id===place!.id)show(active,active.caption);
   });
  }
  const cached=cache.get(place.id);
  if(cached){show(place,place.caption+(cached.group.userData.cityHall?enrichedCaption:''));populateForest(cached.group);return;}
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
   const bounds=extent(place,group,landmarkBase);
   const inset=place.kind==='city'?.46:place.kind==='town'?.19:place.kind==='osm'?(place.minZoom!==undefined?.45:.075):(place.kind==='campus'||place.kind==='square')?.07:place.kind==='castle'?.105:(place.kind==='samurai'||place.kind==='hotta')?.045:0;
   const patch=inset?featherGround(group,bounds,inset,place.kind==='square'||place.kind==='castle'||place.kind==='samurai'||place.kind==='hotta'||place.kind==='osm'):undefined;
   cache.set(place.id,{group,patch,planes:patch||place.kind==='landmark'?null:makeCutout(bounds,inset)});scene.add(group);
   if(cache.size>3){
    const first=cache.keys().next().value!;
    const old=cache.get(first)!;old.group.removeFromParent();dispose(old.group);cache.delete(first);
   }
   show(place,place.caption);
   populateForest(group);
   if(place.id==='chiba-city'&&cityHallNear)void cityHall(group);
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
 function setCityHallNear(near:boolean){
  cityHallNear=near;
  const group=cache.get('chiba-city')?.group;
  if(near&&group)void cityHall(group);
 }
 return {set,setCityHallNear,get active(){return active;},get solidGroup(){return active?cache.get(active.id)?.group:undefined;}};
}
