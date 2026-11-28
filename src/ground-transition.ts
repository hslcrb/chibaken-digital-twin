import {Vector2,Vector4} from 'three';
import type {Material} from 'three';
import type {PatchFeather} from './unified-geometry';

// Match the expanded land fade and the regional core cut to the same coordinates.
// At the square, opaque complementary masks make the fade independent of whether
// the regional surface is higher than the local shore. Keep old scenes unchanged.
const vertexCommon='#include <common>\nvarying vec2 vAtlasPatch;';
const vertexBegin='#include <begin_vertex>\nvAtlasPatch = (modelMatrix * vec4(transformed, 1.0)).xz;';
const fragmentCommon=`#include <common>
varying vec2 vAtlasPatch;
uniform vec4 patchBound;
uniform vec2 patchMargin;
uniform float patchDither;
float patchEdge() {
 vec2 d = abs(vAtlasPatch - (patchBound.xy+patchBound.zw)*.5)
  - (patchBound.zw-patchBound.xy)*.5 + patchMargin.x;
 return patchMargin.x - length(max(d,0.0)) - min(max(d.x,d.y),0.0);
}
float patchNoise() {
 return fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))));
}`;
export function groundTransition(material:Material,layer:'regional'|'detail'|'detail-dither',patch?:PatchFeather){
 const bound=new Vector4(), margin=new Vector2(),dither={value:0};
 const update=(next?:PatchFeather)=>{
  dither.value=next?.dither?1:0;
  if(!next){margin.set(0,0);return;}
  bound.set(next.lowX,next.lowZ,next.highX,next.highZ);
  margin.set(next.round,next.inset);
 };
 update(patch);
 material.customProgramCacheKey=()=>'rounded-ground-v3-'+layer;
 material.onBeforeCompile=shader=>{
  shader.uniforms.patchDither=dither;
  shader.uniforms.patchBound={value:bound};
  shader.uniforms.patchMargin={value:margin};
  shader.vertexShader=shader.vertexShader.replace('#include <common>',vertexCommon).replace('#include <begin_vertex>',vertexBegin);
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',fragmentCommon)
   .replace('#include <alphatest_fragment>',(layer==='detail'
    ? 'diffuseColor.a *= smoothstep(0.0, patchMargin.y, patchEdge());'
    :layer==='detail-dither'
    ? 'if (smoothstep(0.0, patchMargin.y, patchEdge()) <= patchNoise()) discard;'
    : 'if (patchMargin.y > 0.0) { if (patchDither > 0.5) { if (smoothstep(0.0, patchMargin.y, patchEdge()) > patchNoise()) discard; } else if (patchEdge() > patchMargin.y) discard; }')+'\n#include <alphatest_fragment>');
 };
 if(layer==='detail'){material.transparent=true;material.depthWrite=false;}
 return update;
}
