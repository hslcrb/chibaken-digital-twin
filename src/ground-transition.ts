import {Vector2,Vector4} from 'three';
import type {Material} from 'three';
import type {PatchFeather} from './unified-geometry';

// Match the expanded land fade and the regional core cut to the same coordinates.
const vertexCommon='#include <common>\nvarying vec2 vAtlasPatch;';
const vertexBegin='#include <begin_vertex>\nvAtlasPatch = (modelMatrix * vec4(transformed, 1.0)).xz;';
const fragmentCommon=`#include <common>
varying vec2 vAtlasPatch;
uniform vec4 patchBound;
uniform vec2 patchMargin;
float patchEdge() {
 vec2 d = abs(vAtlasPatch - (patchBound.xy+patchBound.zw)*.5)
  - (patchBound.zw-patchBound.xy)*.5 + patchMargin.x;
 return patchMargin.x - length(max(d,0.0)) - min(max(d.x,d.y),0.0);
}`;
export function groundTransition(material:Material,layer:'regional'|'detail',patch?:PatchFeather){
 const bound=new Vector4(), margin=new Vector2();
 const update=(next?:PatchFeather)=>{
  if(!next){margin.set(0,0);return;}
  bound.set(next.lowX,next.lowZ,next.highX,next.highZ);
  margin.set(next.round,next.inset);
 };
 update(patch);
 material.customProgramCacheKey=()=>'rounded-ground-v2-'+layer;
 material.onBeforeCompile=shader=>{
  shader.uniforms.patchBound={value:bound};
  shader.uniforms.patchMargin={value:margin};
  shader.vertexShader=shader.vertexShader.replace('#include <common>',vertexCommon).replace('#include <begin_vertex>',vertexBegin);
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',fragmentCommon)
   .replace('#include <alphatest_fragment>',(layer==='detail'
    ? 'diffuseColor.a *= smoothstep(0.0, patchMargin.y, patchEdge());'
    : 'if (patchMargin.y > 0.0 && patchEdge() > patchMargin.y) discard;')+'\n#include <alphatest_fragment>');
 };
 if(layer==='detail'){material.transparent=true;material.depthWrite=false;}
 return update;
}
