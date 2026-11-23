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
