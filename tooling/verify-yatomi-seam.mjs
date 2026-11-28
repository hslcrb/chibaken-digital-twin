import assert from 'node:assert/strict';
import {readFileSync,statSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const root=resolve(process.env.THREE_ROOT);
const load=(path)=>import(pathToFileURL(resolve(root,path)));
const {GLTFLoader}=await load('examples/jsm/loaders/GLTFLoader.js');
const {MeshoptDecoder}=await load('examples/jsm/libs/meshopt_decoder.module.js');
const [original,baked]=process.argv.slice(2);
assert(original&&baked);
const read=async(path)=>{
 const buffer=readFileSync(path);
 const node=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(
   buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset+buffer.byteLength),'')).scene;
 const assets={}; let triangles=0;
 node.traverse(mesh=>{
  if(!mesh.isMesh)return;
  const p=mesh.geometry.attributes.position;
  const ix=mesh.geometry.index;
  assert(ix&&p);
  assert(!(mesh.name in assets));
  const canonical=[];
  assets[mesh.name]={positionCount:p.count,indexCount:ix.count};
  triangles+=ix.count/3;
  for(let j=0;j<ix.count;j+=3){
   const a=ix.getX(j),b=ix.getX(j+1),c=ix.getX(j+2);
   assert(a!==b&&a!==c&&b!==c);
   const ax=p.getX(b)-p.getX(a),ay=p.getY(b)-p.getY(a),az=p.getZ(b)-p.getZ(a);
   const bx=p.getX(c)-p.getX(a),by=p.getY(c)-p.getY(a),bz=p.getZ(c)-p.getZ(a);
   assert(Math.hypot(ay*bz-az*by,az*bx-ax*bz,ax*by-ay*bx)>1e-9,mesh.name);
   if(!/^GSI_measured_/.test(mesh.name))
    canonical.push([a,b,c].map(i=>[p.getX(i),p.getY(i),p.getZ(i)].map(x=>x.toFixed(5)).join(',')).sort().join(';'));

  }
  const hash=createHash('sha256');
  hash.update(canonical.length?canonical.sort().join('\n'):Buffer.from(p.array.buffer,p.array.byteOffset,p.array.byteLength));
  assets[mesh.name].hash=hash.digest('hex');

 });
 return {assets,triangles,bytes:statSync(path).size};
};
const [a,b]=await Promise.all([read(original),read(baked)]);
assert.equal(a.triangles,b.triangles);
assert.deepEqual(Object.keys(a.assets),Object.keys(b.assets));
for(const name in a.assets){
 const store=a.assets[name],newStore=b.assets[name];
 assert.equal(store.indexCount,newStore.indexCount);
 if(!/^GSI_measured_/.test(name))assert.equal(store.hash,newStore.hash,name);
 else assert.notEqual(store.hash,newStore.hash,name);

}
console.log(JSON.stringify({beforeBytes:a.bytes,afterBytes:b.bytes,primitives:Object.keys(b.assets).length,triangles:b.triangles,
 nonGroundMeshesUnchanged:Object.keys(b.assets).filter(name=>!/^GSI_measured_/.test(name)).length,degenerateTriangles:0},null,2));
