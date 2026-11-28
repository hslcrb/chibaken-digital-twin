export const DETAIL_ZOOM=16;
export const MAX_ATLAS_ZOOM=650;
export const MAX_LANDMARK_ZOOM=3200;
export const GEO_R=6371008.8;
const radians=(angle:number)=>angle*Math.PI/180;
export function atlasPosition(lon:number,lat:number):[number,number] {
 return [(lon-140.3)*(GEO_R/1000)*radians(1)*Math.cos(radians(35.5)),
         (35.5-lat)*(GEO_R/1000)*radians(1)];
}
// Asset metadata uses one local reference latitude; the atlas uses 35.5° for all x.
export function localScales(latitude:number, localR=GEO_R):[number,number,number] {
 const horizontal=GEO_R/localR/1000;
 return [horizontal*Math.cos(radians(35.5))/Math.cos(radians(latitude)), .001, horizontal];
}
export const closeGroundY=(wideY:number)=>(wideY-.025)/9;

interface Place { id:string; longitude:number; latitude:number; radius:number; explicit?:boolean; minZoom?:number }
export function nearDetail<T extends Place>(places:readonly T[],x:number,z:number,zoom:number,preferred?:string):T|undefined {
 let closest:T|undefined, closestDistance=Infinity;
 for(const place of places){
  if(zoom<(place.minZoom??DETAIL_ZOOM)||place.explicit&&place.id!==preferred)continue;
  const [px,pz]=atlasPosition(place.longitude,place.latitude);
  const distance=Math.hypot(px-x,pz-z);
  if(distance>place.radius)continue;
  if(place.id===preferred)return place;
  if(distance<closestDistance){closest=place;closestDistance=distance;}
 }
 return closest;
}
const coastIds=new Set(['inubosaki','sunosaki','futtsu','porttower','katakai','byobugaura','niemonjima','tateyama']);
const allIds=new Set([...coastIds,'chiba-city','city-hall','city-hall-northeast','tako-town','otaki-town','sakura-liefde','sakura-furusato-square','sakura-castle-park','sakura-samurai-street','sakura-hotta-residence','sakura-osm-center','sakura-osm-city','yachiyo-osm-city','narita-osm-city','funabashi-campus']);
export function legacyView(path:string,query:string):string|undefined {
 const params=new URLSearchParams(query);
 if(path.endsWith('/city.html'))return 'chiba-city';
 if(path.endsWith('/coast.html')){
  const site=params.get('site')??'';
  return coastIds.has(site)?site:'inubosaki';
 }
 const id=params.get('view')??'';
 return allIds.has(id)?id:undefined;
}

export interface PatchFeather {
 lowX:number; lowZ:number; highX:number; highZ:number; round:number; inset:number;
 dither?:boolean;
}
export function patchEdge(x:number,z:number,p:PatchFeather) {
 const dx=Math.abs(x-(p.lowX+p.highX)*.5)-(p.highX-p.lowX)*.5+p.round;
 const dz=Math.abs(z-(p.lowZ+p.highZ)*.5)-(p.highZ-p.lowZ)*.5+p.round;
 return p.round-Math.hypot(Math.max(dx,0),Math.max(dz,0))-Math.min(Math.max(dx,dz),0);
}
export function patchBlend(x:number,z:number,p:PatchFeather) {
 const t=Math.max(0,Math.min(1,patchEdge(x,z,p)/p.inset));
 return t*t*(3-2*t);
}

export const cityHallOffset = [-4,26,591] as const; // CityGLB metres, Y-up and south-positive Z.
