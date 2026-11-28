// Compare displayed close-relief regional heights with optional OSM terrain.
// Run from repository root: node tooling/audit_osm_regional_join.mjs
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import assert from 'node:assert/strict';
import {Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {atlasPosition,closeGroundY,localScales,patchBlend,patchEdge} from '../src/unified-geometry.ts';

const glb=readFileSync('public/assets/chiba-prefecture.glb');
const {scene}=await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
const ground=scene.getObjectByName('ChibaTerrain');
assert.ok(ground?.isMesh);
ground.updateWorldMatrix(true,false);
const points=Array.from({length:ground.geometry.attributes.position.count},(_,i)=>
 new Vector3().fromBufferAttribute(ground.geometry.attributes.position,i).applyMatrix4(ground.matrixWorld));
const indices=ground.geometry.index.array, bins=new Map();
for(let i=0;i<indices.length;i+=3){
 const tri=[points[indices[i]],points[indices[i+1]],points[indices[i+2]]];
 const x=tri.map(p=>p.x),z=tri.map(p=>p.z);
 for(let j=Math.floor(Math.min(...x));j<=Math.floor(Math.max(...x));j++)
  for(let k=Math.floor(Math.min(...z));k<=Math.floor(Math.max(...z));k++){
   const id=j+':'+k;
   if(!bins.has(id))bins.set(id,[]);
   bins.get(id).push(tri);
  }
}
function regionalHeight(x,z){
 for(const [a,b,c] of bins.get(Math.floor(x)+':'+Math.floor(z))??[]){
  const rx=x-a.x,rz=z-a.z, bx=b.x-a.x,bz=b.z-a.z,cx=c.x-a.x,cz=c.z-a.z;
  const det=bx*cz-bz*cx;
  if(Math.abs(det)<1e-12)continue;
  const u=(rx*cz-rz*cx)/det, v=(bx*rz-bz*rx)/det;
  if(u>=-1e-9&&v>=-1e-9&&u+v<=1+1e-9)return closeGroundY(a.y+(b.y-a.y)*u+(c.y-a.y)*v)*1000;
 }
 return null;
}
const m=(v)=>v===null?null:+v.toFixed(4);
function summarize(xs,missing){
 xs.sort((a,b)=>a-b);
 return {sampled:xs.length,missing,meanAbsM:xs.length?m(xs.reduce((a,b)=>a+b,0)/xs.length):null,
  p95AbsM:xs.length?m(xs[Math.floor(.95*(xs.length-1))]):null,maxAbsM:m(xs.at(-1)??null)};
}
for(const name of ['sakura-city','yachiyo-city','narita-city','inzai-city','yotsukaido-city','sakura-yatomi']){
 const file=gunzipSync(readFileSync('blender/osm/'+name+'.json.gz')), data=JSON.parse(file);
 const [x,z]=atlasPosition(...data.center),[sx,,sz]=localScales(data.center[1]);
 const inset=name==='sakura-yatomi'?.075:.45;
 const patch={lowX:x-data.half*sx,highX:x+data.half*sx,lowZ:z-data.half*sz,highZ:z+data.half*sz,round:inset*.9,inset};
 const stats={edge:[[],0],visible:[[],0],mix:[[],0]};
 const displayed=data.displayTerrain??data.terrain;
 for(let j=0;j<displayed.length;j++)for(let i=0;i<displayed[j].length;i++){
  const px=x+(i*data.step-data.half)*sx,pz=z-(j*data.step-data.half)*sz;
  const d=patchEdge(px,pz,patch), w=patchBlend(px,pz,patch);
  const groups=[];
  if(i===0||j===0||i===displayed.length-1||j===displayed.length-1)groups.push(stats.edge);
  if(d>0&&d<inset)groups.push(stats.visible);
  if(w>=.25&&w<=.75)groups.push(stats.mix);
  if(!groups.length)continue;
  const h=regionalHeight(px,pz);
  for(const g of groups)if(h===null)g[1]++;else g[0].push(Math.abs(displayed[j][i]-h));
 }
 console.log(JSON.stringify({name,step:data.step,transition:data.displayTerrain!==undefined,...Object.fromEntries(Object.entries(stats).map(([k,g])=>[k,summarize(...g)]))}));
}
