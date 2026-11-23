import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { test } from 'node:test';
const from=(path)=>new URL('../'+path, import.meta.url);
const read=(path)=>JSON.parse(readFileSync(from(path),'utf8'));
const b=readFileSync(from('public/assets/chiba-prefecture.glb'));
const gltf=JSON.parse(b.subarray(20,20+b.readUInt32LE(12)).toString());
const atlas=read('public/data/atlas.json');
const prepared=read('blender/chiba-input.json');
test('Blender export is a valid-size GLB 2.0 with all dataset-derived surfaces',()=>{
  assert.equal(b.subarray(0,4).toString(),'glTF');
  assert.equal(b.readUInt32LE(4),2);
  assert.equal(b.readUInt32LE(8),b.length);
  assert.ok(b.length<5_000_000);
  assert.ok(gltf.nodes.some(n=>n.name==='ChibaTerrain'));
  assert.ok(gltf.nodes.some(n=>n.name==='Ocean'));
  assert.ok(statSync(from('blender/chiba-prefecture.blend')).size>800_000);
});
test('all 54 current municipal names and boundary meshes are matched by JIS code',()=>{
  assert.equal(atlas.municipalities.length,54);
  const cities=new Map(gltf.nodes.filter(x=>x.extras?.city_code).map(n=>[n.extras.city_code,n]));
  assert.equal(cities.size,54);
  for(const item of atlas.municipalities) {
    assert.equal(cities.get(item.code)?.extras.city_name,item.name);
    assert.ok(item.position.every(Number.isFinite));
    assert.ok(item.longitude>=139.7 && item.longitude<=140.9);
    assert.ok(item.latitude>=34.89 && item.latitude<=36.11);
  }
  for (const name of ['千葉市','銚子市','成田市','館山市','南房総市','鋸南町','長生村'])
    assert.ok(atlas.municipalities.some(city=>city.name===name),name);
});
test('elevation includes measured land and excludes unmeasured ocean',()=>{
  const {stats,land_m}=prepared;
  assert.equal(stats.landSamples,stats.measuredSamples+stats.filledSamples+stats.omittedSamples);
  assert.equal(stats.omittedSamples,0);
  assert.ok(stats.measuredSamples/stats.landSamples>.99);
  assert.ok(stats.sampleMaxM>350 && stats.sampleMaxM<420);
  assert.equal(land_m.flat().filter(n=>n!==null).length,stats.measuredSamples+stats.filledSamples);
  assert.equal(land_m.length,310);
  assert.ok(land_m.every(r=>r.length===260));
  assert.deepEqual(stats,atlas.stats);
});

test('optional MLIT passenger rail is separate from the base GLB and has two verified meshes',()=>{
  const rail=readFileSync(from('public/assets/chiba-rail.glb'));
  assert.equal(rail.subarray(0,4).toString(),'glTF');
  assert.equal(rail.readUInt32LE(4),2);
  assert.equal(rail.readUInt32LE(8),rail.length);
  assert.ok(rail.length<2_000_000 && rail.length>100_000);
  assert.equal(gltf.nodes.filter(n=>n.extras?.atlas_layer==='rail').length,0);
  const layer=JSON.parse(rail.subarray(20,20+rail.readUInt32LE(12)).toString());
  assert.deepEqual(layer.nodes.filter(n=>n.extras?.atlas_layer==='rail').map(n=>n.name).sort(),
    ['RailLines','RailStations']);
  const input=read('blender/chiba-rail.json');
  assert.equal(input.routes.length,846);
  assert.equal(input.stations.length,386);
  assert.equal(input.source.license,'CC-BY-4.0');
  assert.ok(input.routes.every(n=>n.line && n.operator && n.parts.length));
  assert.ok(input.stations.some(n=>n.name==='成田空港'));
});

test('the actual Three.js loader opens the terrain and rail GLBs', async () => {
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const parse=(buf)=>new GLTFLoader().parseAsync(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength),'');
  const regular=await parse(b);
  assert.equal(regular.scene.getObjectByName('ChibaTerrain').isMesh,true);
  const rail=await parse(readFileSync(from('public/assets/chiba-rail.glb')));
  assert.equal(rail.scene.getObjectByName('RailLines').isMesh,true);
});

test('no-WebGL fallback is a bundled Blender still, not a runtime API',()=>{
  assert.ok(statSync(from('public/assets/chiba-overview.jpg')).size>30_000);
  const html=readFileSync(from('index.html'),'utf8');
  const main=readFileSync(from('src/main.ts'),'utf8');
  assert.match(html,/<img id="terrain-preview" hidden/);
  assert.match(main,/\.catch\(error\s*=>\s*\{[\s\S]*preview\.hidden=false/);
});

test('georeferenced ocean samples distinguish shallow Tokyo Bay from the offshore Pacific', ()=>{
  const sea=read('blender/chiba-marine.json');
  const {grid,wetCount,contextCount,probes,bounds,nativeArcSeconds}=sea.stats;
  assert.equal(nativeArcSeconds,15);
  assert.equal(sea.lon.length,grid[0]);assert.equal(sea.lat.length,grid[1]);
  assert.equal(sea.water_m.flat().filter(v=>v!==null).length,wetCount);
  assert.equal(sea.context_m.flat().filter(v=>v!==null).length,contextCount);
  assert.ok(bounds[0]<139.5 && bounds[2]>141.2 && bounds[1]<34.6 && bounds[3]>36.2);
  assert.ok(probes['tokyo-bay-inner'].elevationM > -55 && probes['tokyo-bay-inner'].elevationM < -2);
  assert.ok(probes['boso-southeast'].elevationM < -250);
  assert.ok(sea.water_m.every((row,j)=>row.every((v,i)=>v===null || (v<=0 && sea.context_m[j][i]===null))));
  assert.match(sea.source.elevation,/N45E135_surface\.tif$/);
});
test('marine GLB contains separately renderable water, bathymetry and main-island context',async()=>{
  const file=readFileSync(from('public/assets/chiba-marine.glb'));
  assert.ok(file.length<4_000_000 && file.length>1_000_000);
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const model=await new GLTFLoader().parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'');
  const byLayer=Object.fromEntries(model.scene.children.map(c=>[c.userData.marine_layer,c]));
  assert.deepEqual(Object.keys(byLayer).sort(),['bed','context','water']);
  for(const object of Object.values(byLayer))assert.ok(object.isMesh&&object.geometry.attributes.color.count>100);
  byLayer.bed.geometry.computeBoundingBox();
  byLayer.water.geometry.computeBoundingBox();
  assert.equal(byLayer.bed.userData.vertical_exaggeration,2.5);
  assert.ok(byLayer.bed.geometry.boundingBox.min.y < -2);
  assert.ok(byLayer.water.geometry.boundingBox.min.y > -.07 && byLayer.water.geometry.boundingBox.max.y < -.04);
});

test('WorldCover classifications retain every and only N03 land cell',()=>{
  const cover=read('blender/chiba-landcover.json');
  const terrain=prepared.land_m;
  const allowed=new Set([10,20,30,40,50,60,70,80,90,95,100]);
  assert.equal(cover.classes.length,terrain.length);
  let populated=0;
  for(let j=0;j<terrain.length;j++){
    assert.equal(cover.classes[j].length,terrain[j].length);
    for(let i=0;i<terrain[j].length;i++){
      const code=cover.classes[j][i];
      if(terrain[j][i]===null){assert.equal(code,0);continue;}
      assert.ok(allowed.has(code));
      populated++;
    }
  }
  assert.equal(populated,prepared.stats.landSamples);
  assert.equal(Object.values(cover.counts).reduce((a,b)=>a+b,0),populated);
  const surface=gltf.nodes.find(n=>n.name==='ChibaTerrain');
  assert.match(surface.extras.source,/ESA WorldCover 2021/);
  assert.ok(gltf.meshes[surface.mesh].primitives[0].attributes.COLOR_0>=0);
});

test('both independently georeferenced lighthouse studies match their authoritative model heights',async()=>{
  const input=read('tooling/coast_sites.json').filter(i=>!i.positionSource);
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  assert.deepEqual(input.map(i=>i.heightM),[31,15]);
  for(const site of input){
    const name=site.id;
    const info=read('blender/coast/'+name+'-terrain.json');
    const buffer=readFileSync(from('public/assets/coast/'+name+'.glb'));
    assert.ok(buffer.length<=1_150_000);
    assert.ok(statSync(from('blender/coast/'+name+'.blend')).size>500_000);
    const scene=(await new GLTFLoader().parseAsync(buffer.buffer.slice(buffer.byteOffset,buffer.byteOffset+buffer.byteLength),'')).scene;
    const tower=scene.children.filter(mesh=>mesh.userData.tower_height_m===site.heightM);
    assert.ok(tower.length>3);
    let top=-Infinity,base=Infinity;
    for(const mesh of tower){
      assert.equal(mesh.userData.source,site.source);
      mesh.geometry.computeBoundingBox();
      top=Math.max(top,mesh.geometry.boundingBox.max.y);
      base=Math.min(base,mesh.geometry.boundingBox.min.y);
    }
    assert.ok(Math.abs(top-base-site.heightM)<.002);
    assert.ok(Math.abs(base-info.groundAtTowerM)<.002);
    assert.equal(info.provenance.gridSpacingM,12);
    assert.equal(info.provenance.landCover.license,'CC BY 4.0');
    assert.ok(info.cover.length===121 && info.cover[0].length===121);
    const cells=info.cells.flat().filter(v=>v!==null);
    const gsiCount=Object.values(info.provenance.sampleCounts).reduce((a,b)=>a+b);
    assert.equal(cells.length,gsiCount);
    assert.ok(scene.children.some(mesh=>mesh.userData.sample_count===gsiCount));
  }
});

test('city pilot uses three georeferenced PLATEAU source tiles and real exterior geometry',async()=>{
  const provenance=read('docs/city-provenance.json');
  assert.equal(Object.keys(provenance.files).length,3);
  assert.equal(provenance.stats.lod1+provenance.stats.lod2,4903);
  assert.equal(provenance.stats.lod2,392);
  const city=readFileSync(from('public/assets/city/chiba-centre.glb'));
  assert.equal(city.readUInt32LE(8),city.length);
  assert.ok(city.length<8_000_000);
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
  const gltf=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(city.buffer.slice(city.byteOffset,city.byteOffset+city.byteLength),'');
  const names=gltf.scene.children.map(o=>o.name);
  assert.ok(names.some(n=>n.startsWith('GSI')));
  assert.ok(names.some(n=>n.startsWith('PLATEAU_LoD2_roof')));
  assert.ok(names.some(n=>n.startsWith('PLATEAU_LoD1_wall')));
});

test('Futtsu public control point and 21.8m deck retain actual metre scale in the GLB',async()=>{
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const info=read('blender/coast/futtsu-terrain.json');
  const file=readFileSync(from('public/assets/coast/futtsu.glb'));
  assert.ok(file.length<1_350_000);
  const gltf=await new GLTFLoader().parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'');
  const deck=gltf.scene.children.find(m=>m.userData.deck_count===36);
  assert.equal(deck.userData.deck_side_m,7);
  assert.equal(deck.userData.anchor_role,'official north support');
  assert.equal(deck.userData.position_reference,info.site.positionSource);
  deck.geometry.computeBoundingBox();
  assert.ok(Math.abs(deck.geometry.boundingBox.max.y-info.groundAtTowerM-21.8)<.001);
  assert.equal(info.groundAtTowerM,1.94);
});

test('Port Tower GLB retains official tower body, diamond dimensions and antenna tip',async()=>{
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const site=read('tooling/coast_sites.json').find(site=>site.id==='porttower');
  const info=read('blender/coast/porttower-terrain.json');
  assert.deepEqual(info.site,site);
  assert.equal(info.groundAtTowerM,2.73);
  assert.equal(info.provenance.landCover.edition,'ESA WorldCover 2021 v200');
  assert.ok(info.cells.flat().some(x=>x===null),'study must reach the port water');
  assert.ok(readFileSync(from('public/assets/coast/porttower.jpg')).equals(readFileSync(from('docs/renders/porttower-tower.jpg'))));
  const file=readFileSync(from('public/assets/coast/porttower.glb'));
  assert.ok(file.length<2_200_000);
  const {scene}=await new GLTFLoader().parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'');
  const panels=scene.children.find(x=>x.userData.facade_study_panels===5588);
  assert.equal(panels.userData.tower_height_m,125.15);
  function bounds(name){
    const mesh=scene.getObjectByName(name.replaceAll(" ","_"));
    assert.ok(mesh?.isMesh,name);
    mesh.geometry.computeBoundingBox();
    return mesh.geometry.boundingBox;
  }
  const trim=bounds('Exterior painted trim');
  const mast=bounds('Roof patina');
  const roof=scene.getObjectByName('Exterior_painted_trim').geometry.getAttribute('position');
  const corners=[];
  for(let i=0;i<roof.count;i++)if(Math.abs(roof.getY(i)-info.groundAtTowerM-125.15)<.001)corners.push([roof.getX(i),roof.getZ(i)]);
  function span(axis){const v=corners.map(p=>p[axis]);return Math.max(...v)-Math.min(...v)}
  assert.ok(Math.abs(trim.max.y-info.groundAtTowerM-125.15)<.001);
  assert.ok(Math.abs(mast.max.y-info.groundAtTowerM-137.25)<.001);
  assert.ok(Math.abs(span(0)-15.12)<.001);
  assert.ok(Math.abs(span(1)-26.18)<.001);
  for(const page of ['index.html','city.html','coast.html'])
    assert.match(readFileSync(from(page),'utf8'),/coast\.html\?site=porttower/);
});

test('Katakai covers an open Pacific beach without inventing measured elevations', async()=>{
  const id='katakai';
  const info=read('blender/coast/'+id+'-terrain.json');
  const site=read('tooling/coast_sites.json').find(s=>s.id===id);
  const path='public/assets/coast/'+id;
  const data=readFileSync(from(path+'.glb'));
  assert.equal(site.heightM,null);
  assert.deepEqual(info.site,site);
  assert.equal(info.radiusM,720);
  assert.equal(info.provenance.gridSpacingM,12);
  assert.deepEqual(info.provenance.sampleCounts,{dem5a_png:10_087,dem_png:322});
  const count=info.cells.flat().filter(Number.isFinite).length;
  assert.equal(count,10_409);
  assert.equal(info.cells.flat().filter(x=>x===null).length,4_232);
  assert.equal(info.provenance.landSeaStudy.sourceTiles.length,8);
  for(const source of info.provenance.landSeaStudy.sourceTiles){
    assert.match(source.url,/^https:\/\/cyberjapandata\.gsi\.go\.jp\/xyz\/(std|seamlessphoto)\//);
    assert.match(source.sha256,/^[0-9a-f]{64}$/);
  }
  assert.equal(info.shoreline.length,20);
  assert.ok(info.shoreline.every(([x,y],i)=>Number.isFinite(x)&&Number.isFinite(y)&&(!i||y<info.shoreline[i-1][1])));
  assert.ok(data.length<=2_200_000);
  assert.ok(statSync(from('blender/coast/'+id+'.blend')).size>800_000);
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  const {scene}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'');
  const ground=scene.children.find(o=>o.userData.sample_count===count);
  assert.ok(ground);
  // Recheck all exported base heights against the exact source grid, not just its range.
  const p=ground.geometry.getAttribute('position');
  const exported=new Set();
  for(let k=0;k<p.count;k++){
    const i=Math.round((p.getX(k)+720)/12),j=Math.round((-p.getZ(k)+720)/12);
    const h=info.cells[j][i];
    assert.ok(Number.isFinite(h)&&Math.abs(p.getY(k)-h)<.0001);
    exported.add(j*info.gridN+i);
  }
  // At most a few isolated DEM nodes can be omitted by the GLB export with no adjacent face.
  assert.ok(count-exported.size<40);
  const foreshore=scene.children.find(o=>o.userData.profile_station_count);
  assert.ok(foreshore?.userData.profile_station_count>=75);
  assert.match(foreshore.userData.source,/interpolated, not measured/);
  assert.ok(scene.children.some(o=>o.userData.shoreline_stations===info.shoreline.length));
  assert.ok(scene.children.every(o=>o.userData.tower_height_m===undefined));
  for(const page of ['index.html','coast.html'])
    assert.match(readFileSync(from(page),'utf8'),/coast\.html\?site=katakai/);
  assert.ok(readFileSync(from(path+'.jpg')).equals(readFileSync(from('docs/renders/katakai-surf.jpg'))));
});
