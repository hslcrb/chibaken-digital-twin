import {CanvasTexture,EquirectangularReflectionMapping,Mesh,MeshStandardMaterial,SRGBColorSpace} from 'three';
import type {Group} from 'three';

let environment:CanvasTexture|undefined;
function skyTexture(){
 if(environment)return environment;
 // Approximate Tokyo Bay's pale horizon, not a photo or a live sky service.
 // 사진·API를 내려받지 않고 맑은 만의 수평선과 하늘색만 근사한다.
 const canvas=document.createElement('canvas');canvas.width=128;canvas.height=64;
 const ctx=canvas.getContext('2d');if(!ctx)return;
 const gradient=ctx.createLinearGradient(0,0,0,64);
 for(const [where,color] of [[0,'#5184bd'],[.28,'#80b3df'],[.49,'#d7eaf5'],[.53,'#b0c9d1'],[.71,'#536e73'],[1,'#334c51']] as const)gradient.addColorStop(where,color);
 ctx.fillStyle=gradient;ctx.fillRect(0,0,128,64);
 // Broad bright cloud strip; no hard seams across the equirectangular edges.
 ctx.globalAlpha=.23;ctx.fillStyle='#f4fbff';ctx.fillRect(39,25,40,2);ctx.globalAlpha=1;
 environment=new CanvasTexture(canvas);environment.mapping=EquirectangularReflectionMapping;environment.colorSpace=SRGBColorSpace;
 return environment;
}
export function attachPortGlazing(group:Group){
 const glazing=group.children.find(o=>o.userData.published_panes===5571);
 if(!(glazing instanceof Mesh))return;
 const texture=skyTexture();if(!texture)return;
 for(const material of [glazing.material].flat())if(material instanceof MeshStandardMaterial){
  material.envMap=texture;material.envMapIntensity=.83;material.needsUpdate=true;
 }
}
export function isPortEnvironment(texture:unknown){return !!environment&&texture===environment;}
