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
// Single source for route validation and city detail placement. A city is
// registered only after its OSM snapshot and Blender export were audited.
export const osmMunicipalViews = [
 {slug:'sakura',label:'사쿠라시',longitude:140.21378,latitude:35.69542,radius:10.5,span:16.8,minZoom:7,height:22,count:7004},
 {slug:'yachiyo',label:'야치요시',longitude:140.1074031,latitude:35.7382071125,radius:7.5,span:10.92,minZoom:10,height:22,count:15449},
 {slug:'narita',label:'나리타시',longitude:140.3608497925,latitude:35.8128186395,radius:14,span:20.72,minZoom:6,height:26,count:19148},
 {slug:'inzai',label:'인자이시',longitude:140.176301887,latitude:35.795325365,radius:10.5,span:16.8,minZoom:7,height:19,count:1415},
 {slug:'yotsukaido',label:'요쓰카이도시',longitude:140.175714877,latitude:35.66639664,radius:6.5,span:9.8,minZoom:11,height:20,count:5903},
] as const;
export const osmCityId = (slug:string)=>slug+'-osm-city';
const coastIds=new Set(['inubosaki','sunosaki','futtsu','porttower','katakai','byobugaura','niemonjima','tateyama']);
const allIds=new Set([...coastIds,'chiba-city','city-hall','city-hall-northeast','tako-town','otaki-town','sakura-liefde','sakura-furusato-square','sakura-castle-park','sakura-samurai-street','sakura-hotta-residence','sakura-osm-center','sakura-yatomi','yachiyo-shinkawa','funabashi-campus',...osmMunicipalViews.map(o=>osmCityId(o.slug))]);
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
