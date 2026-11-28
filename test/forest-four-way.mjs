import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {Matrix4, Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const json=path=>JSON.parse(gunzipSync(readFileSync(new URL('../'+path,import.meta.url))));
const placements=json('public/data/osm/sakura-forest-instances.json.gz');
const woodlands=json('public/data/osm/sakura-forest-woodland.geojson.gz');
assert.equal(woodlands.license,'ODbL-1.0');
assert.equal(woodlands.features.length,469);
assert.equal(placements.trees.length,8805);
assert.equal(placements.counts.blocked_roots,521);
assert.ok(placements.groundCoverageM2<placements.coverageM2);
const ids=new Set(woodlands.features.map(f=>f.id));
const groundFile=process.env.SAKURA_CITY_TERRAIN ?? new URL('../blender/osm/sakura-city.json.gz',import.meta.url);
const groundRaw=gunzipSync(readFileSync(groundFile));
assert.equal(createHash('sha256').update(groundRaw).digest('hex'),placements.provenance.cityInputSha256);
const source=JSON.parse(groundRaw);
const drape=(x,y)=>{
  const u=(x+source.half)/source.step,v=(y+source.half)/source.step;
  const i=Math.min(source.terrain.length-2,Math.floor(u)), j=Math.min(source.terrain.length-2,Math.floor(v));
  const a=u-i,b=v-j,s=source.terrain[j][i],t=source.terrain[j][i+1],p=source.terrain[j+1][i],q=source.terrain[j+1][i+1];
  return a>=b?s+(t-s)*a+(q-t)*b:s+(q-p)*a+(p-s)*b;
};
const cells=new Set();
for(const [x,y,z,kind,size,bearing,id] of placements.trees){
  assert.ok(Math.abs(z-drape(x,y))<.000501,'tree root drapes exact displayed terrain');
  assert.ok(ids.has(id));
  assert.ok(kind>=0&&kind<3&&size>=.56&&size<=1.35&&bearing>=0&&bearing<6.284);
  assert.ok(Math.max(Math.abs(x),Math.abs(y))<=source.half-450);
  const cell=`${Math.floor(x/placements.spacingM)}:${Math.floor(y/placements.spacingM)}`;
  assert.ok(!cells.has(cell),'one representative per forest sampling cell');cells.add(cell);
}
let count=0;
for(const [, , triangles] of placements.understory)for(const vertices of triangles){
  assert.equal(vertices.length,3);
  for(const [x,y,z] of vertices)assert.ok(Math.abs(z-drape(x,y))<.000501,'understory agrees with all measured source planes');
  count++;
}
assert.equal(count,50911);

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const read = async path=>{
  const b=readFileSync(path);return (await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'')).scene;
};
const positions = [];
const grove = await read(new URL('../public/assets/osm/sakura-forest.glb',import.meta.url));
assert.equal(grove.children.length,60);
grove.updateMatrixWorld(true);
let draw=0,inst=0,tri=0;
const geo = new Set(), pos = new Vector3(), transform=new Matrix4();
grove.traverse(o=>{
  if(!o.isMesh)return;
  draw++;geo.add(o.geometry);
  tri+=(o.geometry.index?.count ?? o.geometry.attributes.position.count)/3*(o.count??1);
  if(o.isInstancedMesh){
    inst+=o.count;
    for(let i=0;i<o.count;++i){
      o.getMatrixAt(i,transform); pos.setFromMatrixPosition(transform).applyMatrix4(o.matrixWorld);
      positions.push([pos.x,-pos.z,pos.y]);
    }
  } else {
    pos.setFromMatrixPosition(o.matrixWorld);
    positions.push([pos.x,-pos.z,pos.y]);
  }
});
assert.deepEqual([draw,inst,geo.size,tri,positions.length],[176,8797,3,1655340,8805]);
const byXY = new Map(placements.trees.map(([x,y,z])=>[`${x.toFixed(2)}:${y.toFixed(2)}`,z]));
for(const [x,y,z] of positions){
  const reference=byXY.get(`${x.toFixed(2)}:${y.toFixed(2)}`);
  assert.ok(reference!==undefined);
  assert.ok(Math.abs(z+.025-reference)<.001,'GLB instance preserves X/-Z terrain-aligned transform');
}
const cover=await read(new URL('../public/assets/osm/sakura-forest-ground.glb',import.meta.url));
let coverCount=0,coverTris=0;cover.traverse(o=>{if(o.isMesh){coverCount++;coverTris+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;}});
assert.deepEqual([coverCount,coverTris],[63,50911]);

console.log('Sakura: forest source + GSI plane + drawable prototype and transforms + floor GLB all agree.');
