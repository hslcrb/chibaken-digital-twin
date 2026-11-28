import { Group, InstancedMesh, Mesh } from 'three';
import type { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export interface ForestAsset {
  readonly trunks: string;
  readonly ground: string;
  readonly representativeTrees: number;
  readonly treeBytes: number;
  readonly groundBytes: number;
}

/** Same local metre frame and exact triangle interpolation as the city DEM. */
export const osmForestAssets: Readonly<Partial<Record<string,ForestAsset>>> = {
  'sakura-osm-city': {
    trunks: 'assets/osm/sakura-forest.glb', ground: 'assets/osm/sakura-forest-ground.glb',
    representativeTrees: 8805, treeBytes: 600_000, groundBytes: 1_600_000,
  },
  'yachiyo-osm-city': {
    trunks: 'assets/osm/yachiyo-forest.glb', ground: 'assets/osm/yachiyo-forest-ground.glb',
    representativeTrees: 1485, treeBytes: 130_000, groundBytes: 450_000,
  },
  'narita-osm-city': {
    trunks: 'assets/osm/narita-forest.glb', ground: 'assets/osm/narita-forest-ground.glb',
    representativeTrees: 13984, treeBytes: 800_000, groundBytes: 3_300_000,
  },
  'inzai-osm-city': {
    trunks: 'assets/osm/inzai-forest.glb', ground: 'assets/osm/inzai-forest-ground.glb',
    representativeTrees: 6656, treeBytes: 400_000, groundBytes: 1_500_000,
  },
  'yotsukaido-osm-city': {
    trunks: 'assets/osm/yotsukaido-forest.glb', ground: 'assets/osm/yotsukaido-forest-ground.glb',
    representativeTrees: 2254, treeBytes: 150_000, groundBytes: 400_000,
  },
};

export function loadOsmForest(loader:GLTFLoader, base:string, dispose:(group:Group)=>void) {
  const attempted = new WeakSet<Group>();
  async function fetchGlb(path:string,budget:number,signal:AbortSignal) {
    const response=await fetch(base+path,{signal});
    if(!response.ok)throw Error('OSM woodland HTTP '+response.status);
    const declared=Number(response.headers.get('content-length'));
    if(declared>budget)throw Error('OSM woodland transfer exceeds budget');
    const bytes=await response.arrayBuffer();
    if(bytes.byteLength<20 || bytes.byteLength>budget) throw Error('Invalid OSM woodland asset length');
    const view=new DataView(bytes);
    if(view.getUint32(0,true)!==0x46546c67 || view.getUint32(8,true)!==bytes.byteLength) throw Error('Invalid OSM woodland GLB');
    return bytes;
  }
  return async function addForest(placeId:string, parent:Group, retained:()=>boolean, redraw:()=>void) {
    const source=osmForestAssets[placeId];
    if(!source || attempted.has(parent))return;
    attempted.add(parent);
    const abort=new AbortController();
    const timeout=setTimeout(()=>abort.abort(),12000);
    const overlay=new Group();
    overlay.name='OSM woodland';
    try {
      const files=await Promise.all([
        fetchGlb(source.trunks,source.treeBytes,abort.signal),
        fetchGlb(source.ground,source.groundBytes,abort.signal),
      ]);
      if(!retained())return;
      const models=await Promise.allSettled(files.map(bytes=>loader.parseAsync(bytes,'')));
      for(const model of models)if(model.status==='fulfilled')overlay.add(model.value.scene);
      if(!retained() || abort.signal.aborted){dispose(overlay);return;}
      if(models[0].status!=='fulfilled'||models[1].status!=='fulfilled')throw Error('OSM woodland decode failed');
      let trees=0, instanced=0, coverPatches=0;
      models[0].value.scene.traverse(object=>{
        if(object instanceof InstancedMesh){
          trees+=object.count;
          instanced+=object.count;
          // Normal frustum culling works at forest-tile granularity, not
          // one shared city-wide bounding sphere.
          object.computeBoundingSphere();
        }else if(object instanceof Mesh){
          trees++;
        }
      });
      models[1].value.scene.traverse(o=>{if(o instanceof Mesh)coverPatches++;});
      if(trees!==source.representativeTrees||instanced<.97*trees||!coverPatches)throw Error('Incomplete OSM woodland geometry');
      parent.add(overlay);
      redraw();
    }catch(error){
      if(!overlay.parent)dispose(overlay);
      attempted.delete(parent);
      if(retained())console.warn('Optional OSM woodland failed',error);
    }finally{
      clearTimeout(timeout);
    }
  };
}
