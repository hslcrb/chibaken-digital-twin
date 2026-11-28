import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {Matrix4,Vector3} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

const root=new URL('../',import.meta.url);
const read=path=>readFileSync(new URL(path,root));
const jgz=path=>JSON.parse(gunzipSync(read(path)));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const readGLB=async bytes=>(await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')).scene;

for(const [city,expected,extent,groundTris] of [
  ['inzai',6656,20491676,48322],['yotsukaido',2254,5102047,12508],
]){
  const n=city+'-forest';
  const forest=jgz(`public/data/osm/${n}-instances.json.gz`);
  const wood=jgz(`public/data/osm/${n}-woodland.geojson.gz`);
  const terrainPath=process.env.MUNICIPAL_DEM_DIR;
  const input=gunzipSync(terrainPath
    ? readFileSync(`${terrainPath}/${city}-city.json.gz`)
    : read(`blender/osm/${city}-city.json.gz`));
  assert.equal(forest.provenance.cityInputSha256,createHash('sha256').update(input).digest('hex'));
  assert.equal(forest.coverageM2,extent);assert.equal(forest.counts.trees,expected);
  assert.equal(wood.license,'ODbL-1.0');
  assert.deepEqual(forest.provenance,wood.provenance);
  const pbfDir=process.env.ADJACENT_PBF_DIR; if(pbfDir) assert.equal(forest.provenance.extractSha256,createHash('sha256').update(readFileSync(pbfDir+'/'+city+'.osm.pbf')).digest('hex'));
  const ids=new Set(wood.features.map(f=>f.id)), cells=new Set(), targets=new Map();
  const d=JSON.parse(input);
  function z(x,y){
    const u=(x+d.half)/d.step,v=(y+d.half)/d.step, row=d.terrain;
    const i=Math.min(row.length-2,Math.floor(u)),j=Math.min(row.length-2,Math.floor(v));
    const a=u-i,b=v-j,s=row[j][i],t=row[j][i+1],p=row[j+1][i],q=row[j+1][i+1];
    return a>=b?s+(t-s)*a+(q-t)*b:s+(q-p)*a+(p-s)*b;
  }
  for(const [x,y,h,k,s,r,id] of forest.trees){
    assert.ok(Math.abs(h-z(x,y))<.000501);assert.ok(ids.has(id));
    assert.ok(Math.max(Math.abs(x),Math.abs(y))<=d.half-450);
    const cell=`${Math.floor(x/forest.spacingM)}:${Math.floor(y/forest.spacingM)}`;
    assert.ok(!cells.has(cell));cells.add(cell);
    targets.set(`${x.toFixed(2)}:${y.toFixed(2)}`,h);
  }
  const treeBytes=read(`public/assets/osm/${n}.glb`);
  const treeScene=await readGLB(treeBytes);treeScene.updateMatrixWorld(true);
  assert.equal(treeScene.children.length,forest.counts.cull_tiles);
  const p=new Vector3(), matrix=new Matrix4(), geo=new Set();
  let rendered=0, instances=0, tris=0;
  const position=()=>{
    const key=`${p.x.toFixed(2)}:${(-p.z).toFixed(2)}`;
    let target=targets.get(key);
    assert.ok(target!==undefined && Math.abs(target-(p.y+.025))<.001,'Blender transform must follow base terrain');
    targets.delete(key);
  };
  treeScene.traverse(o=>{
    if(!o.isMesh)return;
    rendered++;geo.add(o.geometry);
    tris+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3*(o.count??1);
    if(o.isInstancedMesh){
      instances+=o.count;
      for(let i=0;i<o.count;i++){
        o.getMatrixAt(i,matrix);p.setFromMatrixPosition(matrix).applyMatrix4(o.matrixWorld);position();
      }
    }else{p.setFromMatrixPosition(o.matrixWorld);position();}
  });
  assert.equal(targets.size,0);assert.equal(geo.size,3);assert.ok(instances>expected*.96);
  assert.ok(rendered<expected*.075);
  let plateTris=0;
  for(const [, , triangles] of forest.understory)for(const tri of triangles){
    for(const [x,y,h] of tri)assert.ok(Math.abs(h-z(x,y))<.000501);
    plateTris++;
  }
  assert.equal(plateTris,groundTris);
  const floorBytes=read(`public/assets/osm/${n}-ground.glb`);
  const floorScene=await readGLB(floorBytes);
  let floorTris=0;floorScene.traverse(o=>{if(o.isMesh)floorTris+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;});
  assert.equal(floorTris,groundTris);
  console.log(JSON.stringify({city,trees:expected,instances,rendered,tris,groundTris,floorBytes:floorBytes.byteLength,treeBytes:treeBytes.byteLength}));
}
