import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { atlasPosition, localScales, nearDetail, legacyView, osmMunicipalViews, osmCityId, DETAIL_ZOOM, closeGroundY } from '../src/unified-geometry.ts';

test('real east/north coordinates map onto the atlas and metres stay 1:1 vertically', () => {
 assert.deepEqual(atlasPosition(140.3,35.5),[0,0]);
 const [x,z]=atlasPosition(140.10625,35.6125);
 assert.ok(x < -17 && x > -18 && z < -12 && z > -13);
 const [east,up,south]=localScales(35.6125,6378137);
 assert.ok(east>.00099 && east<.00101);
 assert.equal(up,.001);
 assert.ok(south>.00099 && south<.00101);
 assert.ok(Math.abs(closeGroundY(.025+25*9/1000)-.025)<1e-10);
});
test('only nearby detail is requested at close zoom, with bounds and preferred overlap',()=>{
 const patches=[{id:'city',longitude:140.1,latitude:35.6,radius:3},{id:'tower',longitude:140.08,latitude:35.6,radius:.9}];
 const [x,z]=atlasPosition(140.086,35.6);
 assert.equal(nearDetail(patches,x,z,DETAIL_ZOOM-1),undefined);
 assert.equal(nearDetail(patches,x,z,DETAIL_ZOOM,'city')?.id,'city');
 assert.equal(nearDetail(patches,x,z,DETAIL_ZOOM)?.id,'tower');
 assert.equal(nearDetail(patches,0,0,DETAIL_ZOOM),undefined);
});
test('old URLs target the same main scene without allowing unknown URL injection',()=>{
 assert.equal(legacyView('/coast.html', '?site=tateyama'), 'tateyama');
 assert.equal(legacyView('/city.html',''), 'chiba-city');
 assert.equal(legacyView('/coast.html','?site=<script>'),'inubosaki');
 assert.equal(legacyView('/','?view=constructor'),undefined);
 const html=readFileSync(new URL('../index.html',import.meta.url),'utf8');
 assert.match(html,/href="\.\/\?view=chiba-city"/);
 assert.match(html,/href="\.\/\?view=niemonjima"/);
});

test('inland town GLBs carry actual GSI polygons and measured terrain at 1:1 vertical scale',async()=>{
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {Mesh}=await import('three');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 for(const [id,count] of [['tako-town',2159],['otaki-town',1047]]){
  const read=path=>readFileSync(new URL('../'+path,import.meta.url));
  const src=JSON.parse(read('blender/towns/'+id+'.json'));
  assert.equal(src.buildings.length,count);
  assert.equal(src.stepM,20);assert.equal(src.dem.length**2,7569);
  assert.ok(Object.keys(src.source.tiles).some(u=>u.includes('/experimental_bvmap/')));
  assert.ok(Object.values(src.source.tiles).every(h=>/^[0-9a-f]{64}$/.test(h)));
  const b=read('public/assets/towns/'+id+'.glb');assert.ok(b.length<1_800_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),'');
  const walls=scene.children.find(o=>o.userData.footprint_count===count);
  assert.ok(walls instanceof Mesh);assert.match(walls.userData.height_mode,/schematic/);
  const terrain=scene.children.find(o=>o.userData.dem_points===7569);
  assert.ok(terrain instanceof Mesh);
  const verts=terrain.geometry.getAttribute('position');
  for(let i=0;i<verts.count;i+=29){
   const x=Math.round((verts.getX(i)+src.halfM)/src.stepM);
   const y=Math.round((-verts.getZ(i)+src.halfM)/src.stepM);
   assert.ok(Math.abs(src.dem[y][x]-verts.getY(i))<.0001);
  }
  assert.ok(scene.children.some(o=>o.name.startsWith('GSI_road')));
  assert.ok(scene.children.some(o=>o.name.startsWith('GSI_mapped_inland_water')));
  const [sx,sy,sz]=localScales(src.reference[1]);assert.equal(sy,.001);
  assert.ok(sx>0&&sz>0);
 }
});

test('city/town blend shares an aligned rounded core and keeps the outside visible',async()=>{
 const {patchEdge,patchBlend}=await import('../src/unified-geometry.ts');
 const bounds={lowX:10,lowZ:15,highX:14,highZ:18,round:.45,inset:.4};
 assert.ok(patchEdge(10,15,bounds)<0);
 assert.equal(patchBlend(10,16,bounds),0);
 assert.ok(Math.abs(patchBlend(10.2,16,bounds)-.5)<1e-10);
 assert.equal(patchBlend(12,16,bounds),1);
 assert.ok(patchEdge(10.4,15.4,bounds)<bounds.inset);
 assert.equal(patchBlend(9.9,16,bounds),0);
});

test('camera sweep stops at solid triangles but does not forbid clear space beside walls',async()=>{
 const {TriangleGrid,slide}=await import('../src/camera-collision.ts');
 const {Vector3,Triangle}=await import('three');
 const p=(x,y,z)=>new Vector3(x,y,z);
 const grid=new TriangleGrid(1);
 grid.add(new Triangle(p(0,0,-1),p(0,1,-1),p(0,0,1)));
 grid.add(new Triangle(p(0,1,-1),p(0,1,1),p(0,0,1)));
 const stop=slide([grid],p(-2,.5,0),p(4,0,0),.05);
 assert.ok(stop.x<-.049&&stop.x>-.06);
 assert.ok(slide([grid],p(-2,2,0),p(4,0,0),.05).x>1.99);
 assert.ok(slide([grid],p(-2,.5,1.2),p(4,0,0),.05).x>1.99);
 assert.ok(slide([grid],p(-.052,.5,0),p(.3,0,.7),.05).z>.6);
});

test('camera body cannot graze through a roof edge or floor but can pass an actual opening',async()=>{
 const {TriangleGrid,slide}=await import('../src/camera-collision.ts');
 const {Vector3,Triangle}=await import('three');
 const p=(x,y,z)=>new Vector3(x,y,z);
 const grid=new TriangleGrid(.3);
 grid.add(new Triangle(p(0,0,0),p(1,0,0),p(0,0,1)));
 assert.ok(slide([grid],p(.2,1,.2),p(0,-2,0),.1).y>=.1);
 const near=slide([grid],p(-.05,.4,.3),p(0,-.8,0),.1);
 assert.ok(near.x<-.05||near.y>.05,'the body, not just the camera center, touches that edge');
 const clear=slide([grid],p(-.11,.4,.3),p(0,-.8,0),.1);
 assert.ok(clear.y<-.39);
});

test('camera geometry includes existing surveyed and built solids, never the sea render layer',async()=>{
 const {isDetailSolid}=await import('../src/camera-collision.ts');
 for(const n of ['PLATEAU_LoD2_wall','GSI_measured_town_ground','GSI_mapped_building_roofs','Measuredcoastalterrain','Light_masonry','Exterior_painted_trim','Tateyama_Sunset_Pier','GSI_outline-derived_town_roofs']) assert.ok(isDetailSolid(n),n);
 for(const n of ['Harbor_water_plane','Illustrative_surface_water','Katakai_Pacific_surf_water','Pacific_surface_·_shore_distance_color','GSI_road_centerlines','Coastal_shelter-belt','Hamanabuto_landmark_marker']) assert.ok(!isDetailSolid(n),n);
});

test('City Hall is a preset within the Chiba atlas, with measured southern shell and design-derived northeast glazing',async()=>{
 const {legacyView,cityHallOffset}=await import('../src/unified-geometry.ts');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 assert.equal(legacyView('/','?view=city-hall'),'city-hall');
 assert.equal(legacyView('/','?view=city-hall-northeast'),'city-hall-northeast');
 assert.deepEqual(cityHallOffset,[-4,26,591]);
 const file=readFileSync(new URL('../public/assets/city/chiba-cityhall.glb',import.meta.url));
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 assert.ok(file.byteLength<600_000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'');
 assert.equal(scene.children.length,10);
 const north=scene.children.filter(x=>x.name.includes('northeast'));
 assert.equal(north.length,2);
 assert.ok(north.every(x=>x.userData.photo_inferred===false&&x.userData.design_document.includes('A-19')));
 assert.ok(north.some(x=>x.name.endsWith('Glass')));
 assert.ok(north.every(mesh=>{
    const positions=mesh.geometry.attributes.position;
    for(let i=0;i<positions.count;i++){
      // glTF Y-up / south-positive; only the high-wing plane, with a small face offset.
      const x=positions.getX(i), y=positions.getY(i), z=-positions.getZ(i);
      if(Math.abs(.7706*x+.6373*z+382.65)>.3||y<15||y>52) return false;
    }
    return true;
 }));
 for(const [side,source] of [['southwest',64],['southeast',67]]){
  const layer=scene.children.filter(x=>x.name.includes(side));
  assert.equal(layer.length,4);
  assert.ok(layer.every(x=>x.userData.source_wall_faces===source&&x.userData.photo_inferred));
  assert.ok(layer.some(x=>x.name.endsWith('Warm_louvre')));
  for(const mesh of layer){
   mesh.geometry.computeBoundingBox();
   const {min,max}=mesh.geometry.boundingBox;
   assert.ok(min.x>-78&&max.x<77&&min.y>2.6&&max.y<56&&min.z>539&&max.z<649);
  }
 }
});

test('overview depth keeps a low orbit from horizontally cutting the atlas without moving its controls',async()=>{
 const {Box3,OrthographicCamera,Vector3}=await import('three');
 const {fitOverviewDepth}=await import('../src/orbit-depth.ts');
 const camera=new OrthographicCamera(-110,110,70,-70,.0005,550);
 camera.zoom=.9;camera.position.set(-8,15,36);camera.lookAt(5,-55,-31);
 camera.updateProjectionMatrix();camera.updateMatrixWorld();
 const points=[new Vector3(0,0,-33),new Vector3(-4,0,60),new Vector3(14,-.08,63)];
 const before=points.map(point=>point.clone().project(camera));
 assert.ok(before[1].z < -1,'reproduction: foreground lies in front of the original near plane');
 assert.ok(Math.abs(before[1].y)<1,'cut point is inside the viewport');
 const bounds=new Box3(new Vector3(-300,-10,-300),new Vector3(300,8,300));
 const fitted=fitOverviewDepth(camera,new OrthographicCamera(),bounds);
 assert.notEqual(fitted,camera);
 assert.deepEqual(camera.position.toArray(),[-8,15,36]);
 assert.equal(camera.far,550);
 for(const [i,point] of points.entries()){
  const clipped=point.clone().project(fitted);
  assert.ok(clipped.z>-1&&clipped.z<1);
  assert.ok(Math.abs(clipped.x-before[i].x)<1e-12);
  assert.ok(Math.abs(clipped.y-before[i].y)<1e-12);
 }
});

test('Sakura windmill resolves only nearby and retains its official model scale in the GLB', async()=>{
 const name='sakura-liefde', lon=140.201669, lat=35.741339;
 const [x,z]=atlasPosition(lon,lat);
 const place={id:name,longitude:lon,latitude:lat,radius:.15};
 assert.equal(nearDetail([place],x,z,DETAIL_ZOOM-1),undefined);
 assert.equal(nearDetail([place],x,z+.3,DETAIL_ZOOM),undefined);
 assert.equal(nearDetail([place],x,z,DETAIL_ZOOM),place);
 assert.equal(legacyView('/','?view=sakura-liefde'),name);
 const {Box3}=await import('three');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const f=readFileSync(new URL('../public/assets/sakura/liefde.glb',import.meta.url));
 assert.ok(f.length<600_000);
 assert.equal(f.readUInt32LE(8),f.length);
 const {scene}=await new GLTFLoader().parseAsync(f.buffer.slice(f.byteOffset,f.byteOffset+f.length),'');
 assert.equal(scene.children.length,12);
 assert.ok(scene.children.every(o=>o.isMesh&&o.userData.rotor_diameter_m===27.5&&o.userData.body_height_m===15.6));
 const thatch=scene.getObjectByName('Liefde_thatch'), masonry=scene.getObjectByName('Liefde_masonry');
 assert.ok(Math.abs(new Box3().setFromObject(thatch).max.y-15.6)<.001);
 assert.equal(isNaN(new Box3().setFromObject(masonry).min.y),false);
 const model=new Box3().setFromObject(scene);
 assert.ok(model.max.x-model.min.x>26.8&&model.max.x-model.min.x<27.6);
 assert.ok(model.min.y>=0&&model.max.y>27.8&&model.max.y<28.2);
 const atlas=readFileSync(new URL('../public/assets/chiba-prefecture.glb',import.meta.url));
 const base=JSON.parse(atlas.subarray(20,20+atlas.readUInt32LE(12)).toString());
 assert.ok(!base.nodes.some(n=>n.name.startsWith('Liefde_')));
});

test('Funabashi retains its measured terrain and distinct exterior footprints with real GPU instances',async()=>{
 const asset=readFileSync(new URL('../public/assets/campus/funabashi-campus.glb',import.meta.url));
 const source=JSON.parse(readFileSync(new URL('../blender/campus/funabashi-campus.json',import.meta.url),'utf8'));
 assert.deepEqual(source.reference,[140.05912,35.71895]);
 assert.equal(legacyView('/','?view=funabashi-campus'),'funabashi-campus');
 assert.equal(source.dem.length,105);
 assert.ok(source.dem.every(r=>r.length===105&&r.every(Number.isFinite)));
 assert.deepEqual(source.buildings.map(b=>b.id),['middle-high','primary']);
 const terrain=source.dem.flat();
 assert.equal(Math.min(...terrain),20.65);
 assert.equal(Math.max(...terrain),31.43);
 for(const building of source.buildings){
  const twiceArea=ring=>ring.reduce((s,a,i)=>s+a[0]*ring[(i+1)%ring.length][1]-a[1]*ring[(i+1)%ring.length][0],0);
  const expected=(Math.abs(twiceArea(building.rings[0]))-building.rings.slice(1).reduce((s,r)=>s+Math.abs(twiceArea(r)),0))/2;
  const roof=building.roofTriangles.reduce((s,r)=>s+Math.abs(twiceArea(r))/2,0);
  assert.ok(Math.abs(expected-roof)<.02,'closed roof covers traced footprint only');
  assert.ok(Math.abs(expected-building.areaM2)<1);
 }
 assert.equal(asset.readUInt32LE(8),asset.length);
 assert.ok(asset.length<820_000);
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {Box3}=await import('three');
 const f=asset.buffer.slice(asset.byteOffset,asset.byteOffset+asset.length);
 const {scene,parser}=await new GLTFLoader().parseAsync(f,'');
 assert.ok(parser.json.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 const ground=scene.children.find(o=>o.userData.dem_points===11025);
 assert.ok(ground?.isMesh&&ground.userData.spacing_m===5);
 assert.equal(ground.geometry.attributes.position.count,11025);
 assert.deepEqual(scene.children.map(o=>o.userData.school_id).filter(Boolean),['middle-high','primary']);
 const inst=[];
 scene.traverse(o=>{if(o.isInstancedMesh)inst.push(o);});
 assert.equal(inst.length,6);
 assert.ok(inst.every(o=>o.count>1));
 const batches=parser.json.nodes.filter(n=>n.extensions?.EXT_mesh_gpu_instancing).map(n=>n.extensions.EXT_mesh_gpu_instancing);
 assert.equal(batches.length,2);
 assert.equal(batches.reduce((sum,n)=>sum+parser.json.accessors[n.attributes.TRANSLATION].count,0),534);
 const bounds=new Box3().setFromObject(scene);
 assert.equal(bounds.max.x-bounds.min.x,520);
 assert.ok(bounds.max.y>35&&bounds.max.y<44);
});

test('Furusato Square opens as a separate historical mesh scene with real coordinates', async()=>{
 assert.equal(legacyView('/','?view=sakura-furusato-square'),'sakura-furusato-square');
 const source=JSON.parse(readFileSync(new URL('../blender/sakura/furusato-square.json',import.meta.url)));
 assert.deepEqual(source.reference,[140.201669,35.741339]);
 assert.ok(source.dem.flat().every(Number.isFinite));
 assert.ok(source.water.length&&source.roads.length&&source.saranka.ring.length===4);
 const data=readFileSync(new URL('../public/assets/sakura/furusato-square.glb',import.meta.url));
 assert.ok(data.length<1_600_000);
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {scene}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),'');
 for(const name of ['GSI_square_ground','GSI_Kashimagawa_water','Saranka_timbers','Saranka_gabled_roof','Liefde_masonry'])
  assert.ok(scene.getObjectByName(name)?.isMesh,name);
 assert.equal(scene.getObjectByName('GSI_square_ground').geometry.attributes.position.count,source.landSampleIndices.length + source.landEdge.length*3);
});

test('Sakura shoreline vegetation uses shared instances, and water never blocks the camera',async()=>{
 const {isDetailSolid}=await import('../src/camera-collision.ts');
 assert.ok(isDetailSolid('GSI_square_ground'));
 assert.equal(isDetailSolid('GSI_Kashimagawa_water'),false);
 const f=readFileSync(new URL('../public/assets/sakura/furusato-square.glb',import.meta.url));
 const json=JSON.parse(f.subarray(20,20+f.readUInt32LE(12)).toString());
 const instances=json.nodes.filter(n=>n.extensions?.EXT_mesh_gpu_instancing);
 assert.equal(instances.length,2);
 assert.ok(instances.reduce((sum,n)=>sum+json.accessors[n.extensions.EXT_mesh_gpu_instancing.attributes.TRANSLATION].count,0)>=140);
});

test('the Sakura castle present-day view retains measured earthworks and verified museum footprint', async()=>{
 assert.equal(legacyView('/','?view=sakura-castle-park'),'sakura-castle-park');
 const source=JSON.parse(readFileSync(new URL('../blender/sakura/castle-park.json',import.meta.url),'utf8'));
 assert.deepEqual(source.reference,[140.21725,35.7233]);
 assert.equal(source.dem.flat().length,27225);
 assert.ok(source.transect.map(p=>p[2]).at(1)+2<source.transect[0][2]);
 assert.ok(source.transect[1][2]+2<source.transect[2][2]);
 assert.ok(source.museum.areaM2>13_500&&source.museum.areaM2<14_100);
 const asset=readFileSync(new URL('../public/assets/sakura/castle-park.glb',import.meta.url));
 assert.ok(asset.length<3_200_000&&asset.readUInt32LE(8)===asset.length);
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {scene,parser}=await new GLTFLoader().parseAsync(asset.buffer.slice(asset.byteOffset,asset.byteOffset+asset.byteLength),'');
 for(const name of ['GSI_castle_ground','Castle_moat_water','Ubagai_surface_water','Rekihaku_masonry_exterior'])
  assert.ok(scene.getObjectByName(name)?.isMesh, name);
 assert.ok(!parser.json.nodes.some(n=>/keep[_-](roof|tower)|tenshu[_-]reconstruction/i.test(n.name??'')));
 assert.ok(parser.json.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 const {isDetailSolid}=await import('../src/camera-collision.ts');
 assert.ok(isDetailSolid('GSI_castle_ground'));
 assert.ok(!isDetailSolid('Ubagai_surface_water'));
});

test('the Sakura Samurai street registers three distinct mapped public exteriors and shared hedgerows', async()=>{
 assert.equal(legacyView('/','?view=sakura-samurai-street'),'sakura-samurai-street');
 const d=JSON.parse(readFileSync(new URL('../blender/sakura/samurai-street.json',import.meta.url),'utf8'));
 assert.equal(d.dem.length*d.dem[0].length,4761);
 assert.deepEqual(d.houses.map(h=>h.id),['Takei','Tajima','Kawahara']);
 assert.ok(d.houses.every(h=>h.areaM2>100 && h.ring.length>6));
 assert.ok(d.houses[0].centroid[0]<d.houses[1].centroid[0]&&d.houses[1].centroid[0]<d.houses[2].centroid[0]);
 assert.ok(d.roads.length>20&&d.hedges.length>50);
 const b=readFileSync(new URL('../public/assets/sakura/samurai-street.glb',import.meta.url));
 assert.equal(b.toString('ascii',0,4),'glTF');assert.ok(b.length<2_500_000);
 const g=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(g.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 for(const name of ['GSI_samurai_ground','Takei_hip_roof','Tajima_thatch','Kawahara_thatch','Street_earthen_banks'])
  assert.ok(g.nodes.some(n=>n.name===name&&'mesh' in n),name);
 assert.equal(g.nodes.filter(n=>n.extensions?.EXT_mesh_gpu_instancing).length,2);
 const {isDetailSolid}=await import('../src/camera-collision.ts');
 assert.ok(isDetailSolid('GSI_samurai_ground')&&isDetailSolid('Takei_masonry_plinth'));
});

test('Hotta estate keeps five named exterior wings, a two-story roof, and an authored garden mesh',()=>{
 assert.equal(legacyView('/','?view=sakura-hotta-residence'),'sakura-hotta-residence');
 const d=JSON.parse(readFileSync(new URL('../blender/sakura/hotta-residence.json',import.meta.url),'utf8'));
 assert.equal(d.dem.length*d.dem[0].length,5625);
 assert.deepEqual(d.wings.map(h=>h.id),['Reception','Study','Living','Entrance','Bath']);
 assert.equal(d.wings.find(h=>h.id==='Living').stories,2);
 assert.equal(d.wings.filter(h=>h.copper).length,2);
 assert.ok(Math.abs(d.wings.reduce((s,w)=>s+w.officialM2,0)-445.23)<.01);
 const b=readFileSync(new URL('../public/assets/sakura/hotta-residence.glb',import.meta.url));
 assert.equal(b.toString('ascii',0,4),'glTF');assert.ok(b.length<2_500_000);
 const g=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
 assert.ok(g.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 for(const name of ['GSI_hotta_ground','Hotta_Reception_tiled_roof','Hotta_Study_copper_eaves','Hotta_Living_upper_tiled_roof','Hotta_Entrance_tiled_roof','Hotta_Bath_tiled_roof','Hotta_garden_lantern'])
  assert.ok(g.nodes.some(n=>n.name===name&&'mesh'in n),name);
});

test('Sakura OSM stays opt-in and does not replace the existing landmark selection',()=>{
 const [x,z]=atlasPosition(140.2249,35.7235);
 const entries=[{id:'sakura-osm-center',longitude:140.2249,latitude:35.7235,radius:.43,explicit:true},
   {id:'sakura-castle-park',longitude:140.2209,latitude:35.7235,radius:.46}];
 assert.equal(nearDetail(entries,x,z,DETAIL_ZOOM)?.id,'sakura-castle-park');
 assert.equal(nearDetail(entries,x,z,DETAIL_ZOOM,'sakura-osm-center')?.id,'sakura-osm-center');
 assert.equal(legacyView('/','?view=sakura-osm-center'),'sakura-osm-center');
});

test('OSM IDs are represented once across the compressed Blender building chunks',async()=>{
 const {createHash}=await import('node:crypto');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const read=p=>readFileSync(new URL('../'+p,import.meta.url));
 const src=read('public/data/osm/sakura-center.geojson');
 const osm=JSON.parse(src), data=JSON.parse(read('blender/osm/sakura-center.json'));
 assert.equal(osm.license,'ODbL-1.0');
 assert.equal(createHash('sha256').update(src).digest('hex'),data.provenance.footprintsSha256);
 const ids=osm.features.map(x=>x.id);
 assert.equal(new Set(ids).size,ids.length);
 assert.deepEqual(data.buildings.map(x=>x.id),ids);
 assert.equal(data.terrain.length**2,6241);
 assert.deepEqual(data.heightCounts,{estimated_default:96,estimated_from_levels:34});
 const file=read('public/assets/osm/sakura-center.glb');
 assert.ok(file.length<500_000);
 const scene=(await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'')).scene;
 assert.equal(scene.children.reduce((n,o)=>n+(o.userData.footprint_count??0),0),ids.length);
 assert.equal(scene.children.find(x=>x.name.startsWith('GSI_measured_Sakura_OSM_terrain')).userData.dem_points,6241);
 const html=read('index.html').toString();
 assert.match(html,/© OpenStreetMap contributors/);
 assert.match(html,/href="\.\/data\/osm\/sakura-center\.geojson"/);
});

test('7004 Sakura city OSM footprints survive Blender batching at city zoom',async()=>{
 const {gunzipSync}=await import('node:zlib');
 const {createHash}=await import('node:crypto');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const read=p=>readFileSync(new URL('../'+p,import.meta.url));
 const raw=gunzipSync(read('public/data/osm/sakura-city.geojson.gz'));
 const ids=JSON.parse(raw).features.map(f=>f.id);
 const parsed=JSON.parse(gunzipSync(read('blender/osm/sakura-city.json.gz')));
 assert.equal(ids.length,7004);
 assert.equal(ids.filter(id=>id.startsWith('relation/')).length,15);
 assert.equal(parsed.provenance.footprintsSha256,createHash('sha256').update(raw).digest('hex'));
 assert.deepEqual(ids,parsed.buildings.map(f=>f.id));
 const file=read('public/assets/osm/sakura-city.glb');
 assert.ok(file.length<2_850_000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'');
 assert.equal(scene.children.reduce((n,o)=>n+(o.userData.footprint_count??0),0),7004);
 assert.equal(scene.children[0].userData.dem_points,14641);
 const {Vector3}=await import('three');
 const u=new Vector3(), v=new Vector3(), w=new Vector3();
 let tris=0, degenerate=0;
 scene.traverse(m=>{
  if(!m.isMesh)return;
  const {index,attributes:{position}}=m.geometry;
  for(let k=0;k<(index?.count??position.count);k+=3){
   const vertex=j=>index?index.getX(k+j):k+j;
   u.fromBufferAttribute(position,vertex(0));
   v.fromBufferAttribute(position,vertex(1)).sub(u);
   w.fromBufferAttribute(position,vertex(2)).sub(u);
   if(v.cross(w).lengthSq()<1e-12)degenerate++;
   tris++;
  }
 });
 assert.equal(tris,148035);
 assert.equal(degenerate,0);
 const coords=[140.21378,35.69542];
 const [x,z]=atlasPosition(...coords);
 const choices=[{id:'sakura-osm-city',longitude:coords[0],latitude:coords[1],radius:10.5,minZoom:7,explicit:true}];
 assert.equal(nearDetail(choices,x,z,8),undefined);
 assert.equal(nearDetail(choices,x,z,8,'sakura-osm-city')?.id,'sakura-osm-city');
 assert.equal(nearDetail(choices,x,z,6,'sakura-osm-city'),undefined);
 assert.equal(legacyView('/','?view=sakura-osm-city'),'sakura-osm-city');
});

test('municipal scenes preserve complete building counts and nondegenerate GLB geometry',async()=>{
 const {gunzipSync}=await import('node:zlib');
 const {createHash}=await import('node:crypto');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const {Vector3}=await import('three');
 const read=p=>readFileSync(new URL('../'+p,import.meta.url));
 for(const [town,buildings,triangles,dem] of [['yachiyo',15449,253721,6241],['narita',19148,315851,22201],['inzai',1415,58434,14641],['yotsukaido',5903,108173,5041]]){
  const id=town+'-city';
  const src=gunzipSync(read('public/data/osm/'+id+'.geojson.gz'));
  const data=JSON.parse(gunzipSync(read('blender/osm/'+id+'.json.gz')));
  assert.equal(data.provenance.footprintsSha256,createHash('sha256').update(src).digest('hex'));
  assert.deepEqual(JSON.parse(src).features.map(f=>f.id),data.buildings.map(f=>f.id));
  const file=read('public/assets/osm/'+id+'.glb');
  assert.ok(file.length<8_000_000);
  const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(file.buffer.slice(file.byteOffset,file.byteOffset+file.byteLength),'');
  assert.equal(scene.children.reduce((n,o)=>n+(o.userData.footprint_count??0),0),buildings);
  assert.equal(scene.children[0].userData.dem_points,dem);
  const a=new Vector3(),b=new Vector3(),c=new Vector3();
  let tris=0, degenerate=0;
  scene.traverse(m=>{
   if(!m.isMesh)return;
   const {index,attributes:{position}}=m.geometry;
   for(let k=0;k<(index?.count??position.count);k+=3){
    const v=j=>index?index.getX(k+j):k+j;
    a.fromBufferAttribute(position,v(0));
    b.fromBufferAttribute(position,v(1)).sub(a);
    c.fromBufferAttribute(position,v(2)).sub(a);
    if(b.cross(c).lengthSq()<1e-12)degenerate++;
    tris++;
   }
  });
  assert.equal(tris,triangles);assert.equal(degenerate,0);
 }
});

test('Yachiyo and Narita routes are opt-in alongside the original Sakura scenes',()=>{
 for(const id of ['sakura-osm-city','yachiyo-osm-city','narita-osm-city'])
   assert.equal(legacyView('/', '?view='+id),id);
 const html=readFileSync(new URL('../index.html',import.meta.url),'utf8');
 for(const city of ['yachiyo','narita']){
   assert.ok(html.includes('data-atlas-place="'+city+'-osm-city"'));
   assert.ok(html.includes('./data/osm/'+city+'-city.geojson.gz'));
 }
 const at=[140.3608497925,35.8128186395], [x,z]=atlasPosition(...at);
 const places=[{id:'narita-osm-city',longitude:at[0],latitude:at[1],radius:14,explicit:true,minZoom:6}];
 assert.equal(nearDetail(places,x,z,8),undefined);
 assert.equal(nearDetail(places,x,z,8,'narita-osm-city')?.id,'narita-osm-city');
});

test('spatial registry, URLs, ODbL links and Blender origins agree for all five cities',async()=>{
 const {gunzipSync}=await import('node:zlib');
 const read=p=>readFileSync(new URL('../'+p,import.meta.url));
 const html=read('index.html').toString();
 assert.equal(osmMunicipalViews.length,5);
 assert.equal(osmMunicipalViews.reduce((n,p)=>n+p.count,0),48919);
 for(const p of osmMunicipalViews){
  const view=osmCityId(p.slug), at=atlasPosition(p.longitude,p.latitude);
  assert.equal(legacyView('/','?view='+view),view);
  assert.ok(html.includes('data-atlas-place="'+view+'"'));
  assert.ok(html.includes('./data/osm/'+p.slug+'-city.geojson.gz'));
  const d=JSON.parse(gunzipSync(read('blender/osm/'+p.slug+'-city.json.gz')));
  assert.deepEqual(d.center,[p.longitude,p.latitude]);
  assert.equal(d.half*2/1000,p.span);
  assert.equal(d.buildings.length,p.count);
  assert.equal(nearDetail([{...p,id:view,explicit:true}],...at,p.minZoom),undefined);
  assert.equal(nearDetail([{...p,id:view,explicit:true}],...at,p.minZoom,view)?.id,view);
 }
});

test('Yatomi uses the audited finer terrain and a small opt-in asset',async()=>{
 const {gunzipSync}=await import('node:zlib');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const read=p=>readFileSync(new URL('../'+p,import.meta.url));
 assert.equal(legacyView('/','?view=sakura-yatomi'),'sakura-yatomi');
 const d=JSON.parse(gunzipSync(read('blender/osm/sakura-yatomi.json.gz')));
 assert.equal(d.step,10);
 assert.equal(d.terrain.length**2,32761);
 assert.equal(d.buildings.length,9);
 const f=read('public/assets/osm/sakura-yatomi.glb');assert.ok(f.length<1_200_000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(f.buffer.slice(f.byteOffset,f.byteOffset+f.byteLength),'');
 assert.equal(scene.children.reduce((n,o)=>n+(o.userData.footprint_count??0),0),9);
 let tris=0;
 scene.traverse(m=>{if(m.isMesh)tris+=(m.geometry.index?.count??m.geometry.attributes.position.count)/3;});
 assert.equal(tris,83196);
});

test('Shin-kawa river terrace has opt-in routing and the audited fine terrain',async()=>{
 const {gunzipSync}=await import('node:zlib');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js');
 const read=p=>readFileSync(new URL('../'+p,import.meta.url));
 assert.equal(legacyView('/','?view=yachiyo-shinkawa'),'yachiyo-shinkawa');
 const d=JSON.parse(gunzipSync(read('blender/osm/yachiyo-shinkawa.json.gz')));
 assert.deepEqual(d.center,[140.1128,35.7305]);
 assert.equal(d.step,10);assert.equal(d.terrain.length**2,25921);assert.equal(d.buildings.length,185);
 const f=read('public/assets/osm/yachiyo-shinkawa.glb');assert.ok(f.length<1_400_000);
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(f.buffer.slice(f.byteOffset,f.byteOffset+f.byteLength),'');
 assert.equal(scene.children.reduce((n,o)=>n+(o.userData.footprint_count??0),0),185);
 let tris=0;scene.traverse(m=>{if(m.isMesh)tris+=(m.geometry.index?.count??m.geometry.attributes.position.count)/3;});
 assert.equal(tris,85731);
});
