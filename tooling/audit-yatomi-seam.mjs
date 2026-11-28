import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';

const root = resolve(process.env.THREE_ROOT);
const {GLTFLoader} = await import(pathToFileURL(resolve(root,'examples/jsm/loaders/GLTFLoader.js')));
const {Vector3} = await import(pathToFileURL(resolve(root,'build/three.module.js')));
const [regional, detail, output] = process.argv.slice(2);
assert(regional && detail && output, 'usage: regional.glb yatomi.json.gz seam-audit.json');
const glb = readFileSync(regional);
const scene = (await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset, glb.byteOffset+glb.byteLength),'')).scene;
const mesh = scene.getObjectByName('ChibaTerrain');
assert(mesh?.isMesh);
mesh.updateWorldMatrix(true, false);
const {position} = mesh.geometry.attributes;
const verts = Array.from({length:position.count}, (_,i)=>new Vector3().fromBufferAttribute(position,i).applyMatrix4(mesh.matrixWorld));
const ix=mesh.geometry.index.array;
const originalBytes=gunzipSync(readFileSync(detail));
const d=JSON.parse(originalBytes);
assert(d.step===10 && ((d.half===900 && d.center[0]===140.2268 && d.center[1]===35.65555) || (d.half===800 && d.center[0]===140.1128 && d.center[1]===35.7305)), 'not a registered GSI local detail');
const D = Math.PI/180, earth = 6371008.8, ref = Math.cos(35.5*D);
const x0=(d.center[0]-140.3)*earth/1000*D*ref;
const z0=(35.5-d.center[1])*earth/1000*D;
const xs=ref/Math.cos(d.center[1]*D)/1000;
const xlim=d.half*xs,zlim=d.half/1000;
const cell=.05;
const cx=x=>Math.floor((x-x0+xlim)/cell), cz=z=>Math.floor((z-z0+zlim)/cell);
const spatial=new Map();
for(let p=0;p<ix.length;p+=3){
 const tri=[verts[ix[p]],verts[ix[p+1]],verts[ix[p+2]]];
 const x=tri.map(v=>v.x), z=tri.map(v=>v.z);
 const minX=Math.min(...x), maxX=Math.max(...x), minZ=Math.min(...z), maxZ=Math.max(...z);
 if(maxX<x0-xlim || minX>x0+xlim || maxZ<z0-zlim || minZ>z0+zlim)continue;
 for(let i=cx(minX);i<=cx(maxX);i++)for(let j=cz(minZ);j<=cz(maxZ);j++){
  const k=i+':'+j;
  if(!spatial.has(k))spatial.set(k,[]);
  spatial.get(k).push(tri);
 }
}
const survey=(e,n)=>{
 const x=x0+e*xs,z=z0-n/1000;
 for(const [a,b,c] of spatial.get(cx(x)+':'+cz(z))??[]){
  const dx=x-a.x,dz=z-a.z,bx=b.x-a.x,bz=b.z-a.z,cx=c.x-a.x,cz=c.z-a.z;
  const det=bx*cz-bz*cx, u=(dx*cz-dz*cx)/det,v=(bx*dz-bz*dx)/det;
  if(u>=-1e-7&&v>=-1e-7&&u+v<=1+1e-7)
   return ((a.y+(b.y-a.y)*u+(c.y-a.y)*v)-.025)/9*1000;
 }
 throw new Error('No regional triangle at '+[e,n]);
};
const round=67.5, inset=75;
const edge=(x,z)=>{
 const a=Math.abs(x)-xlim*1000+round,b=Math.abs(z)-zlim*1000+round;
 return round-Math.hypot(Math.max(a,0),Math.max(b,0))-Math.min(Math.max(a,b),0);
};
const smooth=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
const gather=(select)=>{const a=all.filter(select);return {samples:a.length, meanAbs:+(a.reduce((s,v)=>s+v.abs,0)/a.length).toFixed(4),p95Abs:+a.map(v=>v.abs).sort((a,b)=>a-b)[Math.floor(.95*a.length)].toFixed(4),maxAbs:+Math.max(...a.map(v=>v.abs)).toFixed(4)}};
const all=[];
const samples=d.terrain.map((row,j)=>row.map((observed,i)=>{
 const x=i*d.step-d.half,n=j*d.step-d.half;
 const base=survey(x,n);
 const distance=edge(x*xs*1000,n);
 all.push({x,n,observed,base,delta:observed-base,abs:Math.abs(observed-base),distance,alpha:smooth(distance/inset)});
 return +base.toFixed(6);
}));
const shapeA=all.filter(v=>Math.abs(v.x)<=d.half-85&&Math.abs(v.n)<=d.half-85);
const digest=createHash('sha256').update(glb).digest('hex');
const geometrySha256 = createHash('sha256').update(Buffer.from(position.array.buffer,position.array.byteOffset,position.array.byteLength)).update(Buffer.from(ix.buffer,ix.byteOffset,ix.byteLength)).digest('hex');
const report={studyInputSha256:createHash('sha256').update(originalBytes).digest('hex'),normalizedRegionalGlbSha256:digest,geometrySha256,points:all.length,metrics:{
  perimeter:gather(p=>Math.abs(p.x)===d.half||Math.abs(p.n)===d.half),
  visibleFeather:gather(p=>p.distance>0&&p.distance<inset),
  strongestMix:gather(p=>p.alpha>=.25&&p.alpha<=.75),
  coreWithGeometry:gather(p=>Math.abs(p.x)<=d.half-85&&Math.abs(p.n)<=d.half-85),
  worstVisibleFeather:all.filter(p=>p.distance>0&&p.distance<inset).sort((a,b)=>b.abs-a.abs)[0],
  coreNearestRoundedEdgeM:Math.min(...shapeA.map(v=>v.distance))
 },samples};
if(process.argv[5]){
 const input=JSON.parse(readFileSync(process.argv[5]));
 assert.deepEqual(input.terrain,d.terrain,'do not replace authoritative samples');
 const after=input.displayTerrain;
 let max=0, mean=0, n=0, none=0;
 for(let j=0;j<after.length-1;j++)for(let i=0;i<after[j].length-1;i++){
  const lo=i*d.step-d.half, bn=j*d.step-d.half;
  if(edge((lo+5)*xs*1000,bn+5)<20 || edge((lo+5)*xs*1000,bn+5)>51)continue;
  const h00=after[j][i],h01=after[j+1][i],h10=after[j][i+1],h11=after[j+1][i+1];
  for(const u of [.25,.5,.75])for(const v of [.25,.5,.75]){
   const x=(lo+u*d.step),z=(bn+v*d.step),alpha=smooth(edge(x*xs*1000,z)/inset);
   if(alpha<.25 || alpha>.75)continue;
   const h=u>v?h00+(h10-h00)*u+(h11-h10)*v:h00+(h11-h01)*u+(h01-h00)*v;
   const dlt=Math.abs(h-survey(x,z));
   max=Math.max(dlt,max);mean+=dlt;n++;
   if(dlt>.2)none++;
  }
 }
 report.metrics.strongestMixBetweenVertices={max:+max.toFixed(4),mean:+(mean/n).toFixed(4),sampleCount:n,samplesWithMoreThan20cm:none};
 for(let j=0;j<after.length;j++)for(let i=0;i<after[j].length;i++){
  const x=i*d.step-d.half,z=j*d.step-d.half;
  if(edge(x*xs*1000,z)>=75)assert.equal(after[j][i],d.terrain[j][i]);
 }
}
writeFileSync(output,JSON.stringify(report)+'\n');
console.log(JSON.stringify(report.metrics,null,2));
